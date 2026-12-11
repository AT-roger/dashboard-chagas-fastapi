import plotly.graph_objects as go
import numpy as np
import matplotlib


def gerar_grafico_distribuicao(metricas: dict, titulo_grupo="Análise Chagas"):
    """
    Gera gráfico Plotly de barras para as métricas de Chagas.
    """
    categorias = ['Total Chagas', 'Total Base', 'Total Não Chagas']
    valores = [
        metricas['total_chagas'],
        metricas['total_base'],
        metricas['total_nao_chagas']
    ]

    viridis = matplotlib.colormaps['viridis'].resampled(3)
    cores = [f'rgba({int(r*255)},{int(g*255)},{int(b*255)},1)' for r, g, b, _ in viridis(np.linspace(0, 1, 3))]

    fig = go.Figure()

    for i, (cat, val) in enumerate(zip(categorias, valores)):
        fig.add_trace(go.Bar(
            x=[cat],
            y=[val],
            marker_color=cores[i],
            marker_line_color='black',
            marker_line_width=1.5,
            text=[str(val)],
            textposition='outside',
            name=cat,
            hovertemplate=f"{cat}<br>Quantidade: {val}<extra></extra>"
        ))

    max_val = max(valores)
    limite_y = max_val * 1.1

    fig.update_layout(
        title=dict(text=f"{titulo_grupo} - Distribuição: Chagas vs Total da Base", x=0.5, xanchor='center'),
        xaxis_title="Categorias",
        yaxis_title="Número de registros",
        yaxis=dict(range=[0, limite_y], showgrid=True, gridcolor='LightGray', zeroline=False),
        plot_bgcolor='white',
        paper_bgcolor='white',
        margin=dict(l=80, r=40, t=80, b=80),
        width=800,
        height=500,
        showlegend=False,
        font=dict(family="Arial", size=12)
    )

    return fig
