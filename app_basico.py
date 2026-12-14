"""Sudoku 9x9 como coloração de grafos (versão básica)."""
import random
import time

import networkx as nx
import streamlit as st

st.set_page_config(page_title="Sudoku e Grafos", page_icon="🧩")


def build_graph():
    """81 vértices; aresta se a mesma linha, coluna ou bloco 3x3."""
    G = nx.Graph()
    G.add_nodes_from(range(81))
    for v in range(81):
        for w in range(v + 1, 81):
            r1, c1, r2, c2 = v // 9, v % 9, w // 9, w % 9
            if r1 == r2 or c1 == c2 or (r1 // 3 == r2 // 3 and c1 // 3 == c2 // 3):
                G.add_edge(v, w)
    return G


G = build_graph()


def livres(col, v):
    usadas = {col[w] for w in G[v]}
    return [k for k in range(1, 10) if k not in usadas]


def colorir(col, aleatorio=False):
    """DSATUR: escolhe o vértice com menos cores livres; volta atrás se preciso."""
    melhor, opcoes = None, None
    for v in range(81):
        if col[v] == 0:
            o = livres(col, v)
            if melhor is None or len(o) < len(opcoes):
                melhor, opcoes = v, o
    if melhor is None:
        return True
    if aleatorio:
        random.shuffle(opcoes)
    for k in opcoes:
        col[melhor] = k
        if colorir(col, aleatorio):
            return True
        col[melhor] = 0
    return False


def novo_tabuleiro(pistas):
    cheio = [0] * 81
    colorir(cheio, aleatorio=True)
    manter = random.sample(range(81), pistas)
    return [cheio[v] if v in manter else 0 for v in range(81)]


def mostrar(tab, pistas):
    linhas = ""
    for r in range(9):
        linhas += "<tr>"
        for c in range(9):
            v = r * 9 + c
            n = tab[v] or ""
            estilo = "font-weight:bold;background:#ddd;" if pistas[v] else "color:#1565c0;"
            borda = f"border:1px solid #888;border-top:{3 if r % 3 == 0 else 1}px solid #000;"
            borda += f"border-left:{3 if c % 3 == 0 else 1}px solid #000;"
            linhas += f"<td style='{estilo}{borda}width:36px;height:36px;text-align:center'>{n}</td>"
        linhas += "</tr>"
    st.markdown(f"<table style='border-collapse:collapse;margin:auto;border-right:3px solid #000;"
                f"border-bottom:3px solid #000'>{linhas}</table>", unsafe_allow_html=True)


st.title("Sudoku e Coloração de Grafos")
n = st.slider("Quantidade de pistas", 17, 81, 30)

if "pistas" not in st.session_state or st.button("Gerar tabuleiro"):
    st.session_state.pistas = novo_tabuleiro(n)
    st.session_state.tab = st.session_state.pistas[:]
    st.session_state.tempo = None

if st.button("Resolver"):
    tab = st.session_state.pistas[:]
    t0 = time.perf_counter()
    colorir(tab)
    st.session_state.tempo = (time.perf_counter() - t0) * 1000
    st.session_state.tab = tab

mostrar(st.session_state.tab, st.session_state.pistas)
st.caption("Cinza e negrito: pistas. Azul: preenchido pelo algoritmo.")
if st.session_state.tempo is not None:
    st.write(f"Tempo de execução: {st.session_state.tempo:.2f} ms")
