# Sudoku como Coloração de Grafos

Aplicação web em Python que resolve o Sudoku 9×9 modelando o tabuleiro como um grafo e colorindo seus vértices. Projeto da Atividade 4 (Sudoku).

**App online:** https://sudoku-grafos-lhoi.streamlit.app

## Como o Sudoku vira um grafo

O tabuleiro é um grafo simples `G = (V, E)`:

- **Vértices:** cada célula `(r, c)` é um vértice `v = 9r + c`, totalizando 81.
- **Arestas:** duas células são ligadas se estão na mesma linha, na mesma coluna ou no mesmo bloco 3×3. Cada vértice tem grau 20, então `|E| = 810`.
- **Cores:** os números de 1 a 9 são as nove cores.
- **Pistas:** são vértices já coloridos, que não mudam.

Resolver o Sudoku é encontrar uma **coloração própria**: nenhuma aresta liga dois vértices da mesma cor, respeitando as cores das pistas.

## Algoritmos

- **DSATUR / MRV com backtracking (principal):** a cada passo escolhe o vértice sem cor com menos cores disponíveis (maior saturação). Se um vértice fica sem cor possível, volta atrás.
- **Backtracking sequencial (comparação):** usa o primeiro vértice vazio, sem heurística. Tem limite de 200.000 tentativas.
- **Gerador:** colore o grafo vazio com DSATUR de ordem aleatória e revela *k* células. O tabuleiro gerado tem pelo menos uma solução.
- **Unicidade:** a busca para ao encontrar a segunda solução.

## Funcionalidades

- Slider de 17 a 81 pistas e geração de tabuleiros aleatórios.
- Resolução por coloração de grafos, com tempo, tentativas e retrocessos.
- Pistas e números do algoritmo com estilos diferentes.
- Três modos de exibição: números, cores ou híbrido.
- Modo manual, com conflitos destacados em vermelho.
- Grafo em Plotly, com 9 clusters circulares (um por bloco).
- Raio-X de adjacência: destaca uma célula, suas 20 arestas e as cores bloqueadas e possíveis.
- Animação passo a passo, com atribuições e retrocessos.
- Duelo de algoritmos e verificação de unicidade.

## Resultados do duelo

Média de 20 tabuleiros aleatórios por quantidade de pistas, em um computador de teste. Os tempos variam conforme a máquina.

| Pistas | DSATUR: tentativas | DSATUR: tempo (ms) | Sequencial: tentativas | Sequencial: tempo (ms) |
|-------:|-------------------:|-------------------:|-----------------------:|-----------------------:|
| 17 | 95 | 1,6 | 19.096 | 27,1 |
| 25 | 83 | 0,9 | 15.909 | 21,0 |
| 30 | 60 | 0,6 | 2.485 | 3,3 |
| 40 | 41 | 0,2 | 212 | 0,3 |
| 50 | 31 | 0,1 | 46 | 0,1 |

Com poucas pistas, a heurística reduz muito o número de tentativas. Com muitas pistas, os dois algoritmos se aproximam.

## Como executar

Requer Python 3.9 ou superior.

```bash
pip install -r requirements.txt
streamlit run app.py
```

O app abre no navegador, em `http://localhost:8501`.

## Estrutura

```
app.py                  # aplicação completa (grafo, algoritmos, interface)
requirements.txt        # streamlit, networkx, plotly, numpy
.streamlit/config.toml  # tema escuro
```

## Tecnologias

Python, Streamlit, NetworkX, NumPy e Plotly.

## Autor

lhoi-git
