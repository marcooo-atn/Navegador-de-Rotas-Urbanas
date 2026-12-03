import operator
import unittest

from algoritmos.busca import busca_binaria, busca_sequencial
from dominio.local import Local
from tads.lista_estatica import ListaEstatica


def lista(valores):
    l = ListaEstatica(len(valores) + 2)
    for v in valores:
        l.inserir_fim(v)
    return l


def ident(x):
    return x


class TestBusca(unittest.TestCase):
    def test_encontra_todos(self):
        l = lista([2, 4, 6, 8, 10, 12, 14])
        for i, v in enumerate([2, 4, 6, 8, 10, 12, 14]):
            self.assertEqual(busca_sequencial(l, v, ident), i)
            self.assertEqual(busca_binaria(l, v, ident), i)

    def test_inexistente(self):
        l = lista([2, 4, 6])
        for alvo in (1, 5, 99):
            self.assertEqual(busca_sequencial(l, alvo, ident), -1)
            self.assertEqual(busca_binaria(l, alvo, ident), -1)

    def test_vazia_e_um_elemento(self):
        self.assertEqual(busca_binaria(lista([]), 1, ident), -1)
        self.assertEqual(busca_sequencial(lista([]), 1, ident), -1)
        self.assertEqual(busca_binaria(lista([5]), 5, ident), 0)

    def test_por_campo_de_registro(self):
        locais = lista([Local(0, "alfa", "A", "x", 3), Local(1, "beta", "A", "x", 4),
                        Local(2, "gama", "B", "x", 5)])
        nome = operator.attrgetter("nome")
        self.assertEqual(busca_binaria(locais, "beta", nome), 1)
        self.assertEqual(busca_sequencial(locais, "gama", nome), 2)

    def test_ignora_posicoes_alem_do_tamanho(self):
        l = lista([1, 2, 3])               # capacidade maior que o tamanho
        self.assertEqual(busca_binaria(l, 4, ident), -1)


if __name__ == "__main__":
    unittest.main()
