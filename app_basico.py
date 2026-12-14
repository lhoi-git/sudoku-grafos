"""Sudoku como coloração de grafos (versão simples)."""
import random
import time

import networkx as nx
import streamlit as st

st.title("Sudoku e Coloração de Grafos")


# ---------- 1. O grafo ----------
def criar_grafo():
    """Cada célula é um vértice (0 a 80). Duas células ficam ligadas
    se estiverem na mesma linha, na mesma coluna ou no mesmo bloco 3x3."""
    grafo = nx.Graph()
    grafo.add_nodes_from(range(81))
    for a in range(81):
        for b in range(a + 1, 81):
            linha_a, coluna_a = a // 9, a % 9
            linha_b, coluna_b = b // 9, b % 9
            mesma_linha = linha_a == linha_b
            mesma_coluna = coluna_a == coluna_b
            mesmo_bloco = (linha_a // 3 == linha_b // 3) and (coluna_a // 3 == coluna_b // 3)
            if mesma_linha or mesma_coluna or mesmo_bloco:
                grafo.add_edge(a, b)
    return grafo


grafo = criar_grafo()


# ---------- 2. O algoritmo (DSATUR) ----------
def cores_livres(vertice, cores):
    """Cores de 1 a 9 que nenhum vizinho do vértice está usando."""
    usadas = [cores[vizinho] for vizinho in grafo[vertice]]
    return [c for c in range(1, 10) if c not in usadas]


def escolher_vertice(cores):
    """Entre os vértices sem cor, pega o que tem MENOS cores livres."""
    melhor = None
    for v in range(81):
        if cores[v] == 0:
            if melhor is None or len(cores_livres(v, cores)) < len(cores_livres(melhor, cores)):
                melhor = v
    return melhor


def colorir(cores, embaralhar=False):
    """Colore todos os vértices. Se travar, volta atrás (backtracking)."""
    vertice = escolher_vertice(cores)
    if vertice is None:  # todos já têm cor: terminou
        return True
    opcoes = cores_livres(vertice, cores)
    if embaralhar:
        random.shuffle(opcoes)
    for cor in opcoes:
        cores[vertice] = cor
        if colorir(cores, embaralhar):
            return True
        cores[vertice] = 0  # não deu certo, desfaz e tenta outra cor
    return False


# ---------- 3. Gerar o tabuleiro ----------
def gerar_tabuleiro(qtd_pistas):
    """Cria um Sudoku completo e esconde as células, deixando só as pistas."""
    completo = [0] * 81
    colorir(completo, embaralhar=True)
    posicoes_das_pistas = random.sample(range(81), qtd_pistas)
    tabuleiro = [0] * 81
    for p in posicoes_das_pistas:
        tabuleiro[p] = completo[p]
    return tabuleiro


# ---------- 4. Desenhar o tabuleiro ----------
def desenhar(tabuleiro, pistas):
    html = "<table style='border-collapse:collapse; margin:auto'>"
    for linha in range(9):
        html += "<tr>"
        for coluna in range(9):
            v = linha * 9 + coluna
            numero = tabuleiro[v] if tabuleiro[v] else ""
            if pistas[v]:
                estilo = "font-weight:bold; background:#ddd; color:#000;"  # pista
            else:
                estilo = "color:#1565c0;"  # preenchido pelo algoritmo
            topo = 3 if linha % 3 == 0 else 1
            esquerda = 3 if coluna % 3 == 0 else 1
            html += (f"<td style='{estilo} width:36px; height:36px; text-align:center;"
                     f" border:1px solid #888; border-top:{topo}px solid #000;"
                     f" border-left:{esquerda}px solid #000;'>{numero}</td>")
        html += "</tr>"
    html += "</table>"
    st.markdown(html, unsafe_allow_html=True)


# ---------- 5. A página ----------
qtd = st.slider("Quantidade de pistas", 17, 81, 30)

# session_state guarda os dados enquanto a página é recarregada
if "pistas" not in st.session_state or st.button("Gerar tabuleiro"):
    st.session_state.pistas = gerar_tabuleiro(qtd)
    st.session_state.tabuleiro = st.session_state.pistas.copy()
    st.session_state.tempo = None

if st.button("Resolver"):
    tabuleiro = st.session_state.pistas.copy()
    inicio = time.perf_counter()
    colorir(tabuleiro)
    st.session_state.tempo = (time.perf_counter() - inicio) * 1000
    st.session_state.tabuleiro = tabuleiro

desenhar(st.session_state.tabuleiro, st.session_state.pistas)
st.caption("Cinza e negrito: pistas. Azul: preenchido pelo algoritmo.")

if st.session_state.tempo is not None:
    st.write(f"Tempo de execução: {st.session_state.tempo:.2f} ms")
