"""Serviço de domínio: integra cadastro, índice, grafo, favoritos e histórico.

Camada de aplicação: contém as regras do tema e usa os TADs; não guarda
estado global (tudo vive na instância).
"""
from dominio.cadastro import Cadastro
from dominio.favoritos import Favoritos
from dominio.historico import Historico
from dominio.local import Local, Rota
from dominio.navegacao import Navegacao
from dominio.visitas import RegistroVisitas
from tads.arvore_bst import ArvoreBST
from algoritmos.ordenacao import obter_algoritmo
from tads.excecoes import (ChaveDuplicadaError, ElementoInexistenteError,
                           PreCondicaoError)
from tads.grafo import Grafo
from tads.lista_encadeada import ListaEncadeada
from tads.lista_estatica import ListaEstatica
from tads.tabela_hash import TabelaHash


def _chave(nome: str) -> str:
    return nome.strip().lower()


class MapaUrbano:
    def __init__(self, capacidade_locais: int = 100):
        self._grafo = Grafo(capacidade_locais)
        self._cadastro = Cadastro(capacidade_locais)
        self._indice = ArvoreBST()        # nome em minúsculas -> id (autocompletar)
        self._por_id = TabelaHash()       # id -> Local (acesso direto)
        self._por_nome = TabelaHash()     # nome em minúsculas -> Local (acesso direto)
        self.favoritos = Favoritos()
        self.historico = Historico()
        self.navegacao = Navegacao()
        self.visitas = RegistroVisitas()

    # --- cadastro ---------------------------------------------------------
    def adicionar_local(self, nome, bairro, categoria, avaliacao) -> Local:
        """Pré: nome não vazio e inédito; 0 <= avaliacao <= 5; há capacidade."""
        self._validar_campos(nome, avaliacao)
        if self._por_nome.contem(_chave(nome)):
            raise ChaveDuplicadaError(f"já existe um local chamado {nome!r}")
        id_local = self._grafo.adicionar_vertice()
        local = Local(id_local, nome.strip(), bairro, categoria, avaliacao)
        self._cadastro.incluir(local)
        self._indice.inserir(_chave(nome), id_local)
        self._por_id.inserir(id_local, local)
        self._por_nome.inserir(_chave(nome), local)
        return local

    def alterar_local(self, id_local, nome=None, bairro=None,
                      categoria=None, avaliacao=None) -> None:
        """Pré: local existe; novo nome (se houver) é inédito e válido."""
        local = self._exigir_local(id_local)
        if avaliacao is not None:
            self._validar_campos(local.nome, avaliacao)
        if nome is not None:
            self._validar_campos(nome, local.avaliacao)
            if _chave(nome) != _chave(local.nome):
                if self._por_nome.contem(_chave(nome)):
                    raise ChaveDuplicadaError(f"já existe um local chamado {nome!r}")
                self._indice.remover(_chave(local.nome))
                self._indice.inserir(_chave(nome), id_local)
                self._por_nome.remover(_chave(local.nome))
                self._por_nome.inserir(_chave(nome), local)
            nome = nome.strip()
        self._cadastro.alterar(id_local, nome, bairro, categoria, avaliacao)

    def remover_local(self, id_local: int) -> None:
        """Pré: local existe. Mantém cadastro, índice, grafo e favoritos coerentes."""
        local = self._exigir_local(id_local)
        self._cadastro.excluir(id_local)
        self._indice.remover(_chave(local.nome))
        self._por_id.remover(id_local)
        self._por_nome.remover(_chave(local.nome))
        self._grafo.remover_vertice(id_local)
        self.favoritos.remover_se_existir(id_local)
        self.visitas.remover_local(id_local)

    def locais(self):
        return self._cadastro.listar()

    def buscar_por_nome(self, nome: str):
        """Acesso direto pela tabela hash, O(1) em média. Local ou None."""
        return self._por_nome.buscar(_chave(nome))

    def buscar_por_id(self, id_local: int):
        """Acesso direto pela tabela hash, O(1) em média. Local ou None."""
        return self._por_id.buscar(id_local)

    def autocompletar(self, prefixo: str) -> ListaEncadeada:
        """Locais cujo nome começa com `prefixo`, em ordem alfabética."""
        res = ListaEncadeada()
        for chave in self._indice.autocompletar(_chave(prefixo)):
            res.inserir_fim(self._por_nome.buscar(chave))
        return res

    # --- conexões ---------------------------------------------------------
    def conectar(self, id_a: int, id_b: int, distancia: float) -> None:
        """Pré: locais existem, distância > 0, ids diferentes."""
        self._exigir_local(id_a)
        self._exigir_local(id_b)
        self._grafo.adicionar_aresta(id_a, id_b, distancia)

    def desconectar(self, id_a: int, id_b: int) -> None:
        self._grafo.remover_aresta(id_a, id_b)

    def favoritar(self, id_local: int) -> None:
        self._exigir_local(id_local)
        self.favoritos.adicionar(id_local)

    # --- rotas e análises -------------------------------------------------
    def calcular_rota(self, id_origem: int, id_destino: int, evitar_bairro=None):
        """Rota com menos paradas (BFS). Devolve `Rota` ou None se não existe.

        Complementar: `evitar_bairro` impede passar por locais daquele bairro.
        Registra a rota no histórico quando encontrada.
        """
        self._exigir_local(id_origem)
        self._exigir_local(id_destino)
        bloqueado = None
        if evitar_bairro is not None:
            alvo = evitar_bairro.strip().lower()

            def bloqueado(v):
                return self._por_id.buscar(v).bairro.strip().lower() == alvo

        ids = self._grafo.menor_caminho_paradas(id_origem, id_destino, bloqueado)
        if ids is None:
            return None
        nomes = ListaEncadeada()
        for v in ids:
            nomes.inserir_fim(self._por_id.buscar(v).nome)
        rota = Rota(self._por_id.buscar(id_origem).nome,
                    self._por_id.buscar(id_destino).nome,
                    nomes, self._grafo.custo_caminho(ids), ids)
        self.historico.registrar(rota)
        return rota

    def solicitar_rota(self, id_origem: int, id_destino: int) -> None:
        """Enfileira uma solicitação. Pré: ambos os locais existem."""
        self._exigir_local(id_origem)
        self._exigir_local(id_destino)
        self.navegacao.solicitar_rota(id_origem, id_destino)

    def atender_proxima_solicitacao(self):
        """Atende a solicitação mais antiga. Pré: fila não vazia."""
        id_origem, id_destino = self.navegacao.proxima_solicitacao()
        return self.calcular_rota(id_origem, id_destino)

    def percorrer_rota(self, usuario: str, id_origem: int, id_destino: int,
                       evitar_bairro=None):
        """Calcula a rota e registra cada parada como visitada pelo usuário.

        Devolve a `Rota` ou None se não há rota (nada é registrado).
        """
        rota = self.calcular_rota(id_origem, id_destino, evitar_bairro)
        if rota is not None:
            for id_local in rota.ids:
                self.visitas.registrar(usuario, id_local)
        return rota

    def ranking_visitados(self, k: int = 5) -> ListaEncadeada:
        """Os `k` locais mais visitados, como pares (Local, contagem)."""
        res = ListaEncadeada()
        for id_local, contagem in self.visitas.ranking(k):
            res.inserir_fim((self._por_id.buscar(id_local), contagem))
        return res

    def roteiro_em_comum(self, usuario_a: str, usuario_b: str) -> ListaEncadeada:
        """Locais visitados pelos dois usuários (interseção), em ordem de nome."""
        comuns = self.visitas.em_comum(usuario_a, usuario_b)
        locais = ListaEstatica(max(len(comuns), 1))
        for id_local in comuns:
            locais.inserir_fim(self._por_id.buscar(id_local))
        obter_algoritmo("merge")(locais, lambda l: l.nome.lower())
        res = ListaEncadeada()
        for local in locais:
            res.inserir_fim(local)
        return res

    def alcancaveis(self, id_origem: int) -> ListaEncadeada:
        """Locais alcançáveis a partir da origem (DFS), como lista de Local."""
        self._exigir_local(id_origem)
        return self._para_locais(self._grafo.alcancaveis(id_origem))

    def isolados(self) -> ListaEncadeada:
        """Locais sem nenhuma conexão."""
        return self._para_locais(self._grafo.isolados())

    def locais_ordenados(self, criterio: str = "nome", algoritmo: str = "merge",
                         id_referencia=None) -> ListaEstatica:
        """Cópia do cadastro ordenada, sem alterar a ordem original.

        criterio: "nome" (alfabético), "avaliacao" (maior primeiro, desempate
        por nome) ou "distancia" (menor primeiro, desempate por nome).
        A distância é a da rota com menos paradas (BFS) a partir de
        `id_referencia`; locais inalcançáveis ficam por último.
        algoritmo: "bubble", "selection", "insertion", "quick" ou "merge".
        Pré: criterio e algoritmo válidos; local de referência existe
        (obrigatório para "distancia").
        """
        ordenar = obter_algoritmo(algoritmo)
        copia = ListaEstatica(self._grafo.capacidade)
        for local in self._cadastro.listar():
            copia.inserir_fim(local)
        if criterio == "nome":
            def chave(l):
                return l.nome.lower()
        elif criterio == "avaliacao":
            def chave(l):
                return (-l.avaliacao, l.nome.lower())
        elif criterio == "distancia":
            if id_referencia is None:
                raise PreCondicaoError("distância exige um local de referência")
            self._exigir_local(id_referencia)
            distancias = ListaEstatica.preenchida(self._grafo.capacidade, float("inf"))
            for local in copia:
                caminho = self._grafo.menor_caminho_paradas(id_referencia, local.id)
                if caminho is not None:
                    distancias[local.id] = self._grafo.custo_caminho(caminho)

            def chave(l):
                return (distancias[l.id], l.nome.lower())
        else:
            raise PreCondicaoError(f"critério desconhecido: {criterio!r}")
        ordenar(copia, chave)
        return copia

    # --- internos ---------------------------------------------------------
    def _para_locais(self, ids) -> ListaEncadeada:
        res = ListaEncadeada()
        for v in ids:
            res.inserir_fim(self._por_id.buscar(v))
        return res

    def _exigir_local(self, id_local: int) -> Local:
        local = self._por_id.buscar(id_local)
        if local is None:
            raise ElementoInexistenteError(f"local {id_local} não existe")
        return local

    @staticmethod
    def _validar_campos(nome, avaliacao) -> None:
        if not isinstance(nome, str) or nome.strip() == "":
            raise PreCondicaoError("nome não pode ser vazio")
        if not 0 <= avaliacao <= 5:
            raise PreCondicaoError("avaliação deve estar entre 0 e 5")
