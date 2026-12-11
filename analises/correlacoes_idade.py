import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def gerar_grafico_correlacoes(metricas: dict) -> go.Figure | None:
    """
    Gera gráfico Plotly com heatmaps para cada matriz de correlação por grupo.
    """
    matrizes = metricas.get("matrizes_correlacao", {})
    grupos_validos = [g for g, m in matrizes.items() if m is not None]

    if not grupos_validos:
        print("Nenhuma matriz de correlação válida para gerar o gráfico.")
        return None

    fig = make_subplots(
        rows=1,
        cols=len(grupos_validos),
        subplot_titles=grupos_validos,
        horizontal_spacing=0.1,
        specs=[[{"type": "heatmap"}] * len(grupos_validos)]
    )

    for i, grupo in enumerate(grupos_validos, start=1):
        matriz = matrizes[grupo]
        df_corr = pd.DataFrame(data=matriz['data'], columns=matriz['columns'], index=matriz['index'])

        heatmap = go.Heatmap(
            z=df_corr.values,
            x=df_corr.columns,
            y=df_corr.index,
            colorscale='RdBu',
            zmin=-1,
            zmax=1,
            colorbar=dict(title="Correlação", thickness=20) if i == len(grupos_validos) else None,
            showscale=(i == len(grupos_validos)),
            hovertemplate="<b>%{y}</b> vs <b>%{x}</b><br>Correlação: %{z:.3f}<extra></extra>"
        )

        fig.add_trace(heatmap, row=1, col=i)
        fig.update_xaxes(tickangle=45, tickfont=dict(size=8), row=1, col=i)
        fig.update_yaxes(autorange='reversed', tickfont=dict(size=8), row=1, col=i)

    fig.update_layout(
        title=dict(
            text='Matriz de Correlação por Faixa Etária',
            x=0.5,
            xanchor='center'
        ),
        height=600,
        width=300 * len(grupos_validos),
        margin=dict(l=80, r=40, t=100, b=80),
        plot_bgcolor='white',
        paper_bgcolor='white',
        font=dict(family="Arial", size=12),
        showlegend=False
    )

    return fig


def obter_top5_correlacao_idade(matrizes_dataframes: dict, coluna_target: str) -> dict:
    """
    Calcula top 5 correlações absolutas com a coluna target em cada grupo.
    """
    top5_por_grupo = {}

    for grupo, df_corr in matrizes_dataframes.items():
        # Se matriz nula ou coluna alvo não presente
        if df_corr is None or coluna_target not in df_corr.columns:
            top5_por_grupo[grupo] = None
            continue

        # Correlação absoluta (excluindo autocorrelação)
        correlacoes_abs = df_corr[coluna_target].abs()
        correlacoes_abs = correlacoes_abs.drop(labels=[coluna_target], errors='ignore')

        top5 = correlacoes_abs.sort_values(ascending=False).head(5)
        top5_por_grupo[grupo] = top5.to_dict()

    return top5_por_grupo
