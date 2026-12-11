import json
import os
from enum import Enum
from importlib.resources import files
from pathlib import Path
from threading import Lock
from typing import Annotated, Literal

import pandas as pd
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from analises import (
    correlacoes_grupo,
    correlacoes_idade,
    distribuicao,
    exames,
    histograma_D1D2D3D4 as histograma,
    quartis_idade,
    transicoes_percentuais,
    transicoes_quantitativas,
)

BASE = Path(__file__).resolve().parent
METRICAS = Path(os.environ.get("DASHBOARD_METRICAS", BASE / "data" / "metricas"))
PLOTLY_JS = files("plotly").joinpath("package_data/plotly.min.js")
# O maior JSON tem cerca de 146 MB e cresce em memória quando é decodificado.
carregamento = Lock()

app = FastAPI(title="Análise Epidemiológica de Chagas", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
templates = Jinja2Templates(directory=BASE / "templates")


class Analise(str, Enum):
    DISTRIBUICAO = "distribuicao"
    EXAMES = "exames"
    TRANSICOES = "transicoes"
    IDADE = "idade"
    CORRELACAO_IDADE = "correlacao-idade"
    CORRELACAO_CHAGAS = "correlacao-chagas"
    HISTOGRAMA = "histograma"


PAGINAS = {
    Analise.DISTRIBUICAO: ("Distribuição", "Distribuição de casos na base Code-15%."),
    Analise.EXAMES: ("Exames por Paciente", "Frequência de exames e distribuição por paciente."),
    Analise.TRANSICOES: ("Transições Chagas", "Frequência e porcentagem de diagnósticos positivos por padrão de transição."),
    Analise.IDADE: ("Análise por Idade", "Distribuição de casos por grupo de idade e quartil."),
    Analise.CORRELACAO_IDADE: ("Correlação por Idade", "Matrizes de correlação por faixa etária."),
    Analise.CORRELACAO_CHAGAS: ("Correlação por Chagas", "Matrizes de correlação por grupo de diagnóstico."),
    Analise.HISTOGRAMA: ("Histograma Segmentação D", "Frequências relativas nos segmentos D1, D2, D3 e D4."),
}
CORRELACOES = {Analise.CORRELACAO_IDADE, Analise.CORRELACAO_CHAGAS}
VARIAVEIS = ("Classe_Chagas", "Idade", "Media_ECG_DII", "Sexo")
POPULACOES = {
    "chagas": "Apenas pacientes com Chagas",
    "normal": "Apenas pacientes sem Chagas",
    "completo": "Toda a população",
}


@app.middleware("http")
async def privacidade(request: Request, call_next):
    response = await call_next(request)
    if not request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-store"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


@app.get("/", include_in_schema=False)
def inicio():
    return RedirectResponse("/analises/distribuicao")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/static-plotly.js", include_in_schema=False)
def plotly_js():
    return FileResponse(PLOTLY_JS, media_type="text/javascript")


@app.get("/analises/{analise}", response_class=HTMLResponse, include_in_schema=False)
def pagina(request: Request, analise: Analise):
    titulo, descricao = PAGINAS[analise]
    populacoes = ()
    if analise == Analise.EXAMES:
        populacoes = ("chagas", "normal")
    elif analise == Analise.IDADE or analise in CORRELACOES:
        populacoes = ("chagas", "completo")
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "analise": analise.value,
            "titulo": titulo,
            "descricao": descricao,
            "paginas": [(item.value, label) for item, (label, _) in PAGINAS.items()],
            "populacoes": [(item, POPULACOES[item]) for item in populacoes],
            "variaveis": VARIAVEIS if analise in CORRELACOES else (),
            "ranking": analise == Analise.TRANSICOES,
        },
    )


def ler(nome):
    with (METRICAS / f"metricas_{nome}.json").open(encoding="utf-8") as arquivo:
        return json.load(arquivo)


def painel(titulo, *figuras, detalhes=(), aviso=None):
    graficos = []
    for figura in figuras:
        if figura is not None:
            figura.update_layout(width=None, autosize=True)
            graficos.append(json.loads(figura.to_json()))
    return {"titulo": titulo, "graficos": graficos, "detalhes": list(detalhes), "aviso": aviso}


def paineis_distribuicao():
    paineis = []
    for grupo in ("chagas", "normal"):
        dados = ler(f"distribuicao_{grupo}")
        titulo = POPULACOES[grupo]
        detalhes = [
            ("Total de registros", dados["total_base"]),
            ("Com Chagas", f"{dados['total_chagas']} ({dados['percentual_chagas']}%)"),
            ("Sem Chagas", f"{dados['total_nao_chagas']} ({dados['percentual_nao_chagas']}%)"),
            ("Proporção Chagas/Não Chagas", f"1:{dados['proporcao_chagas_nao_chagas']}"),
        ]
        paineis.append(painel(titulo, distribuicao.gerar_grafico_distribuicao(dados, titulo), detalhes=detalhes))
    return paineis


def painel_exames(grupo):
    dados = ler(f"exames_{grupo}")
    detalhes = [
        (rotulo, dados[campo])
        for rotulo, campo in (
            ("Total de pacientes", "total_pacientes"),
            ("Total de exames", "total_exames"),
            ("Pacientes com um exame", "pacientes_1_exame"),
            ("Pacientes com mais de um exame", "pacientes_multiplos_exames"),
            ("Média de exames por paciente", "media_exames_paciente"),
            ("Mediana de exames por paciente", "mediana_exames_paciente"),
        )
    ]
    total = dados["total_pacientes"]
    if total:
        for indice in (2, 3):
            rotulo, contagem = detalhes[indice]
            detalhes[indice] = (rotulo, f"{contagem} ({contagem / total:.1%})")
    return painel(POPULACOES[grupo], *exames.gerar_graficos_exames(dados), detalhes=detalhes)


def paineis_transicoes(inicio, fim):
    paineis = []
    for tipo, titulo, gerar in (
        ("quantitativas", "Transições quantitativas", transicoes_quantitativas.gerar_graficos_transicoes),
        ("percentuais", "Transições percentuais", transicoes_percentuais.gerar_graficos_percentual),
    ):
        dados = ler(f"transicoes_{tipo}_chagas")
        rankings = dados["rankings_disponiveis"]
        solicitado = f"{inicio}-{fim}"
        usado = solicitado if solicitado in rankings else next(iter(rankings))
        avisos = []
        if usado != solicitado:
            avisos.append(f"O intervalo {solicitado} não está nas métricas. Exibindo {usado}.")
        if not dados.get("coluna_tempo_disponivel", True):
            avisos.append("A coluna de tempo está ausente. A ordenação usa o índice.")
        resumo = rankings[usado]
        detalhes = [
            ("Ranking exibido", usado),
            ("Transições mostradas", resumo["num_transicoes_mostradas"]),
            ("Total de pacientes com Chagas analisados", dados["total_pacientes_chagas"]),
            ("Padrões únicos de transição", dados["total_transicoes_unicas"]),
            ("Média de exames por paciente", dados["media_exames_paciente"]),
            ("Máximo de exames por paciente", dados["max_exames_paciente"]),
        ]
        if resumo["num_transicoes_mostradas"] and tipo == "quantitativas":
            for rotulo, campo in (("Mais frequente", "mais_frequente"), ("Menos frequente", "menos_frequente")):
                item = resumo[campo]
                detalhes.append((rotulo, f"{item['transicao']} · {item['frequencia']} pacientes"))
        elif resumo["num_transicoes_mostradas"]:
            for rotulo, campo in (("Maior porcentagem", "maior_porcentagem"), ("Menor porcentagem", "menor_porcentagem")):
                item = resumo[campo]
                detalhes.append((rotulo, f"{item['transicao']} · {item['porcentagem']:.1f}% · {item['frequencia']} pacientes"))
            detalhes.append(("Porcentagem média no intervalo", f"{resumo['porcentagem_media_range']:.1f}%"))
        if tipo == "percentuais":
            detalhes.append(("Porcentagem global média", f"{dados['porcentagem_global_media']:.1f}%"))
        a, b = map(int, usado.split("-"))
        paineis.append(painel(titulo, gerar(dados, a, b), detalhes=detalhes, aviso=" ".join(avisos) or None))
        del dados, rankings
    return paineis


def painel_idade(grupo):
    dados = ler(f"quartis_idade_{grupo}")
    stats = dados["estatisticas_gerais"]
    detalhes = [
        ("Total analisado", stats["total_analisado"]),
        ("Positivos", stats["total_positivos"]),
        ("Porcentagem geral", f"{stats['porcentagem_geral']:.1f}%"),
        ("Bins usados", dados["parametros"]["n_bins"]),
    ]
    for nome, valor in dados["quartis"].items():
        detalhes.append((nome.upper(), f"{valor:.1f} anos"))
    for quartil, info in dados["dados_quartis"].items():
        detalhes.append((
            f"{quartil} · {info['nome']}",
            f"{info['positivos']} de {info['total']} positivos ({info['porcentagem_media']:.1f}% em média)"
            f" · {info['idade_min']:.1f}–{info['idade_max']:.1f} anos",
        ))
    return painel(POPULACOES[grupo], quartis_idade.gerar_graficos_idade(dados), detalhes=detalhes)


def painel_correlacao(analise, grupo, variavel):
    if analise == Analise.CORRELACAO_IDADE:
        nome = "correlacao_por_idade"
        gerar = correlacoes_idade.gerar_grafico_correlacoes
        obter_top5 = correlacoes_idade.obter_top5_correlacao_idade
    else:
        nome = "correlacao_por_grupos_chagas"
        gerar = correlacoes_grupo.gerar_grafico_correlacoes_por_grupos
        obter_top5 = correlacoes_grupo.obter_top5_correlacao_grupos

    dados = ler(f"{nome}_{grupo}")
    detalhes = [
        ("Amostras analisadas", dados["total_amostras"]),
        ("Variáveis numéricas", dados["total_variaveis"]),
    ]
    detalhes.extend((nome.upper(), f"{valor:.1f} anos") for nome, valor in dados.get("quartis", {}).items())
    detalhes.extend((nome, f"{valor} amostras") for nome, valor in dados["tamanho_grupos"].items())
    matrizes = {
        nome: pd.DataFrame(matriz["data"], columns=matriz["columns"], index=matriz["index"]) if matriz else None
        for nome, matriz in dados["matrizes_correlacao"].items()
    }
    for nome, valores in obter_top5(matrizes, variavel).items():
        resumo = " · ".join(f"{chave} = {valor:.3f}" for chave, valor in valores.items()) if valores is not None else ""
        detalhes.append((f"Top 5 · {nome}", resumo or "Dados insuficientes"))
    figura = gerar(dados)
    return painel(POPULACOES[grupo], figura, detalhes=detalhes, aviso=None if figura else "Nenhum gráfico gerado.")


def paineis_histograma():
    paineis = []
    for coluna, titulo in (
        ("Amp_Media_P_DII", "Amplitude média da onda P em DII"),
        ("Duracao_Media_QRS", "Duração média do QRS"),
    ):
        dados = ler(f"D_histograma_{coluna}")
        if dados.get("column") != coluna:
            paineis.append(painel(titulo, aviso="O arquivo fornecido contém métricas de outra variável."))
            continue
        detalhes = [(nome, ", ".join(f"{v:.2%}" for v in valores)) for nome, valores in dados["frequencias"].items()]
        paineis.append(painel(titulo, histograma.gerar_grafico_histograma(dados), detalhes=detalhes))
    return paineis


@app.get("/api/analises/{analise}")
def dados_analise(
    analise: Analise,
    grupo: Literal["chagas", "normal", "completo"] = "chagas",
    inicio: Annotated[int, Query(ge=1, le=50)] = 1,
    fim: Annotated[int | None, Query(ge=1, le=100)] = None,
    variavel: Literal["Classe_Chagas", "Idade", "Media_ECG_DII", "Sexo"] = "Classe_Chagas",
):
    fim = inicio + 14 if fim is None else fim
    if analise == Analise.TRANSICOES and not inicio <= fim <= inicio + 50:
        raise HTTPException(422, "O fim do ranking deve ficar entre o início e 50 posições depois.")
    if analise == Analise.EXAMES and grupo == "completo":
        raise HTTPException(422, "Selecione pacientes com Chagas ou sem Chagas.")
    if (analise == Analise.IDADE or analise in CORRELACOES) and grupo == "normal":
        raise HTTPException(422, "Selecione pacientes com Chagas ou toda a população.")

    try:
        with carregamento:
            if analise == Analise.DISTRIBUICAO:
                paineis = paineis_distribuicao()
            elif analise == Analise.EXAMES:
                paineis = [painel_exames(grupo)]
            elif analise == Analise.TRANSICOES:
                paineis = paineis_transicoes(inicio, fim)
            elif analise == Analise.IDADE:
                paineis = [painel_idade(grupo)]
            elif analise in CORRELACOES:
                paineis = [painel_correlacao(analise, grupo, variavel)]
            else:
                paineis = paineis_histograma()
    except FileNotFoundError as erro:
        raise HTTPException(503, "As métricas desta análise estão ausentes. Configure DASHBOARD_METRICAS.") from erro
    except (OSError, json.JSONDecodeError) as erro:
        raise HTTPException(503, "Não foi possível carregar as métricas desta análise.") from erro
    return {"analise": analise.value, "paineis": paineis}
