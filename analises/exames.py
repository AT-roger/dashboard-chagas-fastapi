import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
import matplotlib


def gerar_graficos_exames(metricas, titulo_grupo="Pacientes"):
    """
    Gera dois gráficos Plotly:
    1. Histograma percentual de exames por paciente.
    2. Comparativo de pacientes/exames com 1 exame vs >1 exame.
    """
    # Primeiro gráfico - Histograma percentual
    distribuicao = metricas['distribuicao_exames']
    valores = np.array(list(distribuicao.keys()), dtype=int)
    frequencia_abs = np.array(list(distribuicao.values()), dtype=int)
    frequencia_pct = 100 * frequencia_abs / frequencia_abs.sum()

    viridis = matplotlib.colormaps['viridis'].resampled(len(frequencia_abs))
    cores = [f'rgba({int(r*255)},{int(g*255)},{int(b*255)},1)'
             for r, g, b, _ in viridis(np.linspace(0, 1, len(frequencia_abs)))]

    fig1 = go.Figure()
    for i in range(len(frequencia_abs)):
        fig1.add_trace(go.Bar(
            x=[valores[i]],
            y=[frequencia_pct[i]],
            marker_color=cores[i],
            marker_line_color='black',
            marker_line_width=1.2,
            text=[str(frequencia_abs[i])],
            textposition='outside',
            name=str(valores[i]),
            hovertemplate=f"Número de exames: {valores[i]}<br>Pacientes: {frequencia_abs[i]}<extra></extra>"
        ))

    fig1.update_layout(
        title=dict(text=f"{titulo_grupo} - Distribuição percentual de exames", x=0.5),
        xaxis_title="Número de exames por paciente",
        yaxis_title="Frequência (%)",
        yaxis=dict(showgrid=True, gridcolor='LightGray', zeroline=False),
        xaxis=dict(showgrid=True, gridcolor='LightGray', tickmode='array', tickvals=list(valores)),
        plot_bgcolor='white',
        paper_bgcolor='white',
        margin=dict(l=80, r=40, t=80, b=80),
        width=1200,
        height=600,
        showlegend=False
    )

    # Segundo gráfico - Barras comparativas
    rotulos = ["1 exame", ">1 exame"]
    valores_pacientes = [metricas['pacientes_1_exame'], metricas['pacientes_multiplos_exames']]
    valores_exames = [metricas['exames_unicos'], metricas['exames_multiplos']]

    viridis = matplotlib.colormaps['viridis']
    pontos = [0.2, 0.7]
    cores_barras = [f'rgba({int(r*255)},{int(g*255)},{int(b*255)},1)' for p in pontos for r, g, b, a in [viridis(p)]]

    fig2 = make_subplots(rows=1, cols=2, subplot_titles=(
        f"{titulo_grupo} - Pacientes: 1 exame vs >1 exame",
        f"{titulo_grupo} - Total de exames"
    ))

    fig2.add_trace(go.Bar(
        x=rotulos,
        y=valores_pacientes,
        marker_color=cores_barras[:2],
        marker_line_color='black',
        marker_line_width=1.5,
        text=[str(v) for v in valores_pacientes],
        textposition='outside',
        name='Pacientes'
    ), row=1, col=1)

    fig2.add_trace(go.Bar(
        x=rotulos,
        y=valores_exames,
        marker_color=cores_barras[:2],
        marker_line_color='black',
        marker_line_width=1.5,
        text=[str(v) for v in valores_exames],
        textposition='outside',
        name='Exames'
    ), row=1, col=2)

    max_valor = max(max(valores_pacientes), max(valores_exames))
    limite_y = max_valor * 1.25
    fig2.update_yaxes(range=[0, limite_y], row=1, col=1)
    fig2.update_yaxes(range=[0, limite_y], row=1, col=2)

    fig2.update_layout(
        plot_bgcolor='white',
        paper_bgcolor='white',
        margin=dict(l=80, r=40, t=80, b=80),
        width=1200,
        height=400,
        showlegend=False
    )

    return fig1, fig2
