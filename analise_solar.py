import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Configuração da Página
st.set_page_config(page_title="Solar Performance v2.0", layout="wide", page_icon="☀️")

# CSS para customizar a interface
st.markdown("""
    <style>
    .stApp { background-color: #F4F7F9; }
    .metric-card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border-top: 5px solid #1E3A8A;
    }
    h1, h2, h3 { color: #1E3A8A; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
    .stButton>button { background-color: #1E3A8A; color: white; border-radius: 5px; }
    </style>
    """, unsafe_allow_html=True)

st.title("☀️ Sistema de Gestão Energética")
st.sidebar.header("⚙️ Painel de Controle")
arquivo = st.sidebar.file_uploader("Upload do Relatório Solplanet", type=["xlsx", "csv"])

if arquivo:
    try:
        df = pd.read_excel(arquivo)
        if df.columns[0].startswith('Unnamed'): 
            df = pd.read_excel(arquivo, header=1)
    except:
        df = pd.read_csv(arquivo)

    # Identificação de Colunas
    col_usina = next((c for c in df.columns if any(p in c.lower() for p in ['usina', 'plant', 'nome'])), None)
    col_energia = next((c for c in df.columns if 'total' in c.lower() and 'kwh' in c.lower()), None)
    col_kwp = next((c for c in df.columns if any(p in c.lower() for p in ['capacidade', 'potencia', 'kwp', 'dc'])), None)

    if col_usina and col_energia and col_kwp:
        # Limpeza
        df[col_energia] = pd.to_numeric(df[col_energia].astype(str).str.replace('kWh', '', case=False).str.replace(',', '.'), errors='coerce')
        df[col_kwp] = pd.to_numeric(df[col_kwp].astype(str).str.replace(',', '.'), errors='coerce')
        df = df.dropna(subset=[col_usina, col_energia, col_kwp])

        # Cálculos
        df['Yield'] = df[col_energia] / df[col_kwp]
        df['FC'] = (df[col_energia] / (df[col_kwp] * 720)) * 100

        # --- BLOCO DE MÉTRICAS ESTILIZADO ---
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown(f"<div class='metric-card'><b>Geração Total</b><br><span style='font-size:24px; color:#1E3A8A;'>{df[col_energia].sum():.1f} kWh</span></div>", unsafe_allow_html=True)
        with c2:
            st.markdown(f"<div class='metric-card'><b>Média Yield</b><br><span style='font-size:24px; color:#1E3A8A;'>{df['Yield'].mean():.2f} h</span></div>", unsafe_allow_html=True)
        with c3:
            st.markdown(f"<div class='metric-card'><b>Fator de Cap.</b><br><span style='font-size:24px; color:#1E3A8A;'>{df['FC'].mean():.1f} %</span></div>", unsafe_allow_html=True)
        with c4:
            st.markdown(f"<div class='metric-card'><b>Sustentabilidade</b><br><span style='font-size:24px; color:#16A34A;'>{df[col_energia].sum()*0.09:.1f} kg CO₂</span></div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # --- GRÁFICOS DE TORRES ---
        t1, t2 = st.tabs(["📊 Desempenho por Unidade", "🎯 Análise de Eficiência (PR)"])

        with t1:
            fig_torres = px.bar(df, x=col_usina, y='Yield', 
                                title="Produtividade (kWh/kWp) por Usina",
                                text_auto='.1f')
            fig_torres.update_traces(marker_color='#1E3A8A', marker_line_color='#000', marker_line_width=1, opacity=0.8)
            fig_torres.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', xaxis_title="", yaxis_title="Horas Equivalentes")
            st.plotly_chart(fig_torres, use_container_width=True)

        with t2:
            hsp = st.sidebar.slider("Ajuste HSP Local (Diário)", 1.0, 10.0, 5.645)
            df['PR'] = (df['Yield'] / (hsp * 31)) * 100
            
            # Filtro lógico de cores: Vermelho se menor que 75%, Azul se normal
            df['Cor_Condicional'] = np.where(df['PR'] < 75.0, '#FF4B4B', '#1E3A8A')
            
            fig_pr = go.Figure(data=[
                go.Bar(
                    x=df[col_usina],
                    y=df['PR'],
                    marker_color=df['Cor_Condicional'],
                    marker_line_color='#000',
                    marker_line_width=1,
                    text=df['PR'].round(1).astype(str) + '%',
                    textposition="auto"
                )
            ])
            
            fig_pr.update_layout(
                title="Performance Ratio Estimado (%) - Filtro Crítico de Segurança (75%)",
                yaxis=dict(range=[0, 100]),
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                xaxis_title="",
                yaxis_title="Performance Ratio (%)"
            )
            
            st.plotly_chart(fig_pr, use_container_width=True)
            st.info(f"💡 O PR médio das usinas monitoradas está em {df['PR'].mean():.1f}%")

        # Tabela oculta por padrão
        with st.expander("📋 Ver Dados Brutos"):
            st.table(df[[col_usina, col_energia, col_kwp, 'Yield', 'PR', 'FC']])

    else:
        st.warning("⚠️ Colunas não identificadas. Verifique o cabeçalho da planilha.")
else:
    st.info("Aguardando upload para iniciar monitoramento...")