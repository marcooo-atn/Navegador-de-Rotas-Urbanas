"""Visitas dos usuários: Conjunto de locais visitados e ranking (itens 3.4 e 3.5)."""
from algoritmos.ordenacao import mergesort
from tads.conjunto import Conjunto
from tads.lista_encadeada import ListaEncadeada
from tads.lista_estatica import ListaEstatica
from tads.tabela_hash import TabelaHash


def _chave_usuario(usuario: str) -> str:
    return usuario.strip().lower()


class RegistroVisitas:
    """Guarda quem visitou o quê.

    - por usuário: Conjunto de ids de locais (sem repetição);
    - global: contador de visitas por local (tabela hash id -> contagem).
    """

    def __init__(self):
        self._por_usuario = TabelaHash()
        self._contagem = TabelaHash()

    def registrar(self, usuario: str, id_local: int) -> None:
        """Pós: id_local está nos visitados do usuário e a contagem sobe 1."""
        chave = _chave_usuario(usuario)
        conjunto = self._por_usuario.buscar(chave)
        if conjunto is None:
            conjunto = Conjunto()
            self._por_usuario.inserir(chave, conjunto)
        conjunto.inserir(id_local)
        self._contagem.inserir(id_local, self._contagem.buscar(id_local, 0) + 1)

    def visitados(self, usuario: str) -> Conjunto:
        """Conjunto de ids visitados (vazio se o usuário é desconhecido)."""
        conjunto = self._por_usuario.buscar(_chave_usuario(usuario))
        return conjunto if conjunto is not None else Conjunto()

    def em_comum(self, usuario_a: str, usuario_b: str) -> Conjunto:
        """Interseção dos locais visitados pelos dois usuários."""
        return self.visitados(usuario_a).interseccao(self.visitados(usuario_b))

    def ranking(self, k: int) -> ListaEncadeada:
        """Os `k` locais mais visitados como pares (id, contagem).

        Ordem: mais visitas primeiro; empate pelo menor id. Usa o Mergesort
        do grupo. Pré: k >= 0.
        """
        pares = ListaEstatica(max(len(self._contagem), 1))
        for id_local, contagem in self._contagem.itens():
            pares.inserir_fim((id_local, contagem))
        mergesort(pares, lambda par: (-par[1], par[0]))
        res = ListaEncadeada()
        for par in pares:
            if len(res) >= k:
                break
            res.inserir_fim(par)
        return res

    def remover_local(self, id_local: int) -> None:
        """Apaga o local do ranking e dos visitados de todos os usuários."""
        if self._contagem.contem(id_local):
            self._contagem.remover(id_local)
        for _, conjunto in self._por_usuario.itens():
            if conjunto.pertence(id_local):
                conjunto.remover(id_local)
