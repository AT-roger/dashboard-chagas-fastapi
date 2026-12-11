import plotly.graph_objects as go
import numpy as np
import matplotlib


def gerar_graficos_transicoes(metricas, rank_inicio=1, rank_fim=15, titulo_grupo="Pacientes com Chagas"):
    """
    Gera gráfico Plotly das transições de diagnóstico de Chagas para um ranking específico.
    """
    range_key = f"{rank_inicio}-{rank_fim}"

    # Verifica se o ranking solicitado está disponível
    if range_key not in metricas['rankings_disponiveis']:
        # Tenta encontrar um ranking próximo ou usa o completo
        rankings_keys = list(metricas['rankings_disponiveis'].keys())
        if rankings_keys:
            range_key = rankings_keys[0]  # Usa o primeiro disponível
            print(f"⚠️ Ranking {rank_inicio}-{rank_fim} não disponível. Usando {range_key}")
        else:
            raise ValueError("Nenhum ranking disponível nas métricas")

    ranking_data = metricas['rankings_disponiveis'][range_key]
    transicoes_selecionadas = ranking_data['transicoes']

    if not transicoes_selecionadas:
        raise ValueError(f"Não há dados para o ranking {range_key}")

    # Prepara dados para o gráfico
    transicoes = list(transicoes_selecionadas.keys())
    frequencias = list(transicoes_selecionadas.values())
    num_transicoes = len(transicoes)

    # Paleta de cores usando Viridis
    viridis = matplotlib.colormaps['viridis'].resampled(num_transicoes)
    cores = [f'rgba({int(r*255)},{int(g*255)},{int(b*255)},1)'
             for r, g, b, _ in viridis(np.linspace(0, 1, num_transicoes))]

    # Cria gráfico Plotly
    fig = go.Figure()

    for i, (transicao, freq) in enumerate(zip(transicoes, frequencias)):
        fig.add_trace(go.Bar(
            x=[transicao],
            y=[freq],
            name=transicao,
            marker_color=cores[i],
            marker_line_color='black',
            marker_line_width=1.5,
            text=[str(freq)],
            textposition='outside',
            hovertemplate=f'Transição: {transicao}<br>Pacientes: {freq}<extra></extra>'
        ))

    max_freq = max(frequencias)
    limite_y = max_freq * 1.3

    inicio_real, fim_real = map(int, range_key.split('-'))

    fig.update_layout(
        title=dict(
            text=f"Ranking {inicio_real}º-{fim_real}º: Transições entre diagnósticos de {titulo_grupo}",
            x=0.5,
            xanchor='center'
        ),
        xaxis_title="Sequência de diagnósticos (C = Chagas, N = Não Chagas)",
        yaxis_title="Número de pacientes",
        yaxis=dict(
            range=[0, limite_y],
            showgrid=True,
            gridwidth=1,
            gridcolor='LightGray',
            zeroline=False
        ),
        xaxis=dict(
            showgrid=True,
            gridwidth=1,
            gridcolor='LightGray',
            zeroline=False,
            tickangle=-45
        ),
        bargap=0.3,
        width=1400,
        height=700,
        showlegend=False,
        plot_bgcolor='white',
        paper_bgcolor='white'
    )

    return fig
