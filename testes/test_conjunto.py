import unittest

from tads.conjunto import Conjunto
from tads.excecoes import ElementoInexistenteError


def conjunto(*elementos):
    c = Conjunto()
    for e in elementos:
        c.inserir(e)
    return c


def lista(c):
    return sorted(c)        # só para comparar nos testes


class TestConjunto(unittest.TestCase):
    def test_inserir_sem_repeticao(self):
        c = conjunto(1, 2, 2, 3, 3, 3)
        self.assertEqual(len(c), 3)
        self.assertTrue(c.pertence(2))
        self.assertFalse(c.pertence(9))

    def test_remover(self):
        c = conjunto("a", "b")
        c.remover("a")
        self.assertEqual(lista(c), ["b"])
        with self.assertRaises(ElementoInexistenteError):
            c.remover("a")
        with self.assertRaises(ElementoInexistenteError):
            Conjunto().remover(1)

    def test_operacoes(self):
        a, b = conjunto(1, 2, 3, 4), conjunto(3, 4, 5)
        self.assertEqual(lista(a.uniao(b)), [1, 2, 3, 4, 5])
        self.assertEqual(lista(a.interseccao(b)), [3, 4])
        self.assertEqual(lista(a.diferenca(b)), [1, 2])
        self.assertEqual(lista(b.diferenca(a)), [5])

    def test_operacoes_nao_alteram_operandos(self):
        a, b = conjunto(1, 2), conjunto(2, 3)
        a.uniao(b); a.interseccao(b); a.diferenca(b)
        self.assertEqual(lista(a), [1, 2])
        self.assertEqual(lista(b), [2, 3])

    def test_bordas(self):
        vazio, a = Conjunto(), conjunto(1, 2)
        self.assertTrue(vazio.vazio())
        self.assertEqual(lista(a.uniao(vazio)), [1, 2])
        self.assertTrue(a.interseccao(vazio).vazio())
        self.assertEqual(lista(a.diferenca(vazio)), [1, 2])
        self.assertTrue(a.diferenca(a).vazio())
        self.assertTrue(a.igual(conjunto(2, 1)))
        self.assertFalse(a.igual(conjunto(1)))

    def test_disjuntos(self):
        self.assertTrue(conjunto(1, 2).interseccao(conjunto(3, 4)).vazio())


if __name__ == "__main__":
    unittest.main()
