import plotly.graph_objects as go
import numpy as np
import matplotlib


def gerar_graficos_percentual(metricas, rank_inicio=1, rank_fim=15,
                              titulo_grupo="Pacientes com Chagas"):
    """
    Gera gráfico Plotly das porcentagens de diagnósticos positivos de Chagas por transição.
    """
    range_key = f"{rank_inicio}-{rank_fim}"

    # Verifica se o ranking solicitado está disponível
    if range_key not in metricas['rankings_disponiveis']:
        rankings_keys = list(metricas['rankings_disponiveis'].keys())
        if rankings_keys:
            range_key = rankings_keys[0]
            print(f"⚠️ Ranking {rank_inicio}-{rank_fim} não disponível. Usando {range_key}")
        else:
            raise ValueError("Nenhum ranking disponível nas métricas")

    ranking_data = metricas['rankings_disponiveis'][range_key]
    transicoes_dados = ranking_data['transicoes']

    if not transicoes_dados:
        raise ValueError(f"Não há dados para o ranking {range_key}")

    # Prepara dados para o gráfico
    transicoes = list(transicoes_dados.keys())
    porcentagens = [transicoes_dados[t]['porcentagem_c_primeira'] for t in transicoes]
    frequencias = [transicoes_dados[t]['frequencia'] for t in transicoes]
    positivos = [transicoes_dados[t]['positivos_medio'] for t in transicoes]
    total_exames = [transicoes_dados[t]['total_exames_medio'] for t in transicoes]

    num_transicoes = len(transicoes)

    # Paleta de cores usando Viridis
    viridis = matplotlib.colormaps['viridis'].resampled(num_transicoes)
    cores = [f'rgba({int(r*255)},{int(g*255)},{int(b*255)},1)'
             for r, g, b, _ in viridis(np.linspace(0, 1, num_transicoes))]

    # Cria gráfico Plotly
    fig = go.Figure()

    for i, transicao in enumerate(transicoes):
        fig.add_trace(go.Bar(
            x=[transicao],
            y=[porcentagens[i]],
            name=transicao,
            marker_color=cores[i],
            marker_line_color='black',
            marker_line_width=1.5,
            text=[f"{porcentagens[i]:.1f}%"],
            textposition='outside',
            hovertemplate=(f'Transição: {transicao}<br>'
                          f'Porcentagem de C: {porcentagens[i]:.1f}%<br>'
                          f'Positivos: {positivos[i]:.1f}/{total_exames[i]:.1f} exames<br>'
                          f'Frequência: {frequencias[i]} pacientes<extra></extra>')
        ))

    max_porcentagem = max(porcentagens)
    limite_y = min(max_porcentagem * 1.3, 110)

    inicio_real, fim_real = map(int, range_key.split('-'))

    fig.update_layout(
        title=dict(
            text=f"Ranking {inicio_real}º-{fim_real}º: Porcentagem de diagnósticos positivos por transição - {titulo_grupo}",
            x=0.5,
            xanchor='center'
        ),
        xaxis_title="Sequência de diagnósticos (C = Chagas, N = Não Chagas)",
        yaxis_title="Porcentagem de diagnósticos positivos (%)",
        yaxis=dict(
            range=[0, limite_y],
            showgrid=True,
            gridwidth=1,
            gridcolor='LightGray',
            zeroline=False,
            ticksuffix='%'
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
