"""Benchmark das 4 formas de busca (item 3.3): sequencial, binária, BST, hash.

Para cada n (1.000, 10.000, 50.000) mede o tempo médio por busca (µs) de
1.000 nomes existentes sorteados com semente fixa, o tempo de preparo de cada
estrutura e a memória extra aproximada (tracemalloc, sem contar os registros).

Uso (na raiz do projeto):
    python3 -m benchmark.benchmark_busca
Gera benchmark/resultados/busca.csv, busca.md e busca.png.
"""
import csv
import operator
import os
import random
import sys
import time
import tracemalloc

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from algoritmos.busca import busca_binaria, busca_sequencial
from algoritmos.ordenacao import mergesort
from dominio.local import Local
from tads.arvore_bst import ArvoreBST
from tads.lista_estatica import ListaEstatica
from tads.tabela_hash import TabelaHash

TAMANHOS = (1000, 10000, 50000)
CONSULTAS = 1000
SEMENTE = 42
PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados")
ESTRUTURAS = ("sequencial", "binaria", "bst", "hash")
NOME = operator.attrgetter("nome")


def gerar_locais(n: int) -> ListaEstatica:
    """n registros com nomes únicos, em ordem embaralhada (semente fixa)."""
    indices = ListaEstatica.preenchida(n, 0)
    for i in range(n):
        indices[i] = i
    gerador = random.Random(SEMENTE + n)
    for i in range(n - 1, 0, -1):
        j = gerador.randrange(i + 1)
        indices[i], indices[j] = indices[j], indices[i]
    locais = ListaEstatica(n)
    for i in range(n):
        locais.inserir_fim(Local(indices[i], f"local {indices[i]:06d}", "B", "C", 3.0))
    return locais


def sortear_alvos(locais: ListaEstatica, quantidade: int) -> ListaEstatica:
    gerador = random.Random(SEMENTE)
    alvos = ListaEstatica(quantidade)
    for _ in range(quantidade):
        alvos.inserir_fim(locais[gerador.randrange(len(locais))].nome)
    return alvos


def construir_bst(locais: ListaEstatica) -> ArvoreBST:
    arvore = ArvoreBST()
    for local in locais:
        arvore.inserir(local.nome, local)
    return arvore


def construir_hash(locais: ListaEstatica) -> TabelaHash:
    tabela = TabelaHash()
    for local in locais:
        tabela.inserir(local.nome, local)
    return tabela


def construir_ordenado(locais: ListaEstatica) -> ListaEstatica:
    copia = locais.copiar()
    mergesort(copia, NOME)
    return copia


def memoria_kb(construtor, locais) -> float:
    """Memória retida pela estrutura construída (os registros já existiam)."""
    tracemalloc.start()
    estrutura = construtor(locais)
    atual, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    del estrutura
    return atual / 1024


def cronometrar(funcao) -> float:
    inicio = time.perf_counter()
    funcao()
    return time.perf_counter() - inicio


def medir_tamanho(n: int):
    """Lista de linhas (estrutura, n, metrica, valor) para um tamanho n."""
    locais = gerar_locais(n)
    alvos = sortear_alvos(locais, CONSULTAS)
    linhas = []

    inicio = time.perf_counter()
    ordenado = construir_ordenado(locais)
    t_ord = time.perf_counter() - inicio
    t_bst_inicio = time.perf_counter()
    arvore = construir_bst(locais)
    t_bst = time.perf_counter() - t_bst_inicio
    t_hash_inicio = time.perf_counter()
    tabela = construir_hash(locais)
    t_hash = time.perf_counter() - t_hash_inicio

    def consultas_sequencial():
        for alvo in alvos:
            assert busca_sequencial(locais, alvo, NOME) != -1

    def consultas_binaria():
        for alvo in alvos:
            assert busca_binaria(ordenado, alvo, NOME) != -1

    def consultas_bst():
        for alvo in alvos:
            assert arvore.buscar(alvo) is not None

    def consultas_hash():
        for alvo in alvos:
            assert tabela.contem(alvo)

    medicoes = (("sequencial", consultas_sequencial, 0.0, 0.0),
                ("binaria", consultas_binaria, t_ord, memoria_kb(construir_ordenado, locais)),
                ("bst", consultas_bst, t_bst, memoria_kb(construir_bst, locais)),
                ("hash", consultas_hash, t_hash, memoria_kb(construir_hash, locais)))
    for nome, consultas, preparo, memoria in medicoes:
        t = cronometrar(consultas)
        linhas.append((nome, n, "us_por_busca", f"{t / CONSULTAS * 1e6:.3f}"))
        linhas.append((nome, n, "preparo_s", f"{preparo:.6f}"))
        linhas.append((nome, n, "memoria_kb", f"{memoria:.1f}"))
    linhas.append(("bst", n, "altura", str(arvore.altura())))
    linhas.append(("hash", n, "colisoes", str(tabela.colisoes())))
    linhas.append(("hash", n, "maior_cadeia", str(tabela.maior_cadeia())))
    return linhas


def valor(linhas, estrutura, n, metrica):
    for e, nn, m, v in linhas:
        if e == estrutura and nn == n and m == metrica:
            return float(v)
    return None


def tabela_markdown(linhas, tamanhos) -> str:
    saida = []
    for metrica, titulo in (("us_por_busca", "Tempo médio por busca (µs)"),
                            ("preparo_s", "Preparo da estrutura (s)"),
                            ("memoria_kb", "Memória extra aproximada (KB)")):
        saida.append(f"**{titulo}**\n")
        saida.append("| Estrutura | " + " | ".join(str(n) for n in tamanhos) + " |")
        saida.append("|---|" + "---:|" * len(tamanhos))
        for estrutura in ESTRUTURAS:
            celulas = []
            for n in tamanhos:
                v = valor(linhas, estrutura, n, metrica)
                celulas.append("—" if v is None else f"{v:,.2f}")
            saida.append(f"| {estrutura} | " + " | ".join(celulas) + " |")
        saida.append("")
    extras = "| n | altura da BST | colisões (hash) | maior cadeia (hash) |\n|---:|---:|---:|---:|\n"
    for n in tamanhos:
        extras += (f"| {n} | {valor(linhas, 'bst', n, 'altura'):.0f} | "
                   f"{valor(linhas, 'hash', n, 'colisoes'):.0f} | "
                   f"{valor(linhas, 'hash', n, 'maior_cadeia'):.0f} |\n")
    return "\n".join(saida) + "\n" + extras


def gerar_grafico(linhas, tamanhos, caminho_png: str) -> bool:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib não instalado: gráfico não gerado.")
        return False
    fig, eixo = plt.subplots(figsize=(7, 4.5))
    for estrutura in ESTRUTURAS:
        ys = [valor(linhas, estrutura, n, "us_por_busca") for n in tamanhos]
        eixo.plot(tamanhos, ys, marker="o", label=estrutura)
    eixo.set_xscale("log")
    eixo.set_yscale("log")
    eixo.set_xlabel("n (registros)")
    eixo.set_ylabel("tempo médio por busca (µs)")
    eixo.set_title("Busca por nome: sequencial × binária × BST × hash")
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
        print(f"medindo n={n} ...", flush=True)
        linhas.extend(medir_tamanho(n))
    with open(os.path.join(PASTA, "busca.csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["estrutura", "n", "metrica", "valor"])
        escritor.writerows(linhas)
    tabela = tabela_markdown(linhas, TAMANHOS)
    with open(os.path.join(PASTA, "busca.md"), "w", encoding="utf-8") as f:
        f.write(tabela)
    print("\n" + tabela)
    if gerar_grafico(linhas, TAMANHOS, os.path.join(PASTA, "busca.png")):
        print("Gráfico salvo em benchmark/resultados/busca.png")


if __name__ == "__main__":
    main()
