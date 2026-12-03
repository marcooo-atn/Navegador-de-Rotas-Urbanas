"""Grafo não direcionado e ponderado por LISTA de adjacência.

Existe para o estudo de caso (item 3.5): comparar com `Grafo` (matriz) em
memória e tempo de percurso. Memória O(V + E); percurso O(V + E).
"""
from tads.excecoes import (ElementoInexistenteError, EstruturaCheiaError,
                           PreCondicaoError)
from tads.lista_encadeada import ListaEncadeada
from tads.lista_estatica import ListaEstatica
from tads.pilha import Pilha


class GrafoLista:
    """Cada vértice guarda uma ListaEncadeada de pares (vizinho, peso).

    Invariantes: aresta u-v existe nas listas de u e de v com o mesmo peso;
    sem laços; pesos > 0.
    """

    def __init__(self, capacidade: int):
        """Pré: capacidade > 0. Pós: grafo sem vértices."""
        if capacidade <= 0:
            raise PreCondicaoError("capacidade deve ser positiva")
        self._adj = ListaEstatica.preenchida(capacidade, None)
        for v in range(capacidade):
            self._adj[v] = ListaEncadeada()
        self._n = 0
        self._arestas = 0

    @property
    def capacidade(self) -> int:
        return self._adj.capacidade

    def __len__(self) -> int:
        return self._n

    def total_arestas(self) -> int:
        return self._arestas

    def adicionar_vertice(self) -> int:
        """Pré: há vaga. Devolve o id do novo vértice."""
        if self._n >= self.capacidade:
            raise EstruturaCheiaError("grafo sem capacidade")
        self._n += 1
        return self._n - 1

    def adicionar_aresta(self, u: int, v: int, peso: float) -> None:
        """Cria ou atualiza a aresta u-v. Pré: vértices existem, u != v, peso > 0."""
        self._validar(u)
        self._validar(v)
        if u == v or peso <= 0:
            raise PreCondicaoError("sem laços e com peso positivo")
        existente = self._par(u, v)
        if existente is not None:
            self._adj[u].remover(existente)
            self._adj[v].remover(self._par(v, u))
            self._arestas -= 1
        self._adj[u].inserir_inicio((v, peso))
        self._adj[v].inserir_inicio((u, peso))
        self._arestas += 1

    def existe_aresta(self, u: int, v: int) -> bool:
        return 0 <= u < self._n and 0 <= v < self._n and self._par(u, v) is not None

    def vizinhos(self, v: int) -> ListaEncadeada:
        """Ids dos vizinhos de v. Pré: v existe."""
        self._validar(v)
        res = ListaEncadeada()
        for vizinho, _ in self._adj[v]:
            res.inserir_fim(vizinho)
        return res

    def alcancaveis(self, origem: int) -> ListaEncadeada:
        """DFS com pilha explícita: vértices alcançáveis. Custo O(V + E)."""
        self._validar(origem)
        visitado = ListaEstatica.preenchida(self.capacidade, False)
        res = ListaEncadeada()
        pilha = Pilha()
        pilha.empilhar(origem)
        while not pilha.vazia():
            u = pilha.desempilhar()
            if visitado[u]:
                continue
            visitado[u] = True
            res.inserir_fim(u)
            for vizinho, _ in self._adj[u]:
                if not visitado[vizinho]:
                    pilha.empilhar(vizinho)
        return res

    def _par(self, u: int, v: int):
        for par in self._adj[u]:
            if par[0] == v:
                return par
        return None

    def _validar(self, v: int) -> None:
        if not (isinstance(v, int) and 0 <= v < self._n):
            raise ElementoInexistenteError(f"vértice {v!r} não existe")
