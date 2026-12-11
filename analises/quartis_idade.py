import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np


def gerar_graficos_idade(metricas, titulo_grupo="Pacientes com Chagas"):
    """
    Gera gráfico Plotly da análise de Chagas por faixa etária dividida em quartis.
    """
    dados_quartis = metricas['dados_quartis']
    params = metricas['parametros']
    quartis = metricas['quartis']

    # Cores usando palette Plasma
    cores = ['#0d0887', '#7e03a8', '#cc4778', '#f89540']

    # Cria subplots sem shared_yaxes para permitir escalas independentes
    fig = make_subplots(
        rows=1, cols=4,
        subplot_titles=[dados_quartis[f'Q{i}']['nome'] for i in range(1, 5)],
        shared_yaxes=False,  # REMOVIDO o compartilhamento do eixo Y
        horizontal_spacing=0.06
    )

    # Adiciona dados para cada quartil
    for i, quartil_id in enumerate(['Q1', 'Q2', 'Q3', 'Q4']):
        quartil_data = dados_quartis[quartil_id]

        if quartil_data['total'] == 0:
            # Adiciona gráfico vazio se não há dados
            fig.add_trace(
                go.Bar(x=[], y=[], name=quartil_data['nome'], marker_color=cores[i]),
                row=1, col=i+1
            )
            continue

        # Extrai dados dos bins
        bin_centers = [b['bin_center'] for b in quartil_data['bins_data']]
        porcentagens = [b['porcentagem'] for b in quartil_data['bins_data']]
        totais = [b['total'] for b in quartil_data['bins_data']]
        positivos = [b['positivos'] for b in quartil_data['bins_data']]

        # Calcula largura do bin
        bins_array = np.array(metricas['bins'])
        bin_width = (bins_array[1] - bins_array[0]) * 0.9

        # Adiciona trace ao subplot
        fig.add_trace(
            go.Bar(
                x=bin_centers,
                y=porcentagens,
                name=quartil_data['nome'],
                marker_color=cores[i],
                marker_line_color='black',
                marker_line_width=1,
                opacity=0.9,
                width=bin_width,
                hovertemplate=(
                    f'<b>{quartil_data["nome"]}</b><br>' +
                    'Idade: %{x:.1f} anos<br>' +
                    'Porcentagem: %{y:.1f}%<br>' +
                    'Positivos: ' + str(positivos[0] if positivos else 0) + '<br>' +
                    'Total: ' + str(totais[0] if totais else 0) + '<br>' +
                    '<extra></extra>'
                ),
                showlegend=False
            ),
            row=1, col=i+1
        )

    # Configurações do layout
    fig.update_layout(
        title=dict(
            text=f'Porcentagem de {titulo_grupo} por Faixa Etária e Quartil (Idade: {params["idade_min"]}-{params["idade_max"]} anos)',
            x=0.5,
            xanchor='center',
            font=dict(size=16)
        ),
        height=600,
        width=1600,
        plot_bgcolor='white',
        paper_bgcolor='white',
        showlegend=False
    )

    # Atualiza eixos individualmente para cada subplot
    for i in range(1, 5):
        quartil_data = dados_quartis[f'Q{i}']

        # Eixo X
        fig.update_xaxes(
            title_text="Idade (anos)" if i == 2 or i == 3 else "",
            range=[params['idade_min'], params['idade_max']],
            showgrid=True,
            gridwidth=1,
            gridcolor='LightGray',
            row=1, col=i
        )

        # Eixo Y - ESCALA INDEPENDENTE para cada quartil
        max_y = max(quartil_data['max_porcentagem'] * 1.1, 5)  # Mínimo de 5%

        fig.update_yaxes(
            title_text="Porcentagem de Chagas (%)" if i == 1 else "",
            range=[0, max_y],
            showgrid=True,
            gridwidth=1,
            gridcolor='LightGray',
            row=1, col=i
        )

    return fig
