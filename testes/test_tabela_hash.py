import unittest

from tads.excecoes import ElementoInexistenteError, PreCondicaoError
from tads.tabela_hash import TabelaHash, dispersao


class TestDispersao(unittest.TestCase):
    def test_deterministica_e_32_bits(self):
        for chave in ("praça central", "a", "", 0, 12345, -7):
            self.assertEqual(dispersao(chave), dispersao(chave))
            self.assertTrue(0 <= dispersao(chave) < 2 ** 32)

    def test_tipo_invalido(self):
        with self.assertRaises(PreCondicaoError):
            dispersao(3.5)
        with self.assertRaises(PreCondicaoError):
            TabelaHash().inserir((1, 2), "x")


class TestTabelaHash(unittest.TestCase):
    def test_inserir_obter_substituir(self):
        t = TabelaHash()
        t.inserir("a", 1)
        t.inserir("b", 2)
        t.inserir("a", 10)                       # mesma chave: troca o valor
        self.assertEqual(len(t), 2)
        self.assertEqual(t.obter("a"), 10)
        self.assertEqual(t.buscar("zz", "padrao"), "padrao")
        self.assertTrue(t.contem("b"))

    def test_chave_inexistente(self):
        t = TabelaHash()
        with self.assertRaises(ElementoInexistenteError):
            t.obter("x")
        with self.assertRaises(ElementoInexistenteError):
            t.remover("x")

    def test_remover(self):
        t = TabelaHash()
        for i in range(50):
            t.inserir(i, i * i)
        t.remover(7)
        self.assertFalse(t.contem(7))
        self.assertEqual(len(t), 49)
        self.assertEqual(t.obter(8), 64)

    def test_colisoes_tratadas_com_capacidade_fixa(self):
        t = TabelaHash(capacidade_inicial=3, redimensionavel=False)
        for i in range(30):
            t.inserir(f"k{i}", i)
        self.assertEqual(t.capacidade, 3)
        self.assertGreater(t.colisoes(), 0)
        self.assertGreaterEqual(t.maior_cadeia(), 10)
        for i in range(30):                      # nada se perde nas colisões
            self.assertEqual(t.obter(f"k{i}"), i)

    def test_redimensionamento_mantem_dados(self):
        t = TabelaHash(capacidade_inicial=2)
        for i in range(500):
            t.inserir(f"chave{i}", i)
        self.assertGreater(t.capacidade, 2)
        self.assertLessEqual(t.fator_de_carga(), 0.75)
        self.assertEqual(len(t), 500)
        self.assertTrue(all(t.obter(f"chave{i}") == i for i in range(500)))
        self.assertEqual(len(t.chaves()), 500)

    def test_itens_vazia(self):
        self.assertEqual(list(TabelaHash().itens()), [])

    def test_parametros_invalidos(self):
        with self.assertRaises(PreCondicaoError):
            TabelaHash(0)


if __name__ == "__main__":
    unittest.main()
