"""Demonstração do desbalanceamento da BST (item 3.4).

Insere as mesmas chaves em duas ordens (embaralhada e já ordenada) e mede a
altura da árvore, o tempo de construção e o tempo médio de busca.

Uso (na raiz do projeto):
    python3 -m benchmark.balanceamento
Gera benchmark/resultados/balanceamento.csv, balanceamento.md e balanceamento.png.
"""
import csv
import os
import random
import sys
import time

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tads.arvore_bst import ArvoreBST
from tads.lista_estatica import ListaEstatica

TAMANHOS = (500, 1000, 2000, 5000, 10000)
CONSULTAS = 1000
SEMENTE = 42
PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados")


def chaves_ordenadas(n: int) -> ListaEstatica:
    chaves = ListaEstatica(n)
    for i in range(n):
        chaves.inserir_fim(f"local {i:06d}")
    return chaves


def chaves_embaralhadas(n: int) -> ListaEstatica:
    chaves = chaves_ordenadas(n)
    gerador = random.Random(SEMENTE + n)
    for i in range(n - 1, 0, -1):
        j = gerador.randrange(i + 1)
        chaves[i], chaves[j] = chaves[j], chaves[i]
    return chaves


def medir(chaves: ListaEstatica):
    """Devolve (altura, tempo de construção em s, µs por busca)."""
    arvore = ArvoreBST()
    inicio = time.perf_counter()
    for chave in chaves:
        arvore.inserir(chave)
    construcao = time.perf_counter() - inicio
    gerador = random.Random(SEMENTE)
    alvos = ListaEstatica(CONSULTAS)
    for _ in range(CONSULTAS):
        alvos.inserir_fim(chaves[gerador.randrange(len(chaves))])
    inicio = time.perf_counter()
    for alvo in alvos:
        assert arvore.buscar(alvo) is not None
    busca = (time.perf_counter() - inicio) / CONSULTAS * 1e6
    return arvore.altura(), construcao, busca


def gerar_grafico(linhas, caminho_png: str) -> bool:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib não instalado: gráfico não gerado.")
        return False
    fig, (e1, e2) = plt.subplots(1, 2, figsize=(11, 4.2))
    for ordem in ("embaralhada", "ordenada"):
        ns = [l[0] for l in linhas if l[1] == ordem]
        e1.plot(ns, [l[2] for l in linhas if l[1] == ordem], marker="o", label=ordem)
        e2.plot(ns, [l[4] for l in linhas if l[1] == ordem], marker="o", label=ordem)
    for eixo, titulo, rotulo in ((e1, "Altura da BST", "altura (níveis)"),
                                 (e2, "Tempo médio de busca", "µs por busca")):
        eixo.set_xscale("log")
        eixo.set_yscale("log")
        eixo.set_xlabel("n (chaves inseridas)")
        eixo.set_ylabel(rotulo)
        eixo.set_title(titulo)
        eixo.grid(True, which="both", alpha=0.3)
        eixo.legend()
    fig.tight_layout()
    fig.savefig(caminho_png, dpi=130)
    plt.close(fig)
    return True


def main() -> None:
    os.makedirs(PASTA, exist_ok=True)
    linhas = []
    for n in TAMANHOS:
        for ordem, gerar in (("embaralhada", chaves_embaralhadas), ("ordenada", chaves_ordenadas)):
            print(f"n={n} ordem {ordem} ...", flush=True)
            altura, construcao, busca = medir(gerar(n))
            linhas.append((n, ordem, altura, construcao, busca))
    with open(os.path.join(PASTA, "balanceamento.csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["n", "ordem", "altura", "construcao_s", "us_por_busca"])
        for n, ordem, altura, construcao, busca in linhas:
            escritor.writerow([n, ordem, altura, f"{construcao:.6f}", f"{busca:.3f}"])
    tabela = ("| n | ordem | altura | construção (s) | µs por busca |\n|---:|---|---:|---:|---:|\n"
              + "\n".join(f"| {n} | {o} | {a} | {c:.4f} | {b:.2f} |" for n, o, a, c, b in linhas))
    with open(os.path.join(PASTA, "balanceamento.md"), "w", encoding="utf-8") as f:
        f.write(tabela + "\n")
    print("\n" + tabela)
    if gerar_grafico(linhas, os.path.join(PASTA, "balanceamento.png")):
        print("Gráfico salvo em benchmark/resultados/balanceamento.png")


if __name__ == "__main__":
    main()
