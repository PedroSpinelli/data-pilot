"""Data Pilot — painel de vendas que também conversa.

Rode com: streamlit run app.py
Dois menus: Painel (cards + filtro + gráficos Plotly) e Conversa com os dados
(chat que chama ferramentas de métrica via OpenRouter).
"""
import os

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

import metrics
from llm import perguntar
from preprocess import carregar

load_dotenv()
st.set_page_config(page_title="Data Pilot", page_icon="🧭", layout="wide")


@st.cache_data
def dados() -> pd.DataFrame:
    return carregar()


def brl(v: float) -> str:
    return f"R$ {v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


df = dados()
menu = st.sidebar.radio("Menu", ["📊 Painel", "💬 Conversa com os dados"])
st.sidebar.caption("O Python calcula, a IA só explica.")

if menu == "📊 Painel":
    st.title("🧭 Data Pilot — Painel de Vendas")
    categoria = st.selectbox("Filtrar por categoria",
                             ["Todas"] + sorted(df["categoria"].unique()))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Receita total", brl(metrics.receita_total(df, categoria)))
    c2.metric("Pedidos concluídos", metrics.total_pedidos(df, categoria))
    c3.metric("Ticket médio", brl(metrics.ticket_medio(df, categoria)))
    c4.metric("Receita média/cliente", brl(metrics.receita_media_por_cliente(df, categoria)))
    c5, c6 = st.columns(2)
    c5.metric("Clientes únicos", metrics.clientes_unicos(df, categoria))
    c6.metric("Taxa de cancelamento", f"{metrics.taxa_cancelamento(df, categoria):.2f}%")

    mensal = pd.DataFrame(metrics.receita_por_mes(df, categoria))
    st.subheader("Receita por mês")
    st.plotly_chart(px.bar(mensal, x="mes", y="receita",
                           labels={"mes": "Mês", "receita": "Receita (R$)"}),
                    width='stretch')

    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Receita por categoria")
        por_cat = pd.DataFrame(metrics.receita_por_categoria(df))
        st.plotly_chart(px.bar(por_cat, x="categoria", y="receita",
                               labels={"categoria": "Categoria", "receita": "Receita (R$)"}),
                        width='stretch')
    with col_b:
        st.subheader("Top 5 cidades que mais vendem")
        cidades = pd.DataFrame(metrics.top_cidades(df, 5))
        st.plotly_chart(px.bar(cidades, x="receita", y="cidade", orientation="h",
                               labels={"cidade": "Cidade", "receita": "Receita (R$)"}),
                        width='stretch')
else:
    st.title("💬 Conversa com os dados")
    if not os.getenv("OPENROUTER_API_KEY", "").strip():
        st.info("Modo demonstração local (sem OPENROUTER_API_KEY no .env): as mesmas "
                "ferramentas de métrica são chamadas, então os números batem com o painel.")
    st.caption("Exemplos: “Qual a receita total?” · “Quais as cidades que mais vendem?” · "
               "“Qual a taxa de cancelamento?” · “Receita entre 2025-06-01 e 2025-06-30?”")
    if "historico" not in st.session_state:
        st.session_state.historico = []
    for papel, texto in st.session_state.historico:
        with st.chat_message(papel):
            st.markdown(texto)
    pergunta = st.chat_input("Pergunte em português…")
    if pergunta:
        st.session_state.historico.append(("user", pergunta))
        with st.chat_message("user"):
            st.markdown(pergunta)
        try:
            ferramenta, resposta = perguntar(df, pergunta)
            texto = f"{resposta}\n\n_Ferramenta chamada: `{ferramenta}`_"
        except Exception as exc:  # modelo gratuito pode falhar às vezes
            texto = f"Não consegui responder agora ({exc}). Tente de novo."
        st.session_state.historico.append(("assistant", texto))
        with st.chat_message("assistant"):
            st.markdown(texto)
