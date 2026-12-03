"""Busca sequencial e binária em vetor de registros (item 3.3).

Ambas recebem uma ListaEstatica e uma função `chave` (elemento -> valor
comparável) e devolvem o ÍNDICE do elemento cuja chave é igual a `alvo`,
ou -1 se não existir. Não alteram a lista.
"""
from tads.lista_estatica import ListaEstatica


def busca_sequencial(lista: ListaEstatica, alvo, chave) -> int:
    """Percorre do início ao fim. Tempo O(n); não exige ordenação."""
    v = lista.como_vetor()
    for i in range(len(lista)):
        if chave(v[i]) == alvo:
            return i
    return -1


def busca_binaria(lista: ListaEstatica, alvo, chave) -> int:
    """Divide o intervalo ao meio a cada passo. Tempo O(log n).

    Pré: a lista está em ordem crescente de `chave` (use um dos algoritmos
    de ordenação antes; com a lista desordenada o resultado é incorreto).
    """
    v = lista.como_vetor()
    esq, dir_ = 0, len(lista) - 1
    while esq <= dir_:
        meio = (esq + dir_) // 2
        k = chave(v[meio])
        if k == alvo:
            return meio
        if k < alvo:
            esq = meio + 1
        else:
            dir_ = meio - 1
    return -1
