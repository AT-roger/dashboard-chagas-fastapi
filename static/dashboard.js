const main = document.querySelector("main");
const status = document.querySelector("#status");
const resultados = document.querySelector("#resultados");
const parametros = new URLSearchParams(window.location.search);
const formulario = document.querySelector(".filtros");

if (formulario) {
  for (const campo of formulario.querySelectorAll("select, input")) {
    const valor = parametros.get(campo.name);
    if (!valor) continue;
    if (campo.tagName === "SELECT" && !Array.from(campo.options).some(opcao => opcao.value === valor)) continue;
    campo.value = valor;
  }

  const inicio = formulario.elements.inicio;
  const fim = formulario.elements.fim;
  if (inicio) {
    function ajustarFim() {
      const primeiro = inicio.valueAsNumber;
      if (!Number.isInteger(primeiro) || primeiro < 1 || primeiro > 50) return;
      fim.min = primeiro;
      fim.max = primeiro + 50;
      if (!Number.isFinite(fim.valueAsNumber) || fim.valueAsNumber < primeiro || fim.valueAsNumber > primeiro + 50) {
        fim.value = primeiro + 14;
      }
    }
    if (!parametros.has("fim") && Number.isInteger(inicio.valueAsNumber)) fim.value = inicio.valueAsNumber + 14;
    inicio.addEventListener("change", ajustarFim);
    ajustarFim();
  }
}

function elemento(tipo, texto, classe) {
  const item = document.createElement(tipo);
  if (texto !== undefined) item.textContent = texto;
  if (classe) item.className = classe;
  return item;
}

async function carregarAnalise() {
  try {
    const resposta = await fetch(`/api/analises/${main.dataset.analise}${window.location.search}`);
    const conteudo = await resposta.json();
    if (!resposta.ok) {
      throw new Error(typeof conteudo.detail === "string" ? conteudo.detail : "Verifique os filtros e tente novamente.");
    }

    for (const painel of conteudo.paineis) {
      const secao = elemento("section", undefined, "painel");
      secao.append(elemento("h2", painel.titulo));
      if (painel.aviso) secao.append(elemento("p", painel.aviso, "aviso"));
      resultados.append(secao);

      for (const grafico of painel.graficos) {
        const alvo = elemento("div", undefined, "grafico");
        alvo.setAttribute("aria-label", painel.titulo);
        secao.append(alvo);
        await Plotly.newPlot(alvo, grafico.data, grafico.layout, {
          responsive: true,
          displaylogo: false,
          locale: "pt-BR",
        });
      }

      if (painel.detalhes.length) {
        const detalhes = elemento("details");
        detalhes.append(elemento("summary", "Estatísticas e detalhes"));
        const lista = elemento("dl");
        for (const [rotulo, valor] of painel.detalhes) {
          lista.append(elemento("dt", rotulo), elemento("dd", valor));
        }
        detalhes.append(lista);
        secao.append(detalhes);
      }
    }
    status.hidden = true;
  } catch (erro) {
    status.textContent = erro.message || "Não foi possível exibir a análise.";
    status.className = "aviso";
  }
}

carregarAnalise();
