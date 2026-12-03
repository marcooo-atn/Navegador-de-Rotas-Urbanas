"""TAD Tabela Hash com encadeamento separado (item 3.3).

Vetor de baldes (ListaEstatica); cada balde é uma ListaEncadeada de
`Entrada(chave, valor)`. A função de dispersão é própria (não usa hash()).
"""
from tads.excecoes import ElementoInexistenteError, PreCondicaoError
from tads.lista_encadeada import ListaEncadeada
from tads.lista_estatica import ListaEstatica


class Entrada:
    """Registro guardado no balde: par chave -> valor."""
    __slots__ = ("chave", "valor")

    def __init__(self, chave, valor):
        self.chave = chave
        self.valor = valor


def dispersao(chave) -> int:
    """Função de dispersão própria; devolve um inteiro de 32 bits >= 0.

    str: djb2 (h = h*33 + código do caractere). int: multiplicação pela
    constante de Knuth (2654435761). Pré: chave é str ou int.
    """
    if isinstance(chave, str):
        h = 5381
        for c in chave:
            h = ((h << 5) + h + ord(c)) & 0xFFFFFFFF
        return h
    if isinstance(chave, int):
        return (chave * 2654435761) & 0xFFFFFFFF
    raise PreCondicaoError("a chave deve ser str ou int")


class TabelaHash:
    """Tabela chave -> valor sem chaves repetidas.

    Colisões (chaves diferentes no mesmo balde) ficam na lista encadeada do
    balde. Com `redimensionavel=True`, quando tamanho/capacidade passa de
    `fator_maximo` a capacidade dobra e tudo é redistribuído (rehash).
    Custo médio de inserir/buscar/remover: O(1); pior caso O(n).
    """

    def __init__(self, capacidade_inicial: int = 16, redimensionavel: bool = True,
                 fator_maximo: float = 0.75):
        """Pré: capacidade_inicial > 0 e fator_maximo > 0. Pós: tabela vazia."""
        if capacidade_inicial <= 0 or fator_maximo <= 0:
            raise PreCondicaoError("capacidade e fator máximo devem ser positivos")
        self._baldes = ListaEstatica.preenchida(capacidade_inicial, None)
        self._redimensionavel = redimensionavel
        self._fator_maximo = fator_maximo
        self._tamanho = 0

    def __len__(self) -> int:
        return self._tamanho

    @property
    def capacidade(self) -> int:
        return self._baldes.capacidade

    def inserir(self, chave, valor=True) -> None:
        """Insere o par; se a chave já existe, só troca o valor.

        Pré: chave str ou int. Pós: buscar(chave) == valor.
        """
        entrada = self._achar(chave)
        if entrada is not None:
            entrada.valor = valor
            return
        self._guardar(Entrada(chave, valor))
        self._tamanho += 1
        if self._redimensionavel and self._tamanho > self._fator_maximo * self.capacidade:
            self._redimensionar()

    def obter(self, chave):
        """Valor da chave. Pré: a chave existe."""
        entrada = self._achar(chave)
        if entrada is None:
            raise ElementoInexistenteError(f"chave {chave!r} não existe")
        return entrada.valor

    def buscar(self, chave, padrao=None):
        """Valor da chave, ou `padrao` se ela não existe (nunca falha)."""
        entrada = self._achar(chave)
        return padrao if entrada is None else entrada.valor

    def contem(self, chave) -> bool:
        return self._achar(chave) is not None

    def remover(self, chave) -> None:
        """Remove a chave. Pré: a chave existe. Pós: tamanho - 1."""
        entrada = self._achar(chave)
        if entrada is None:
            raise ElementoInexistenteError(f"chave {chave!r} não existe")
        self._baldes[self._indice(chave)].remover(entrada)
        self._tamanho -= 1

    def itens(self):
        """Gera as entradas (chave, valor), em ordem arbitrária."""
        for balde in self._baldes:
            if balde is not None:
                for entrada in balde:
                    yield entrada.chave, entrada.valor

    def chaves(self) -> ListaEncadeada:
        res = ListaEncadeada()
        for chave, _ in self.itens():
            res.inserir_fim(chave)
        return res

    # --- estatísticas para o estudo de colisões ---------------------------
    def fator_de_carga(self) -> float:
        return self._tamanho / self.capacidade

    def colisoes(self) -> int:
        """Entradas que dividem balde com outra (soma de len(balde) - 1)."""
        total = 0
        for balde in self._baldes:
            if balde is not None and len(balde) > 1:
                total += len(balde) - 1
        return total

    def maior_cadeia(self) -> int:
        maior = 0
        for balde in self._baldes:
            if balde is not None and len(balde) > maior:
                maior = len(balde)
        return maior

    # --- internos ---------------------------------------------------------
    def _indice(self, chave) -> int:
        return dispersao(chave) % self.capacidade

    def _achar(self, chave):
        balde = self._baldes[self._indice(chave)]
        if balde is not None:
            for entrada in balde:
                if entrada.chave == chave:
                    return entrada
        return None

    def _guardar(self, entrada: Entrada) -> None:
        i = self._indice(entrada.chave)
        if self._baldes[i] is None:
            self._baldes[i] = ListaEncadeada()
        self._baldes[i].inserir_inicio(entrada)

    def _redimensionar(self) -> None:
        antigos = self._baldes
        self._baldes = ListaEstatica.preenchida(2 * antigos.capacidade + 1, None)
        for balde in antigos:
            if balde is not None:
                for entrada in balde:
                    self._guardar(entrada)
