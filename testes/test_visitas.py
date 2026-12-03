import unittest

from dados.exemplo import criar_mapa_exemplo
from dominio.visitas import RegistroVisitas
from tads.excecoes import ChaveDuplicadaError


class TestRegistroVisitas(unittest.TestCase):
    def test_conjunto_e_contagem(self):
        r = RegistroVisitas()
        r.registrar("Ana", 1); r.registrar("ana", 1); r.registrar("ana", 2)
        self.assertEqual(sorted(r.visitados("ANA")), [1, 2])      # sem repetição
        self.assertEqual(list(r.ranking(5))[0], (1, 2))           # mas conta 2 visitas

    def test_usuario_desconhecido_e_ranking_vazio(self):
        r = RegistroVisitas()
        self.assertTrue(r.visitados("ninguem").vazio())
        self.assertEqual(len(r.ranking(5)), 0)
        self.assertTrue(r.em_comum("a", "b").vazio())

    def test_ranking_ordem_e_limite(self):
        r = RegistroVisitas()
        for id_local, vezes in ((5, 1), (3, 3), (9, 3), (1, 2)):
            for _ in range(vezes):
                r.registrar("u", id_local)
        self.assertEqual(list(r.ranking(3)), [(3, 3), (9, 3), (1, 2)])   # empate: menor id
        self.assertEqual(len(r.ranking(0)), 0)
        self.assertEqual(len(r.ranking(99)), 4)

    def test_em_comum(self):
        r = RegistroVisitas()
        for i in (1, 2, 3):
            r.registrar("a", i)
        for i in (3, 4):
            r.registrar("b", i)
        self.assertEqual(sorted(r.em_comum("a", "b")), [3])

    def test_remover_local(self):
        r = RegistroVisitas()
        r.registrar("a", 1); r.registrar("a", 2)
        r.remover_local(1)
        self.assertEqual(sorted(r.visitados("a")), [2])
        self.assertEqual(list(r.ranking(5)), [(2, 1)])
        r.remover_local(77)                       # inexistente: não falha


class TestMapaVisitas(unittest.TestCase):
    def setUp(self):
        self.m = criar_mapa_exemplo()
        self.pc = self.m.buscar_por_nome("Praça Central").id
        self.cafe = self.m.buscar_por_nome("Café do Porto").id
        self.est = self.m.buscar_por_nome("Estádio Municipal").id
        self.farol = self.m.buscar_por_nome("Farol Distante").id

    def test_percorrer_registra_paradas(self):
        self.m.percorrer_rota("ana", self.pc, self.cafe)
        nomes = [l.nome for l in self.m.roteiro_em_comum("ana", "ana")]
        self.assertEqual(nomes, ["Café do Porto", "Estádio Municipal", "Praça Central"])

    def test_rota_inexistente_nao_registra(self):
        self.assertIsNone(self.m.percorrer_rota("ana", self.pc, self.farol))
        self.assertEqual(len(self.m.ranking_visitados(5)), 0)

    def test_roteiro_em_comum_e_ranking(self):
        self.m.percorrer_rota("ana", self.pc, self.cafe)
        self.m.percorrer_rota("bia", self.pc, self.est)
        self.assertEqual([l.nome for l in self.m.roteiro_em_comum("ana", "bia")],
                         ["Estádio Municipal", "Praça Central"])
        topo = [(l.nome, c) for l, c in self.m.ranking_visitados(2)]
        self.assertEqual(topo, [("Praça Central", 2), ("Estádio Municipal", 2)])

    def test_remover_local_limpa_visitas(self):
        self.m.percorrer_rota("ana", self.pc, self.cafe)
        self.m.remover_local(self.est)
        nomes = [l.nome for l, _ in self.m.ranking_visitados(10)]
        self.assertNotIn("Estádio Municipal", nomes)

    def test_acesso_direto_por_hash_acompanha_alteracoes(self):
        self.assertEqual(self.m.buscar_por_id(self.pc).nome, "Praça Central")
        self.m.alterar_local(self.pc, nome="Praça Nova")
        self.assertIsNone(self.m.buscar_por_nome("Praça Central"))
        self.assertEqual(self.m.buscar_por_nome("praça nova").id, self.pc)
        self.m.remover_local(self.pc)
        self.assertIsNone(self.m.buscar_por_id(self.pc))
        self.assertIsNone(self.m.buscar_por_nome("Praça Nova"))
        with self.assertRaises(ChaveDuplicadaError):
            self.m.adicionar_local("mercado municipal", "X", "Y", 3)


if __name__ == "__main__":
    unittest.main()
