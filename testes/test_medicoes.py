"""Testes leves dos scripts de medição (tamanhos pequenos, sem gráficos)."""
import unittest

from benchmark import balanceamento, benchmark_busca, estudo_de_caso


class TestMedicoes(unittest.TestCase):
    def test_balanceamento_bst(self):
        altura_ord, _, _ = balanceamento.medir(balanceamento.chaves_ordenadas(300))
        altura_emb, _, _ = balanceamento.medir(balanceamento.chaves_embaralhadas(300))
        self.assertEqual(altura_ord, 300)        # dados ordenados: vira lista
        self.assertLess(altura_emb, 40)          # embaralhados: ~logarítmica

    def test_busca_quatro_estruturas(self):
        locais = benchmark_busca.gerar_locais(200)
        alvos = benchmark_busca.sortear_alvos(locais, 20)
        ordenado = benchmark_busca.construir_ordenado(locais)
        arvore = benchmark_busca.construir_bst(locais)
        tabela = benchmark_busca.construir_hash(locais)
        for alvo in alvos:
            i = benchmark_busca.busca_sequencial(locais, alvo, benchmark_busca.NOME)
            j = benchmark_busca.busca_binaria(ordenado, alvo, benchmark_busca.NOME)
            self.assertNotEqual(i, -1)
            self.assertEqual(locais[i].nome, alvo)
            self.assertEqual(ordenado[j].nome, alvo)
            self.assertIsNotNone(arvore.buscar(alvo))
            self.assertTrue(tabela.contem(alvo))

    def test_estudo_de_caso_mesmo_alcance(self):
        arestas = estudo_de_caso.arestas_aleatorias(200)
        _, _, alcancados_matriz = estudo_de_caso.medir(estudo_de_caso.Grafo, 200, arestas)
        _, _, alcancados_lista = estudo_de_caso.medir(estudo_de_caso.GrafoLista, 200, arestas)
        self.assertEqual(alcancados_matriz, alcancados_lista)


if __name__ == "__main__":
    unittest.main()
