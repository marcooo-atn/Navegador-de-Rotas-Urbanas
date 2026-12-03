"""Medições de apoio ao estudo de caso ENADE (matriz × lista de adjacência).

Para vários tamanhos, constrói um grafo esparso (grau médio ~4, como uma rede
de ruas) nas duas representações e mede memória retida (tracemalloc) e tempo
de um percurso completo (DFS). Depois ESTIMA, por extrapolação, o custo para
500 mil locais. A matriz de 500 mil vértices NÃO é alocada: o valor é cálculo.

Uso (na raiz do projeto):
    python3 -m benchmark.estudo_de_caso
Gera benchmark/resultados/estudo_de_caso.csv e estudo_de_caso.md.
"""
import csv
import os
import random
import sys
import time
import tracemalloc

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tads.grafo import Grafo
from tads.grafo_lista import GrafoLista

TAMANHOS = (500, 1000, 2000, 4000)
ARESTAS_POR_VERTICE = 2          # grau médio ≈ 4
SEMENTE = 42
GRANDE = 500_000
BYTES_PONTEIRO = 8
PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados")


def arestas_aleatorias(n: int):
    """Pares (u, v, peso) de um grafo esparso; mesma semente nas duas versões."""
    gerador = random.Random(SEMENTE + n)
    pares = []
    for u in range(n):
        for _ in range(ARESTAS_POR_VERTICE):
            v = gerador.randrange(n)
            if v != u:
                pares.append((u, v, 1 + gerador.randrange(9)))
    return pares


def construir(classe, n: int, arestas):
    grafo = classe(n)
    for _ in range(n):
        grafo.adicionar_vertice()
    for u, v, peso in arestas:
        grafo.adicionar_aresta(u, v, peso)
    return grafo


def medir(classe, n: int, arestas):
    """(memória em KB retida pelo grafo, segundos de uma DFS completa)."""
    tracemalloc.start()
    grafo = construir(classe, n, arestas)
    memoria = tracemalloc.get_traced_memory()[0] / 1024
    tracemalloc.stop()
    inicio = time.perf_counter()
    visitados = len(grafo.alcancaveis(0))
    tempo = time.perf_counter() - inicio
    return memoria, tempo, visitados


def main() -> None:
    os.makedirs(PASTA, exist_ok=True)
    linhas = []
    for n in TAMANHOS:
        arestas = arestas_aleatorias(n)
        for nome, classe in (("matriz", Grafo), ("lista", GrafoLista)):
            print(f"{nome} n={n} ...", flush=True)
            memoria, tempo, visitados = medir(classe, n, arestas)
            linhas.append((nome, n, len(arestas), memoria, tempo, visitados))
    with open(os.path.join(PASTA, "estudo_de_caso.csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["representacao", "n", "arestas_geradas", "memoria_kb", "dfs_s", "alcancados"])
        for nome, n, a, m, t, v in linhas:
            escritor.writerow([nome, n, a, f"{m:.1f}", f"{t:.6f}", v])

    texto = ["| Representação | n | Memória (KB) | DFS completa (s) | Alcançados |",
             "|---|---:|---:|---:|---:|"]
    for nome, n, a, m, t, v in linhas:
        texto.append(f"| {nome} | {n} | {m:,.0f} | {t:.5f} | {v} |")

    # Estimativas para 500 mil locais (extrapolação, nada disso é alocado).
    ultimo_n = TAMANHOS[-1]
    lista = [l for l in linhas if l[0] == "lista" and l[1] == ultimo_n][0]
    arestas_totais = GRANDE * ARESTAS_POR_VERTICE
    bytes_por_aresta = lista[3] * 1024 / lista[2]
    matriz_tb = GRANDE * GRANDE * BYTES_PONTEIRO / 1e12
    lista_mb = arestas_totais * bytes_por_aresta / 1e6
    tempo_lista = [l for l in linhas if l[0] == "lista" and l[1] == ultimo_n][0][4]
    tempo_matriz = [l for l in linhas if l[0] == "matriz" and l[1] == ultimo_n][0][4]
    fator_v = GRANDE / ultimo_n
    texto += ["",
              f"**Estimativa para {GRANDE:,} locais (grau médio ≈ {2 * ARESTAS_POR_VERTICE}):**",
              f"- Matriz: {GRANDE:,}² = {GRANDE * GRANDE:.2e} células x {BYTES_PONTEIRO} bytes "
              f"≈ {matriz_tb:.1f} TB só em ponteiros (inviável).",
              f"- Lista: ≈ {bytes_por_aresta:.0f} bytes por aresta medidos x {arestas_totais:,} arestas "
              f"≈ {lista_mb:.0f} MB.",
              f"- Tempo de DFS: lista cresce ~V+E (≈ {tempo_lista * fator_v:.1f} s por extrapolação linear); "
              f"matriz cresce ~V² (≈ {tempo_matriz * fator_v ** 2 / 3600:.1f} h por extrapolação quadrática).",
              "- Valores extrapolados: indicam ordem de grandeza, não medições."]
    texto = "\n".join(texto)
    with open(os.path.join(PASTA, "estudo_de_caso.md"), "w", encoding="utf-8") as f:
        f.write(texto + "\n")
    print("\n" + texto)


if __name__ == "__main__":
    main()
