
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# --- Configuração da Página e Definição de Cores ---
st.set_page_config(layout="wide", page_title="Análise Fiscal e Operacional V18 (Escurecendo Comparativo)",
                     initial_sidebar_state="expanded") 

# Definição das cores do tema (TEMA: BRANCO, VERMELHO FORTE E CORES EXTREMAS)
# Cores Fortes (Para o Dashboard principal, KPIs e Pizzas)
PRIMARY_COLOR = "#A00000"    # Vermelho Escuro (Dark Red) - Para Sidebar/Containers
SECONDARY_COLOR = "#FF3333"  # Vermelho Vivo Solicitado
DARK_BACKGROUND_COLOR = PRIMARY_COLOR # Fundo do Container Principal
# Cor de Destaque
HIGHLIGHT_COLOR = "#FF8080"  
# Cores de Fundo/Texto
MAIN_BACKGROUND_COLOR = "#FFFFFF" # Fundo principal BRANCO
TEXT_COLOR_DARK = "#000000"  # Cor do texto principal (Preto)
TEXT_COLOR_LIGHT = "#FFFFFF" # Cor do texto no sidebar/container escuro

# Cores de destaque para gráficos PRINCIPAIS (EXTREMAMENTE FORTES)
ACCENT_COLORS = ['#CC0000', '#FF4500', '#FFA500', '#FFD700', '#404040', '#000000'] 
POSITIVE_DELTA_COLOR = ACCENT_COLORS[2] # Laranja Extremo para Positivo/Neutro
NEGATIVE_DELTA_COLOR = ACCENT_COLORS[0] # Vermelho Extremo para Negativo/Ruim

# Nova Paleta de Cores para Gráficos ESCUROS (Seção Comparativa)
DARK_GRAPH_COLORS = ['#000080', '#1A1A1A', '#404040', '#800000', '#004D40', '#3E2723'] # Azul Marinho, Preto, Cinza Escuro, Marrom Escuro
DARK_GRAPH_COLOR_SCALE = 'sunset_r' # Gradiente mais escuro e sóbrio

# URL do Logo
LOGO_URL = "https://share.google/yAtOmYvzNX1bGGiD5" 

# --- APLICAÇÃO DO CSS (Mantido) ---
st.markdown(
    f"""
    <style>
    /* Fundo principal (BRANCO) e Sidebar */
    .stApp {{ background-color: {MAIN_BACKGROUND_COLOR}; }}
    .stSidebar {{ background-color: {PRIMARY_COLOR} !important; }}
    .stSidebar * {{ color: {TEXT_COLOR_LIGHT} !important; }}
    
    /* Input/Selectbox */
    div[data-baseweb="select"] ul li, div[data-baseweb="select"] ul li * {{ color: black !important; }}
    .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] > div:first-child,
    .stApp [data-testid="stTextInput"] div[data-baseweb="input"] input,
    .stApp [data-testid="stSelectbox"] div[role="button"] > div:first-child {{
        color: {TEXT_COLOR_LIGHT} !important; 
        background-color: {PRIMARY_COLOR} !important; 
    }}

    /* Contêiner de conteúdo principal (Fundo escuro/forte) */
    .main .block-container {{
        padding: 2rem;
        background-color: {DARK_BACKGROUND_COLOR}; 
        border-radius: 16px; 
        box-shadow: 0 0 30px 0 rgba(0, 0, 0, 0.7); 
        margin-top: 1rem;
    }}
    
    /* Regras de cor para TODO texto ser PRETO (no fundo BRANCO) */
    .stApp * {{ color: {TEXT_COLOR_DARK} !important; }}
    /* Exceção: O texto dentro do contêiner principal deve ser BRANCO */
    .main .block-container * {{ color: {TEXT_COLOR_LIGHT} !important; }}

    /* Valor das métricas (KPIs) com destaque Laranja Forte */
    [data-testid="stMetricValue"] {{
        color: {POSITIVE_DELTA_COLOR} !important; 
        font-size: 2.5rem;
        font-weight: 700;
        text-shadow: 1px 1px 3px rgba(0, 0, 0, 0.5);
    }}
    
    /* Cor de destaque para títulos no container principal */
    .main .block-container h1, .main .block-container h2, .main .block-container h3, .main .block-container h4, .main .block-container h5, .main .block-container h6 {{
        color: {HIGHLIGHT_COLOR} !important;
    }}
    
    /* COR DE DESTAQUE (#FF8080) para o texto no container principal */
    .highlight-text {{
        color: {HIGHLIGHT_COLOR} !important;
    }}
    
    /* Cor para o delta 'normal' (positivo/bom) - Laranja Extremo */
    .stApp [data-testid="stMetricDelta"] svg + div {{ color: {POSITIVE_DELTA_COLOR} !important; }}
    .stApp [data-testid="stMetricDelta"] svg[fill="#09ab52"] {{ fill: {POSITIVE_DELTA_COLOR} !important; }}
    /* Cor para o delta 'inverse' (negativo/ruim) - Vermelho Extremo */
    .stApp [data-testid="stMetricDelta"] svg[fill="#ef553b"] + div {{ color: {NEGATIVE_DELTA_COLOR} !important; }}
    .stApp [data-testid="stMetricDelta"] svg[fill="#ef553b"] {{ fill: {NEGATIVE_DELTA_COLOR} !important; }}

    /* AJUSTE PARA O TEXTO NO GAUGE SER BRANCO */
    .main .block-container .indicator .number {{ color: {POSITIVE_DELTA_COLOR} !important; }}
    .main .block-container .indicator .title {{ color: {TEXT_COLOR_LIGHT} !important; }}

    </style>
    """,
    unsafe_allow_html=True
)

# --- DADOS E PRÉ-PROCESSAMENTO (Mantido) ---
data = {
    'Linha': [329, 329, 329, 329, 329, 330, 329, 330, 329, 329, 329, 329, 329],
    'Carro': [329, 330, 329, 329, 330, 329, 330, 329, 329, 329, 329, 329, 330],
    'Catraca': ['4:05', '5:15', '6:25', '7:50', '8:55', '10:25', '12:00', '13:30', '14:40', '15:50', '17:05', '18:20', '19:35'],
    'Retorno': ['7:50', '8:55', '10:25', '12:00', '13:30', '14:40', '15:50', '17:05', '18:20', '19:35', '20:50', '22:25', '23:40'],
    'Motorista': ['Odenilton', 'Odenilton', 'Jessy', 'Jessy', 'Odenilton', 'Odenilton', 'Odenilton', 'Odenilton', 'L Daniel', 'Dantas', 'S Daniel', 'Dantas', 'S Daniel'],
    'Pass.': [24, 22, 44, 16, 17, 13, 15, 8, 15, 17, 17, 17, 19],
    'Observações': [None, None, None, None, None, None, None, None, 'REND', None, None, None, None],
    'Tempo': [44, 46, 67, 45, 54, 48, 51, 45, 47, 47, 52, 46, 52] 
}
df = pd.DataFrame(data)
df['REND'] = df['Observações'].astype(str).str.contains('REND', na=False)

def calculate_duration(row):
    try:
        catraca = pd.to_datetime(row['Catraca'], format='%H:%M')
        retorno = pd.to_datetime(row['Retorno'], format='%H:%M')
        duration = (retorno - catraca).total_seconds() / 60
        if duration < 0: duration += 24 * 60
        return duration
    except ValueError: return np.nan 

df['Duração (minutos)'] = df.apply(calculate_duration, axis=1)
df.dropna(subset=['Duração (minutos)'], inplace=True) 
df['Aproveitamento (Pass/min)'] = df['Pass.'] / df['Duração (minutos)']

if df.empty: st.error("ERRO: O DataFrame principal ficou vazio.") ; st.stop()

# --- FUNÇÕES PLOTLY (Mantidas) ---
def create_gauge(value, reference, title, unit, color_val):
    """Cria um gráfico de medidor (gauge) com base na performance."""
    max_val = max(value * 1.3, reference * 1.3, 30 if title.startswith("Média de") else 100) 
    
    # Define as cores de range para o gauge
    if 'Passageiros' in title:
        steps_color_low = ACCENT_COLORS[4]  
        steps_color_mid = ACCENT_COLORS[0]  
        steps_color_high = ACCENT_COLORS[4] 
        value_color = POSITIVE_DELTA_COLOR
        range_low = reference * 0.9
        range_high = reference * 1.1
    else: 
        steps_color_low = ACCENT_COLORS[4]  
        steps_color_mid = ACCENT_COLORS[0]  
        steps_color_high = ACCENT_COLORS[4] 
        value_color = POSITIVE_DELTA_COLOR
        range_low = reference * 0.9
        range_high = reference * 1.1

    fig = go.Figure(go.Indicator(
        mode = "number+gauge",
        value = value,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': title, 'font': {'size': 14, 'color': TEXT_COLOR_LIGHT}}, 
        number={'suffix': unit, 'font': {'size': 32, 'color': value_color}}, 
        gauge = {
            'shape': "angular",
            'axis': {'range': [None, max_val], 'tickwidth': 1, 'tickcolor': "darkgray", 'tickfont': {'color': TEXT_COLOR_LIGHT}},
            'bar': {'color': color_val},
            'steps' : [
                {'range': [0, range_low], 'color': steps_color_low}, 
                {'range': [range_low, range_high], 'color': steps_color_mid}, 
                {'range': [range_high, max_val], 'color': steps_color_high}, 
            ],
            'threshold': {
                'line': {'color': TEXT_COLOR_LIGHT, 'width': 4}, 
                'thickness': 0.75, 
                'value': reference
            }
        }))
    
    fig.update_layout(height=170, margin=dict(t=50, b=0, l=0, r=0), 
                      plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)') 
    return fig

def update_plotly_layout(fig, showlegend=True):
    """Ajusta o layout do Plotly para o tema (Fundo Branco, Texto Preto, Linhas de Grade Leves)."""
    fig.update_layout(plot_bgcolor=MAIN_BACKGROUND_COLOR, paper_bgcolor=MAIN_BACKGROUND_COLOR,
                      font=dict(color=TEXT_COLOR_DARK), 
                      title_font_size=16,
                      xaxis=dict(showgrid=True, gridcolor='rgba(0,0,0,0.2)'), 
                      yaxis=dict(showgrid=True, gridcolor='rgba(0,0,0,0.2)'),
                      legend_font_color=TEXT_COLOR_DARK,
                      showlegend=showlegend)
    return fig

# --- CABEÇALHO (LOGO E TÍTULO) ---
col_logo, col_title_text = st.columns([0.8, 5]) 

with col_logo:
    st.image(LOGO_URL, width=125) 

with col_title_text:
    st.markdown(f'<h1 style="color:{PRIMARY_COLOR};">📊 DASHBOARD FISCAL E OPERACIONAL</h1>', unsafe_allow_html=True)
    st.markdown(f'**<span style="color:{TEXT_COLOR_DARK};">Análise detalhada de viagens: Motoristas, Duração e Aproveitamento.</span>**', unsafe_allow_html=True)


# --- FILTRO DE KPI (TOPO) ---
all_drivers = ['Total Geral'] + sorted(df['Motorista'].dropna().unique())
st.markdown("---")
col_select, _ = st.columns([1, 3])
with col_select:
    selected_driver = st.selectbox("Selecione o Motorista para Análise de KPIs (Acima):", all_drivers)

filtered_df = df if selected_driver == 'Total Geral' else df[df['Motorista'] == selected_driver]

# --- KPIs e Métricas de Desempenho (GAUGES) ---
st.markdown(f'<h2 class="highlight-text">🎯 Visão Geral de Performance: **{"Total Geral" if selected_driver == "Total Geral" else selected_driver}**</h2>', unsafe_allow_html=True)

# Cálculo das Métricas (Mantido)
if not filtered_df.empty:
    avg_pass_per_trip = filtered_df['Pass.'].mean()
    total_pass = filtered_df['Pass.'].sum()
    avg_duration_min = filtered_df['Duração (minutos)'].mean()
    total_trips = len(filtered_df)
    avg_aproveitamento = filtered_df['Aproveitamento (Pass/min)'].mean()
else:
    avg_pass_per_trip, total_pass, avg_duration_min, total_trips, avg_aproveitamento = 0, 0, 0, 0, 0

baseline_avg_pass = df['Pass.'].mean()
baseline_avg_duration = df['Duração (minutos)'].mean()
baseline_avg_aproveitamento = df['Aproveitamento (Pass/min)'].mean()

kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)

# KPI 1: Total Viagens (Métrica Simples)
with kpi_col1:
    st.metric(label="Total de Viagens Realizadas", value=total_trips, delta_color="off")
    st.markdown('<div style="height: 170px;"></div>', unsafe_allow_html=True) 

# KPI 2: Média de Passageiros/Viagem (Gauge)
with kpi_col2:
    st.markdown(f'<p style="color:{TEXT_COLOR_LIGHT}; text-align:center;">Média de Passageiros/Viagem</p>', unsafe_allow_html=True)
    fig_kpi2 = create_gauge(
        value=avg_pass_per_trip, 
        reference=baseline_avg_pass, 
        title="Meta: Média Geral", 
        unit="pass.", 
        color_val=NEGATIVE_DELTA_COLOR 
    )
    st.plotly_chart(fig_kpi2, use_container_width=True)

# KPI 3: Média de Duração (min) (Gauge)
with kpi_col3:
    st.markdown(f'<p style="color:{TEXT_COLOR_LIGHT}; text-align:center;">Média de Duração (min)</p>', unsafe_allow_html=True)
    fig_kpi3 = create_gauge(
        value=avg_duration_min, 
        reference=baseline_avg_duration, 
        title="Meta: Média Geral", 
        unit="min", 
        color_val=NEGATIVE_DELTA_COLOR 
    )
    st.plotly_chart(fig_kpi3, use_container_width=True)

# KPI 4: Média de Aproveitamento (Pass/min) (Gauge)
with kpi_col4:
    st.markdown(f'<p style="color:{TEXT_COLOR_LIGHT}; text-align:center;">Média de Aproveitamento</p>', unsafe_allow_html=True)
    fig_kpi4 = create_gauge(
        value=avg_aproveitamento, 
        reference=baseline_avg_aproveitamento, 
        title="Meta: Média Geral", 
        unit="P/min", 
        color_val=NEGATIVE_DELTA_COLOR 
    )
    st.plotly_chart(fig_kpi4, use_container_width=True)


st.markdown("---")

# --- BLOCO: GRÁFICOS DE PIZZA (Distribuição Categórica) ---
st.markdown(f'<h2 class="highlight-text">🥧 Distribuição da Frota e Linhas</h2>', unsafe_allow_html=True)

col_pie_linha, col_pie_carro = st.columns(2)

# Gráfico de Pizza por Linha
with col_pie_linha:
    st.markdown("##### 🗺️ Distribuição de Viagens por Linha")
    df_linha_count = df['Linha'].value_counts().reset_index()
    df_linha_count.columns = ['Linha', 'Contagem']
    
    fig_pie_linha = px.pie(
        df_linha_count, 
        names='Linha', 
        values='Contagem', 
        title='Viagens por Número da Linha',
        color_discrete_sequence=[ACCENT_COLORS[0], ACCENT_COLORS[2], ACCENT_COLORS[4]] # Cores fortes originais
    )
    fig_pie_linha.update_traces(textposition='inside', textinfo='percent+label', marker=dict(line=dict(color=TEXT_COLOR_DARK, width=1))) 
    st.plotly_chart(update_plotly_layout(fig_pie_linha), use_container_width=True)

# Gráfico de Pizza por Carro
with col_pie_carro:
    st.markdown("##### 🚗 Distribuição de Viagens por Carro")
    df_carro_count = df['Carro'].value_counts().reset_index()
    df_carro_count.columns = ['Carro', 'Contagem']
    
    fig_pie_carro = px.pie(
        df_carro_count, 
        names='Carro', 
        values='Contagem', 
        title='Viagens por Número do Carro',
        color_discrete_sequence=[ACCENT_COLORS[1], ACCENT_COLORS[3], ACCENT_COLORS[5]] # Cores fortes originais
    )
    fig_pie_carro.update_traces(textposition='inside', textinfo='percent+label', marker=dict(line=dict(color=TEXT_COLOR_DARK, width=1))) 
    st.plotly_chart(update_plotly_layout(fig_pie_carro), use_container_width=True)

st.markdown("---")


# --- BLOCO INTERATIVO: GRÁFICOS DINÂMICOS (CORES ESCURAS APLICADAS AQUI) ---
st.markdown(f'<h2 class="highlight-text">🔍 Análise Comparativa e Eficiência</h2>', unsafe_allow_html=True)

with st.expander("🛠️ Filtros e Configurações de Gráficos", expanded=True):
    col_filters_select, col_filters_info = st.columns([1, 1])

    with col_filters_select:
        selected_drivers_charts = st.multiselect(
            "Selecione Motoristas para Gráficos:",
            sorted(df['Motorista'].dropna().unique()),
            default=sorted(df['Motorista'].dropna().unique())
        )
        include_rend = st.checkbox(
            "Incluir Viagens de Rendimento ('REND')?",
            value=True
        )

    with col_filters_info:
        filtered_df_charts = df[df['Motorista'].isin(selected_drivers_charts)]
        if not include_rend:
            filtered_df_charts = filtered_df_charts[~filtered_df_charts['REND']]
        
        st.metric(label="Total de Viagens na Seleção", value=len(filtered_df_charts))
        st.markdown(f'<div class="highlight-text">Aproveitamento Médio (Pass/min)</div>', unsafe_allow_html=True) 
        st.markdown(f'<div class="highlight-text" style="font-size: 2.5rem; font-weight: 700;">{filtered_df_charts["Aproveitamento (Pass/min)"].mean():.3f}</div>', unsafe_allow_html=True) 
        

col_chart_scatter, col_chart_bar_aproveitamento = st.columns([2.5, 1.5])

# --- Gráfico 1: Gráfico de Dispersão Bubble (Cores Escuras) ---
with col_chart_scatter:
    st.markdown("##### 📈 Relação Passageiros vs. Duração por Motorista")
    
    if not filtered_df_charts.empty:
        fig_scatter = px.scatter(
            filtered_df_charts, 
            x='Duração (minutos)', 
            y='Pass.',
            size='Aproveitamento (Pass/min)', 
            color='Motorista',
            hover_name='Motorista',
            # NOVO: Sequência de cores escuras
            color_discrete_sequence=DARK_GRAPH_COLORS, 
            title='Duração vs. Passageiros (Tamanho = Eficiência)',
            size_max=40 
        )
        
        # Linhas de referência fortes
        fig_scatter.add_hline(y=baseline_avg_pass, line_dash="dash", line_color=POSITIVE_DELTA_COLOR, annotation_text="Média Pass.", annotation_position="top right", annotation_font_color=TEXT_COLOR_DARK)
        fig_scatter.add_vline(x=baseline_avg_duration, line_dash="dash", line_color=PRIMARY_COLOR, annotation_text="Média Duração", annotation_position="bottom right", annotation_font_color=TEXT_COLOR_DARK)

        fig_scatter.update_layout(
            xaxis_title='Duração da Viagem (min) ⬅️ (Menos Duração = Melhor)',
            yaxis_title='Passageiros ⬆️ (Mais Passageiros = Melhor)'
        )
        st.plotly_chart(update_plotly_layout(fig_scatter, showlegend=True), use_container_width=True)
    else:
        st.info("Nenhum dado selecionado para o Gráfico de Dispersão.")

# --- Gráfico 2: Aproveitamento Médio por Motorista (Barras Escuras) ---
with col_chart_bar_aproveitamento:
    st.markdown("##### 📊 Aproveitamento Médio por Motorista (Pass/min)")
    
    if not filtered_df_charts.empty:
        df_aproveitamento_medio = filtered_df_charts.groupby('Motorista')['Aproveitamento (Pass/min)'].mean().reset_index()
        df_aproveitamento_medio.columns = ['Motorista', 'Média de Aproveitamento']

        fig_bar = px.bar(
            df_aproveitamento_medio, 
            y='Motorista', 
            x='Média de Aproveitamento', 
            color='Média de Aproveitamento', 
            # NOVO: Escala de cores contínua escura
            color_continuous_scale=DARK_GRAPH_COLOR_SCALE, 
            title="Comparativo de Eficiência",
            orientation='h',
            height=500
        )
        
        fig_bar.add_vline(x=baseline_avg_aproveitamento, line_dash="dot", line_color=ACCENT_COLORS[0], annotation_text="Média Geral", annotation_position="top right", annotation_font_color=TEXT_COLOR_DARK)
        
        fig_bar.update_layout(
            xaxis_title='Passageiros/Minuto',
            yaxis_title=''
        )
        st.plotly_chart(update_plotly_layout(fig_bar), use_container_width=True)
            
    else:
        st.info("Nenhuma duração selecionada para o Gráfico de Barras.")


# --- Tabela de Dados Originais Colorida (Mantida) ---
st.markdown("---") 
st.markdown(f'<h1 class="highlight-text">📋 Tabela Detalhada por Viagem</h1>', unsafe_allow_html=True)

numeric_cols = ['Tempo', 'Duração (minutos)', 'Pass.', 'Aproveitamento (Pass/min)'] 
display_cols = ['Linha', 'Carro', 'Catraca', 'Retorno', 'Duração (minutos)', 'Pass.', 'Motorista', 'Aproveitamento (Pass/min)', 'Observações']

if not filtered_df.empty:
    valid_display_cols = [col for col in display_cols if col in filtered_df.columns]
    
    # Cores do gradiente fortes (OrRd para Aproveitamento, Reds_r para Duração)
    styled_df = filtered_df[valid_display_cols].style.background_gradient(
        subset=['Aproveitamento (Pass/min)'], 
        cmap='OrRd', 
    ).background_gradient(
        subset=['Duração (minutos)'], 
        cmap='Reds_r' 
    ).format({'Aproveitamento (Pass/min)': "{:.3f}", 'Duração (minutos)': "{:.1f}"})
    
    styled_df.set_properties(**{'color': TEXT_COLOR_LIGHT})
    
    st.dataframe(styled_df, use_container_width=True, height=400)
else:
    st.info("O filtro não retornou dados para exibição na tabela.")

# --- Aba de Dashboards Adicionais (Mantida) ---
st.markdown("---")
st.markdown(f'<h1 class="highlight-text">➕ Relatórios Adicionais e Históricos</h1>', unsafe_allow_html=True)

tab_frota, tab_cumprimento, tab_passageiros_fluxo = st.tabs(["Resumo da Frota", "Fator de Cumprimento", "Fluxo de Passageiros (Linha 378TRO)"])

with tab_frota:
    st.subheader('Resumo da Frota - Viagens e Média de Veículos')
    data_domingos = {
        'Unidade': ['Intermunicipal G1', 'Municipal Osasco G4', 'Seletivo G4', 'Total Osasco G1+G4', 'Intermunicipal G5', 'Total Santana G5'],
        'Frota Média': [42.0, 45.0, 2.0, 89.0, 23.5, 44.5],
        'Total Viagens': [598, 715, 20, 1333, 259, 528]
    }
    df_domingos = pd.DataFrame(data_domingos)
    
    # Cores fortes para o mapa
    custom_color_map = {
        'Seletivo G4': HIGHLIGHT_COLOR, 
        'Intermunicipal G1': ACCENT_COLORS[0],
        'Municipal Osasco G4': ACCENT_COLORS[1],
        'Total Osasco G1+G4': ACCENT_COLORS[2],
        'Intermunicipal G5': ACCENT_COLORS[3],
        'Total Santana G5': ACCENT_COLORS[4]
    }
    
    col_frota_media, col_total_viagens = st.columns(2)

    with col_frota_media:
        st.markdown("##### 🚗 Frota Média ")
        fig_frota_media = px.bar(df_domingos, x='Unidade', y='Frota Média',
                                title='Frota Média por Unidade',
                                color='Unidade', 
                                color_discrete_map=custom_color_map) 
        st.plotly_chart(update_plotly_layout(fig_frota_media), use_container_width=True)
    
    with col_total_viagens:
        st.markdown("##### 📊 Total de Viagens ")
        fig_total_viagens_frota = px.bar(df_domingos, x='Unidade', y='Total Viagens',
                                        title='Total de Viagens por Unidade',
                                        color='Unidade', 
                                        color_discrete_map=custom_color_map) 
        st.plotly_chart(update_plotly_layout(fig_total_viagens_frota), use_container_width=True)


with tab_cumprimento:
    st.subheader('Fator de Cumprimento - Percentual Diário')
    data_cumprimento = {
        'Dia': [1, 2, 3, 4, 5],
        'NÚCLEO 1': [99.66, 100.00, 99.50, 99.56, 99.89],
        'NÚCLEO 4': [99.41, 99.59, 99.60, 99.78, 99.83],
        'NÚCLEO 5': [94.48, 98.30, 99.12, 99.59, 99.73],
        'SOMA DOS NÚCLEOS': [98.24, 99.35, 99.42, 99.65, 99.82]
    }
    df_cumprimento = pd.DataFrame(data_cumprimento).set_index('Dia')
    
    # Gráfico de Linha com Cores Fortes
    fig_cumprimento = px.line(df_cumprimento, x=df_cumprimento.index, y=['NÚCLEO 1', 'NÚCLEO 4', 'NÚCLEO 5', 'SOMA DOS NÚCLEOS'],
                              title='Percentual de Cumprimento por Dia',
                              color_discrete_sequence=[ACCENT_COLORS[0], ACCENT_COLORS[1], ACCENT_COLORS[2], ACCENT_COLORS[4]]) 
    fig_cumprimento.update_traces(mode='lines+markers', marker={'size': 10})
    st.plotly_chart(update_plotly_layout(fig_cumprimento), use_container_width=True)
    
    st.markdown("##### Tabela de Dados")
    st.dataframe(df_cumprimento.style.background_gradient(cmap='Reds_r').set_properties(**{'color': TEXT_COLOR_LIGHT}), use_container_width=True)

with tab_passageiros_fluxo:
    st.subheader('Fluxo Horário de Passageiros - Linha 378TRO ')
    data_passageiros = {
        'Hora': ['04:40', '05:00', '05:30', '05:45', '06:00'],
        'Passageiros': [34, 30, 31, 45, 26]
    }
    df_passageiros_fluxo = pd.DataFrame(data_passageiros)
    
    # Combinação de Barra (Laranja Extremo) e Linha (Vermelho Extremo)
    fig_bar = go.Bar(x=df_passageiros_fluxo['Hora'], y=df_passageiros_fluxo['Passageiros'],
                     name='Passageiros', marker_color=ACCENT_COLORS[2]) 
    
    window_size = 2
    df_passageiros_fluxo['Média Móvel'] = df_passageiros_fluxo['Passageiros'].rolling(window=window_size, min_periods=1).mean()
    
    fig_line = go.Scatter(x=df_passageiros_fluxo['Hora'], y=df_passageiros_fluxo['Média Móvel'],
                          mode='lines+markers',
                          name='Média Móvel',
                          line=dict(color=ACCENT_COLORS[0], width=4), 
                          marker=dict(size=10, color=ACCENT_COLORS[0]))
    
    fig_final = go.Figure(data=[fig_bar, fig_line])
    fig_final.update_layout(title_text='Fluxo de Passageiros por Hora',
                            yaxis_title='Número de Passageiros',
                            xaxis_title='Hora')
    
    fig_final = update_plotly_layout(fig_final)
    
    st.plotly_chart(fig_final, use_container_width=True)
    
    st.markdown(f"""
    <div style="background-color: {HIGHLIGHT_COLOR}; padding: 10px; border-radius: 5px; color: {TEXT_COLOR_LIGHT};">
        <strong class="highlight-text" style="color: {TEXT_COLOR_LIGHT} !important;">INFORMAÇÃO:</strong> A linha vermelha representa a Média Móvel, indicando a tendência de fluxo.
    </div>
    """, unsafe_allow_html=True)

