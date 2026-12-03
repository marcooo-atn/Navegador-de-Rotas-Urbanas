import unittest

from tads.excecoes import (ElementoInexistenteError, EstruturaCheiaError,
                           PreCondicaoError)
from tads.grafo import Grafo
from tads.grafo_lista import GrafoLista


def montar(classe):
    g = classe(8)
    for _ in range(6):
        g.adicionar_vertice()
    for u, v, p in ((0, 1, 1), (1, 2, 2), (2, 3, 3), (0, 4, 5)):
        g.adicionar_aresta(u, v, p)
    return g


class TestGrafoLista(unittest.TestCase):
    def test_vizinhos_e_arestas(self):
        g = montar(GrafoLista)
        self.assertEqual(sorted(g.vizinhos(0)), [1, 4])
        self.assertTrue(g.existe_aresta(3, 2))
        self.assertEqual(g.total_arestas(), 4)

    def test_atualizar_aresta_nao_duplica(self):
        g = montar(GrafoLista)
        g.adicionar_aresta(0, 1, 9)
        self.assertEqual(g.total_arestas(), 4)
        self.assertEqual(sorted(g.vizinhos(0)), [1, 4])

    def test_pre_condicoes(self):
        g = montar(GrafoLista)
        with self.assertRaises(PreCondicaoError):
            g.adicionar_aresta(0, 0, 1)
        with self.assertRaises(PreCondicaoError):
            g.adicionar_aresta(0, 2, 0)
        with self.assertRaises(ElementoInexistenteError):
            g.adicionar_aresta(0, 7, 1)
        g2 = GrafoLista(1)
        g2.adicionar_vertice()
        with self.assertRaises(EstruturaCheiaError):
            g2.adicionar_vertice()

    def test_dfs_igual_ao_da_matriz(self):
        a, b = montar(Grafo), montar(GrafoLista)
        self.assertEqual(sorted(a.alcancaveis(0)), sorted(b.alcancaveis(0)))
        self.assertEqual(list(b.alcancaveis(5)), [5])


if __name__ == "__main__":
    unittest.main()
