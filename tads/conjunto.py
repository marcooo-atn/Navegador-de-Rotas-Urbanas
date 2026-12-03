"""TAD Conjunto (item 3.4), implementado sobre a TabelaHash do grupo.

Elementos são str ou int, sem repetição e sem ordem.
"""
from tads.excecoes import ElementoInexistenteError
from tads.tabela_hash import TabelaHash


class Conjunto:
    """Conjunto finito. inserir/pertence/remover: O(1) médio.
    união, interseção e diferença: O(n + m)."""

    def __init__(self):
        """Pós: conjunto vazio."""
        self._tabela = TabelaHash()

    def __len__(self) -> int:
        return len(self._tabela)

    def __iter__(self):
        for chave, _ in self._tabela.itens():
            yield chave

    def vazio(self) -> bool:
        return len(self._tabela) == 0

    def inserir(self, elemento) -> None:
        """Pós: pertence(elemento). Inserir um repetido não muda nada."""
        self._tabela.inserir(elemento)

    def remover(self, elemento) -> None:
        """Pré: pertence(elemento). Pós: tamanho - 1."""
        if not self._tabela.contem(elemento):
            raise ElementoInexistenteError(f"{elemento!r} não está no conjunto")
        self._tabela.remover(elemento)

    def pertence(self, elemento) -> bool:
        return self._tabela.contem(elemento)

    def uniao(self, outro: "Conjunto") -> "Conjunto":
        """A ∪ B: elementos de A ou de B. Os operandos não são alterados."""
        res = Conjunto()
        for x in self:
            res.inserir(x)
        for x in outro:
            res.inserir(x)
        return res

    def interseccao(self, outro: "Conjunto") -> "Conjunto":
        """A ∩ B: elementos de A e de B. Os operandos não são alterados."""
        res = Conjunto()
        menor, maior = (self, outro) if len(self) <= len(outro) else (outro, self)
        for x in menor:
            if maior.pertence(x):
                res.inserir(x)
        return res

    def diferenca(self, outro: "Conjunto") -> "Conjunto":
        """A − B: elementos de A que não estão em B."""
        res = Conjunto()
        for x in self:
            if not outro.pertence(x):
                res.inserir(x)
        return res

    def igual(self, outro: "Conjunto") -> bool:
        """True se têm exatamente os mesmos elementos."""
        if len(self) != len(outro):
            return False
        for x in self:
            if not outro.pertence(x):
                return False
        return True
