# Dashboard de Chagas em FastAPI

Dashboard exploratório da base **CODE-15%**, com sete análises interativas sobre autorrelatos de Chagas, exames repetidos por paciente, transições de rótulo, idade, correlações e histogramas de atributos eletrocardiográficos. A aplicação usa FastAPI e serve as visualizações Plotly a partir de arquivos locais de métricas agregadas. Os rótulos do CODE-15% são autorrelatos.

## Capturas do dashboard

As capturas usam dados fictícios.

![Página Distribuição, com gráficos de barras para os grupos com e sem autorrelato de Chagas](docs/img/distribuicao.png)

<details>
<summary>Ver a página Exames por Paciente</summary>

![Página Exames por Paciente, com filtro de população e gráficos de frequência de exames](docs/img/exames-por-paciente.png)

</details>

<details>
<summary>Ver a página Correlação por Idade</summary>

![Página Correlação por Idade, com filtros e quatro mapas de calor por faixa etária](docs/img/correlacao-por-idade.png)

</details>

## Pré-processamento e relação com o CatBoost

O dashboard analisa os atributos tabulares de ECG e os metadados usados na preparação dos experimentos da linha CatBoost. A preparação das métricas do dashboard cruza os exames do CODE-15% com tabelas de ECG processadas usando o identificador do exame. A partir da tabela de atributos e dos metadados, calcula distribuições, estatísticas por paciente e correlações com variáveis como idade, sexo e a classe de Chagas. Para as análises por paciente, a coorte com Chagas inclui quem teve pelo menos um autorrelato positivo. Nos histogramas D1–D4, a análise combina a classe binária de Chagas com critérios sobre QRS, PR, QT e o módulo da amplitude média da onda P em DII.

O [repositório CatBoost-Model-Experiments](https://github.com/AT-roger/CatBoost-Model-Experiments) recebe um CSV já preparado. O [notebook de treinamento](https://github.com/AT-roger/CatBoost-Model-Experiments/blob/main/ImBalancedBoost/manageTests.ipynb) remove valores ausentes e duplicatas, exemplifica um recorte de idade até 45 anos, usa `Sexo` como variável categórica e faz divisão estratificada para treinar e avaliar o modelo. O notebook começa na etapa tabular. A extração dos atributos a partir das formas de onda ocorre a montante.

### Processamento de sinal descrito no artigo

Na seção III-C de *ECG-Based Chagas Disease Classification under Weak Self-Reported Labels: A Comparison of Target Definitions in CODE-15%*, Sales et al. descrevem estes passos para o experimento com CNN de 12 derivações.

1. Remover o preenchimento com zeros no início e no fim de cada gravação de 400 Hz.
2. Aplicar, por derivação, um filtro Butterworth passa-banda de quarta ordem, entre 0,3 e 45 Hz, em ida e volta para obter fase zero.
3. Reamostrar de 400 para 100 Hz por método polifásico e truncar cada gravação para um número inteiro de segundos.
4. Selecionar aleatoriamente uma janela de 3 segundos (300 amostras), com o mesmo recorte temporal nas 12 derivações.

O artigo compara três alvos derivados dos autorrelatos: o rótulo original por exame, pelo menos um exame com autorrelato positivo por paciente e pelo menos metade dos exames com autorrelato positivo por paciente. As etapas de sinal acima são as documentadas para a CNN do artigo. O código público do CatBoost começa com o CSV e não especifica como todas as colunas foram extraídas do ECG.

Fontes dos dados e contexto experimental. [CODE-15% no Zenodo](https://zenodo.org/records/4916206) · [PhysioNet Challenge 2025](https://moody-challenge.physionet.org/2025/)

## Executar localmente

Use Python 3.12 ou Podman. Forneça um diretório local autorizado contendo os arquivos `metricas_*.json` do dashboard. Se você já tem o projeto original, use o diretório `templates/completo`. Este repositório distribui o código da aplicação. Os ECGs, as tabelas clínicas, o PDF e os JSONs de métricas ficam fora do Git e da imagem.

### Python

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
DASHBOARD_METRICAS=/caminho/local/metricas \
  uvicorn app:app --host 127.0.0.1 --port 8502
```

### Podman

Defina `DASHBOARD_METRICAS` com o caminho absoluto das métricas locais antes de executar os comandos.

```sh
podman build -t localhost/dashboard-chagas-fastapi:local .
podman network exists dashboard-fastapi-private ||
  podman network create --internal dashboard-fastapi-private
podman run -d --name dashboard-chagas-fastapi \
  --network dashboard-fastapi-private --publish 127.0.0.1:8502:8502 \
  --userns=keep-id --cap-drop=all --security-opt=no-new-privileges \
  --read-only --tmpfs /tmp:rw,nosuid,nodev --env HOME=/tmp \
  --env DASHBOARD_METRICAS=/metricas \
  --volume "${DASHBOARD_METRICAS:?Defina o caminho absoluto das métricas}:/metricas:ro,z" \
  localhost/dashboard-chagas-fastapi:local
```

Abra [127.0.0.1:8502](http://127.0.0.1:8502). O comando `podman stop dashboard-chagas-fastapi` encerra o contêiner.

## API local

- [`GET /health`](http://127.0.0.1:8502/health) retorna o estado do serviço.
- [`GET /openapi.json`](http://127.0.0.1:8502/openapi.json) fornece o esquema OpenAPI.
- `GET /api/analises/{analise}` retorna figuras Plotly e estatísticas. Os parâmetros incluem `grupo`, `inicio`, `fim` e `variavel`, conforme a análise.

Se um arquivo de histograma declara métricas de outra variável, a aplicação exibe um aviso na seção correspondente. Isso se aplica ao arquivo de amplitude da onda P no conjunto de métricas originalmente fornecido.
