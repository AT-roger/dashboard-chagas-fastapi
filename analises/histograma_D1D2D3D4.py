import numpy as np
import matplotlib
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def gerar_grafico_histograma(metricas: dict, titulo_grupo="Análise Histograma"):
    """
    Gera gráfico Plotly com layout 2×2 (um histograma por subplot).
    """
    rotulos = metricas["rotulos"]
    freq = metricas["frequencias"]

    viridis = matplotlib.colormaps['viridis'].resampled(len(rotulos))
    cores = [f'rgba({int(r*255)},{int(g*255)},{int(b*255)},1)'
             for r, g, b, _ in viridis(np.linspace(0, 1, len(rotulos)))]

    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=[
            f"Histograma {metricas['column']} - D1",
            f"Histograma {metricas['column']} - D2",
            f"Histograma {metricas['column']} - D3",
            f"Histograma {metricas['column']} - D4"
        ]
    )

    nomes = ["D1", "D2", "D3", "D4"]
    posicoes = [(1, 1), (1, 2), (2, 1), (2, 2)]

    for nome, (row, col) in zip(nomes, posicoes):
        fig.add_trace(
            go.Bar(
                x=rotulos,
                y=freq[nome],
                marker_color=cores,
                marker_line_color='black',
                marker_line_width=1,
                hovertemplate=f"Intervalo: %{{x}}<br>Frequência: %{{y:.2%}}<extra></extra>"
            ),
            row=row, col=col
        )

    fig.update_layout(
        title=dict(text=f"{titulo_grupo} - {metricas['column']}", x=0.5, xanchor='center'),
        plot_bgcolor='white',
        paper_bgcolor='white',
        margin=dict(l=40, r=40, t=80, b=40),
        height=800,
        width=1000,
        showlegend=False
    )

    fig.update_xaxes(tickangle=45)

    return fig
