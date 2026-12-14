"""
Sudoku 9x9 como Coloração de Grafos  |  Streamlit + NetworkX + NumPy + Plotly

Modelo: G=(V,E), |V|=81 (célula (r,c) -> v=9r+c), aresta entre células da mesma
linha, coluna ou bloco 3x3 (grau 20, |E|=810). Números 1..9 = 9 cores.
Pistas = vértices pré-coloridos. Resolver = achar uma coloração própria
(nenhuma aresta com extremos de mesma cor) que estenda a coloração parcial.
"""
import random
import time

import networkx as nx
import numpy as np
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Sudoku em Coloração de Grafos", page_icon="🧩", layout="wide")

PALETTE = ["#ff6b6b", "#4ecb71", "#ffe066", "#5c8dff", "#ffa94d",
           "#c77dff", "#4dd4e8", "#ff8ad8", "#b5e36b"]
MODES = ["Números", "Apenas cores", "Híbrido"]
NAIVE_CAP = 200_000  # limite de tentativas do algoritmo sem heurística


# ============================ 1. MODELAGEM DO GRAFO ============================
@st.cache_resource
def build_graph():
    """Constrói G=(V,E): 81 vértices; aresta se mesma linha, coluna ou bloco."""
    G = nx.Graph()
    G.add_nodes_from(range(81))
    for v in range(81):
        r, c = divmod(v, 9)
        for w in range(v + 1, 81):
            r2, c2 = divmod(w, 9)
            if r == r2 or c == c2 or (r // 3 == r2 // 3 and c // 3 == c2 // 3):
                G.add_edge(v, w)
    assert all(d == 20 for _, d in G.degree())  # cada vértice tem grau 20
    return G


G = build_graph()
ADJ = [list(G[v]) for v in range(81)]


def layout_positions():
    """9 clusters circulares (blocos 3x3 em grade); 9 células por círculo."""
    xs, ys = np.zeros(81), np.zeros(81)
    for v in range(81):
        r, c = divmod(v, 9)
        b, i = (r // 3) * 3 + c // 3, (r % 3) * 3 + c % 3
        a = 2 * np.pi * i / 9 + np.pi / 2
        xs[v] = (b % 3) * 3.8 + 1.3 * np.cos(a)
        ys[v] = -(b // 3) * 3.8 + 1.3 * np.sin(a)
    return xs, ys


XS, YS = layout_positions()


# ============================ 2. ALGORITMOS DE COLORAÇÃO =======================
def available(col, v):
    """Cores livres de v = {1..9} menos as cores dos vizinhos (saturação)."""
    used = {col[w] for w in ADJ[v]}
    return [k for k in range(1, 10) if k not in used]


def search(col, stats, mrv=True, rand=False, limit=1, sols=None, trace=None):
    """Backtracking de coloração. col é alterada in-place.
    mrv=True : DSATUR/MRV -> próximo vértice = o de MENOS cores disponíveis
               (maior saturação).
    mrv=False: sequencial simples -> primeiro vértice vazio, sem heurística.
    Para quando acha `limit` soluções (limit=2 verifica unicidade).
    stats: tries (atribuições), bt (retrocessos), cap (limite de tentativas)."""
    best, bopts = None, None
    for v in range(81):
        if col[v]:
            continue
        opts = available(col, v)
        if best is None or (mrv and len(opts) < len(bopts)):
            best, bopts = v, opts
        if not mrv or len(opts) <= 1:
            break
    if best is None:  # todos coloridos: solução completa
        sols.append(col[:])
        return len(sols) >= limit
    if rand:
        random.shuffle(bopts)
    for k in bopts:
        col[best] = k
        stats["tries"] += 1
        if stats["tries"] > stats["cap"]:
            raise TimeoutError
        if trace is not None:
            trace.append((best, k))
        if search(col, stats, mrv, rand, limit, sols, trace):
            return True
        col[best] = 0
        stats["bt"] += 1
        if trace is not None:
            trace.append((best, 0))
    return False


def run(col, mrv, limit=1):
    """Executa um algoritmo medindo tempo (perf_counter) e tentativas."""
    stats = {"tries": 0, "bt": 0, "cap": 10**7 if mrv else NAIVE_CAP}
    sols, work = [], col[:]
    t0 = time.perf_counter()
    try:
        search(work, stats, mrv, limit=limit, sols=sols)
        status = "ok" if sols else "sem solução"
    except TimeoutError:
        status = "limite excedido"
    return {"t": (time.perf_counter() - t0) * 1000, "tries": stats["tries"],
            "bt": stats["bt"], "sols": sols, "status": status}


def conflicts(col):
    """Vértices que violam alguma aresta (vizinho com a mesma cor)."""
    return {v for v in range(81) if col[v] and any(col[w] == col[v] for w in ADJ[v])}


def generate(k):
    """Colore o grafo vazio com DSATUR aleatório e revela k células."""
    full, sols = [0] * 81, []
    search(full, {"tries": 0, "bt": 0, "cap": 10**7}, rand=True, sols=sols)
    keep = random.sample(range(81), k)
    return [sols[0][v] if v in keep else 0 for v in range(81)]


# ============================ 3. ESTADO ========================================
S = st.session_state


def new_board(k):
    S.puzzle, S.user = generate(k), [0] * 81
    S.solved = S.stats = S.duel = S.uniq = None


if "puzzle" not in S:
    new_board(30)


def current():
    if S.solved:
        return S.solved
    return [S.puzzle[v] or S.user[v] for v in range(81)]


# ============================ 4. VISUALIZAÇÃO ==================================
def board_html(col, puzzle, user, mode, bad, hl=None):
    """Tabuleiro HTML. Pistas: negrito+sombreado+borda; usuário: roxo; algoritmo: azul itálico."""
    rows = []
    for r in range(9):
        tds = []
        for c in range(9):
            v = r * 9 + c
            k = col[v]
            colored = mode != "Números" and k
            bg = PALETTE[k - 1] if colored else "#fff"
            fg, fw, fs, deco, sh = "#111", "400", "normal", "none", ""
            if puzzle[v]:
                fw, sh = "900", "box-shadow:inset 0 0 0 3px #111;"
                if mode == "Números":
                    bg = "#d5d9e6"
            elif user[v]:
                fg, fw, deco = ("#111" if colored else "#7b1fa2"), "700", "underline"
            elif k:
                fg, fs = ("#111" if colored else "#1565c0"), "italic"
            if v in bad:
                bg, fg = "#ff3b3b", "#fff"
            if v == hl:
                sh += "outline:3px solid #ff9800;"
            txt = str(k) if k and mode != "Apenas cores" else ""
            bw = (3 if r % 3 == 0 else 1, 3 if c % 3 == 2 else 1, 3 if r % 3 == 2 else 1, 3 if c % 3 == 0 else 1)
            tds.append(f'<td style="background:{bg};color:{fg};font-weight:{fw};font-style:{fs};'
                       f'text-decoration:{deco};{sh}border-width:{bw[0]}px {bw[1]}px {bw[2]}px {bw[3]}px">{txt}</td>')
        rows.append("<tr>" + "".join(tds) + "</tr>")
    return ("<style>.sd{border-collapse:collapse;width:100%;max-width:470px;margin:auto;table-layout:fixed}"
            ".sd td{height:0;aspect-ratio:1;text-align:center;border-style:solid;border-color:#222;padding:0;"
            "font-size:clamp(14px,4.6vw,24px)}</style><table class='sd'>" + "".join(rows) + "</table>")


# arestas: coordenadas fixas (o grafo nunca muda)
EX, EY = [], []
for _u, _v in G.edges:
    EX += [XS[_u], XS[_v], None]
    EY += [YS[_u], YS[_v], None]


def graph_fig(col, puzzle, user, mode, bad, sel=None):
    """Grafo em 9 clusters. Raio-X: destaca a célula `sel` e suas 20 arestas."""
    fig = go.Figure(go.Scatter(x=EX, y=EY, mode="lines", hoverinfo="skip",
                               line=dict(color="rgba(130,130,150,0.18)", width=0.6)))
    nb = set(ADJ[sel]) if sel is not None else set()
    if sel is not None:
        sx, sy = [], []
        for w in ADJ[sel]:
            sx += [XS[sel], XS[w], None]
            sy += [YS[sel], YS[w], None]
        fig.add_trace(go.Scatter(x=sx, y=sy, mode="lines", hoverinfo="skip",
                                 line=dict(color="#ff6f00", width=2.2)))
    fills, lc, lw, txt, hov = [], [], [], [], []
    for v in range(81):
        k = col[v]
        colored = mode != "Números"
        if colored:
            fills.append(PALETTE[k - 1] if k else "#f2f2f2")
        else:
            fills.append("#d5d9e6" if puzzle[v] else "#fff")
        lc.append("#555"); lw.append(1)
        if puzzle[v]: lc[-1], lw[-1] = "#000", 3
        if v in nb: lc[-1], lw[-1] = "#ff6f00", 3
        if v in bad: lc[-1], lw[-1] = "#e00000", 5
        if v == sel: lc[-1], lw[-1] = "#000", 6
        txt.append(str(k) if k and mode != "Apenas cores" else "")
        origem = "pista" if puzzle[v] else ("sua jogada" if user[v] else "algoritmo" if k else "vazia")
        hov.append(f"Linha {v // 9 + 1}, Coluna {v % 9 + 1}: {k or '—'} ({origem})")
    fig.add_trace(go.Scatter(x=XS, y=YS, mode="markers+text", text=txt, hovertext=hov, hoverinfo="text",
                             textfont=dict(color="#111", size=13),
                             marker=dict(size=26, color=fills, line=dict(color=lc, width=lw))))
    fig.update_layout(showlegend=False, height=620, margin=dict(l=0, r=0, t=0, b=0),
                      xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor="x"),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    return fig


# ============================ 5. INTERFACE =====================================
with st.sidebar:
    st.header("⚙️ Controles")
    k = st.slider("Pistas iniciais", 17, 81, 30)
    st.caption("17 é o mínimo matemático comprovado (2012) para um Sudoku 9×9 ter solução única.")
    if st.button("🎲 Gerar Novo Tabuleiro", use_container_width=True):
        new_board(k)
    mode = st.radio("Visualização cromática", MODES)
    st.subheader("Célula selecionada")
    sr = st.selectbox("Linha", range(1, 10))
    sc = st.selectbox("Coluna", range(1, 10))
    sel = (sr - 1) * 9 + sc - 1
    xray = st.checkbox("Raio-X de adjacência", True)
    st.subheader("Desafio manual")
    val = st.selectbox("Valor (0 apaga)", range(0, 10))
    if st.button("✍️ Aplicar na célula", use_container_width=True):
        if S.puzzle[sel]:
            st.warning("Essa célula é uma pista e não pode ser alterada.")
        else:
            S.user[sel], S.solved = val, None
    if st.button("🧹 Limpar minhas jogadas", use_container_width=True):
        S.user, S.solved = [0] * 81, None

st.title("🧩 Sudoku como Coloração de Grafos")
tab1, tab2, tab3 = st.tabs(["Tabuleiro", "Grafo", "Duelo e unicidade"])

with tab1:
    b1, b2 = st.columns(2)
    solve = b1.button("🎨 Resolver via Coloração de Grafos", use_container_width=True)
    anim = b2.button("▶️ Simular Coloração Passo a Passo", use_container_width=True)
    c1, c2 = st.columns(2)
    delay = c1.slider("Pausa entre quadros (s)", 0.0, 0.5, 0.05)
    with_graph = c2.checkbox("Animar também o grafo", False)

    start = [S.puzzle[v] or S.user[v] for v in range(81)]
    if solve:
        if conflicts(start):
            st.error("Há conflitos nas suas jogadas (células em vermelho). Corrija antes de resolver.")
        else:
            res = run(start, mrv=True)
            if res["sols"]:
                S.solved, S.stats = res["sols"][0], res
            else:
                st.error("Sem solução com suas jogadas atuais. Use “Limpar minhas jogadas”.")

    cur = current()
    bad = conflicts(cur)
    if bad:
        st.warning(f"⚠️ {len(bad)} células violam arestas do grafo (mesma cor na linha, coluna ou bloco).")
    board_ph = st.empty()
    graph_ph = st.empty() if with_graph else None
    board_ph.markdown(board_html(cur, S.puzzle, S.user, mode, bad), unsafe_allow_html=True)
    st.caption("Pista: negrito, sombreado e borda reforçada · Roxo sublinhado: sua jogada · Azul itálico: algoritmo · Vermelho: conflito")
    if S.stats and S.solved:
        m = st.columns(3)
        m[0].metric("Tempo (ms)", f"{S.stats['t']:.2f}")
        m[1].metric("Tentativas", S.stats["tries"])
        m[2].metric("Retrocessos", S.stats["bt"])

    if anim and not conflicts(start):
        trace, sols = [], []
        try:
            search(start[:], {"tries": 0, "bt": 0, "cap": 10**6}, trace=trace, sols=sols)
        except TimeoutError:
            pass
        col, step = start[:], max(1, len(trace) // 150)
        for i, (v, kk) in enumerate(trace):
            col[v] = kk
            if i % step == 0 or i == len(trace) - 1:
                board_ph.markdown(board_html(col, S.puzzle, S.user, mode, set(), hl=v), unsafe_allow_html=True)
                if with_graph:
                    graph_ph.plotly_chart(graph_fig(col, S.puzzle, S.user, mode, set(), v),
                                          use_container_width=True, key=f"a{i}")
                time.sleep(delay)
        if sols:
            S.solved = sols[0]
        st.success(f"Animação concluída: {len(trace)} eventos (atribuições e retrocessos).")

with tab2:
    cur, bad = current(), conflicts(current())
    st.plotly_chart(graph_fig(cur, S.puzzle, S.user, mode, bad, sel if xray else None),
                    use_container_width=True, key="main_graph")
    if xray:
        blocked = sorted({cur[w] for w in ADJ[sel] if cur[w]})
        free = [x for x in range(1, 10) if x not in blocked]
        dot = lambda x: f"<span style='background:{PALETTE[x - 1]};color:#111;padding:2px 8px;border-radius:10px;margin:2px;display:inline-block'>{x}</span>"
        st.markdown(f"**Raio-X da célula (linha {sr}, coluna {sc})** — 20 vizinhos (laranja).<br>"
                    f"🚫 Cores bloqueadas: {''.join(dot(x) for x in blocked) or '—'}<br>"
                    f"✅ Cores possíveis: {''.join(dot(x) for x in free) or '—'}", unsafe_allow_html=True)

with tab3:
    d1, d2 = st.columns(2)
    if d1.button("⚔️ Duelo de Algoritmos", use_container_width=True):
        base = [S.puzzle[v] or S.user[v] for v in range(81)]
        S.duel = {"DSATUR / MRV": run(base, True), "Sequencial simples": run(base, False)}
    if d2.button("🔎 Verificar unicidade", use_container_width=True):
        base = [S.puzzle[v] or S.user[v] for v in range(81)]
        S.uniq = len(run(base, True, limit=2)["sols"])
    if S.duel:
        st.table({n: {"Tempo (ms)": round(r["t"], 2), "Tentativas": r["tries"],
                      "Retrocessos": r["bt"], "Resultado": r["status"]} for n, r in S.duel.items()})
        st.caption(f"O algoritmo sequencial para após {NAIVE_CAP:,} tentativas.")
    if S.uniq is not None:
        (st.success if S.uniq == 1 else st.info)(
            "Solução única ✔" if S.uniq == 1 else
            "Múltiplas soluções (busca interrompida ao achar a 2ª)." if S.uniq == 2 else "Nenhuma solução.")

# ============================ GUIA DE USO ======================================
# Local:  pip install -r requirements.txt  &&  streamlit run app.py
# Nuvem:  1) suba app.py e requirements.txt para um repositório público no GitHub;
#         2) entre em https://share.streamlit.io com sua conta GitHub;
#         3) "Create app" -> escolha o repositório, branch e arquivo app.py -> Deploy;
#         4) copie o link público (*.streamlit.app) para a entrega.
