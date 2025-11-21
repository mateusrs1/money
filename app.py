import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import timedelta

# --- Configuração da Página ---
st.set_page_config(
    page_title="Monitor B3 Pro",
    page_icon="📊",
    layout="wide"
)

# --- CSS Customizado ---
st.markdown("""
<style>
    .block-container {padding-top: 2rem; padding-bottom: 2rem;}
    div[data-testid="stMetricValue"] {font-size: 28px;}
</style>
""", unsafe_allow_html=True)

# --- Título ---
col_header1, col_header2 = st.columns([3, 1])
with col_header1:
    st.title("Monitor de Ações B3")

# --- Sidebar ---
with st.sidebar:
    st.header("Configurações")
    tickers_input = st.text_input(
        "Códigos das Ações:", 
        value="PETR4 VALE3 WEGE3 ITUB4 BBAS3 MGLU3"
    )
    st.caption("Separe por espaço. Ex: PETR4 VALE3")
    
    if st.button("Atualizar Agora", type="primary"):
        st.rerun()

# --- Funções Auxiliares ---
def carregar_dados(tickers_str):
    lista_tickers = tickers_str.upper().split()
    # Garante o .SA
    lista_formatada = [t if t.endswith(".SA") else f"{t}.SA" for t in lista_tickers]
    texto_tickers = " ".join(lista_formatada)
    
    # Baixa dados (3 meses)
    dados = yf.download(texto_tickers, period="3mo", group_by='ticker', progress=False)
    return dados, lista_formatada

def cor_variacao(valor):
    cor = "green" if valor >= 0 else "red"
    sinal = "+" if valor >= 0 else ""
    return f":{cor}[**{sinal}{valor:.2f}%**]"

# --- FUNÇÃO PRINCIPAL COM AUTO-UPDATE ---
@st.fragment(run_every=30)
def exibir_painel(codigos):
    try:
        with st.spinner('Atualizando dados...'):
            dados_gerais, tickers_formatados = carregar_dados(codigos)

        cols = st.columns(4)
        col_index = 0

        for ticker in tickers_formatados:
            try:
                try:
                    serie_acao = dados_gerais[ticker]['Close'].dropna()
                except KeyError:
                    if 'Close' in dados_gerais.columns:
                         serie_acao = dados_gerais['Close'].dropna()
                    else:
                         continue

                if len(serie_acao) < 2:
                    continue

                # --- Cálculos ---
                preco_atual = float(serie_acao.iloc[-1])
                preco_anterior_dia = float(serie_acao.iloc[-2])
                delta_dia = ((preco_atual - preco_anterior_dia) / preco_anterior_dia) * 100

                data_atual_date = serie_acao.index[-1]
                data_alvo_mes = data_atual_date - timedelta(days=30)
                
                idx_mes = serie_acao.index.get_indexer([data_alvo_mes], method='nearest')[0]
                preco_mes_passado = float(serie_acao.iloc[idx_mes])
                delta_mes = ((preco_atual - preco_mes_passado) / preco_mes_passado) * 100

                # --- Exibição ---
                with cols[col_index % 4]:
                    st.divider()
                    nome_limpo = ticker.replace('.SA', '')
                    st.subheader(f"{nome_limpo}")

                    st.metric(
                        label="Preço Atual",
                        value=f"R$ {preco_atual:.2f}",
                        delta=f"{delta_dia:.2f}% (Hoje)"
                    )
                    
                    txt_mes = cor_variacao(delta_mes)
                    st.markdown(f"30 Dias: {txt_mes}")
                    
                    # --- CORREÇÃO DO GRÁFICO ---
                    dados_grafico = serie_acao.tail(30).to_frame(name="Valor")
                    
                    # CORREÇÃO: A cor precisa estar dentro de uma lista ["#HEX"]
                    # #00C805 é um verde neon estilo financeiro
                    # #FF2B2B é um vermelho estilo financeiro
                    cor_hex = ["#00C805"] if delta_mes > 0 else ["#FF2B2B"]
                    
                    st.line_chart(dados_grafico, y="Valor", height=120, color=cor_hex)
                
                col_index += 1

            except Exception:
                continue
        
        st.caption(f"Última atualização: {pd.Timestamp.now().strftime('%H:%M:%S')}")

    except Exception as e:
        st.error(f"Erro principal: {e}")

# --- Execução ---
if tickers_input:
    exibir_painel(tickers_input)
else:
    st.info("Digite os códigos das ações na barra lateral para começar.")