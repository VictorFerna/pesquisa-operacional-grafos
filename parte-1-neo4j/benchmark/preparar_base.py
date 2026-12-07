"""Gera uma rede social sintética para comparar as consultas no Neo4j."""

import argparse

from neo4j.exceptions import DriverError, Neo4jError

from conexao import conectar


PREPARAR_CONTROLE = """
MERGE (c:ControleBenchmarkPO {nome: 'indices'})
ON CREATE SET c.usuarios = $usuarios,
              c.relacoes_por_usuario = $relacoes,
              c.pronta = false
RETURN c.usuarios AS usuarios, c.relacoes_por_usuario AS relacoes,
       c.pronta AS pronta
"""

CRIAR_USUARIOS = """
UNWIND $lote AS item
MERGE (u:UsuarioBenchmarkPO {id: item.id})
SET u.nome = item.nome, u.email = item.email, u.idade = item.idade,
    u.cidade = item.cidade
"""

CRIAR_RELACOES = """
UNWIND $lote AS id
MATCH (origem:UsuarioBenchmarkPO {id: id})
UNWIND $deslocamentos AS salto
WITH origem, (id + salto) % $usuarios AS id_destino
MATCH (destino:UsuarioBenchmarkPO {id: id_destino})
MERGE (origem)-[:SEGUE_BENCHMARK_PO]->(destino)
"""


def usuario_sintetico(numero):
    return {
        "id": numero,
        "nome": f"Usuário {numero}",
        "email": f"usuario{numero}@exemplo.test",
        "idade": 18 + numero % 53,
        "cidade": f"Cidade {numero % 50:02d}",
    }


def preparar(sessao, usuarios, relacoes, tamanho_lote):
    sessao.run("""
        CREATE CONSTRAINT po_bench_usuario_id IF NOT EXISTS
        FOR (u:UsuarioBenchmarkPO) REQUIRE u.id IS UNIQUE
    """).consume()
    sessao.run("""
        CREATE CONSTRAINT po_bench_controle_nome IF NOT EXISTS
        FOR (c:ControleBenchmarkPO) REQUIRE c.nome IS UNIQUE
    """).consume()

    controle = sessao.run(
        PREPARAR_CONTROLE, usuarios=usuarios, relacoes=relacoes,
    ).single(strict=True)
    if (controle["usuarios"], controle["relacoes"]) != (usuarios, relacoes):
        raise ValueError(
            "A instância já tem uma base com outro tamanho. "
            "Repita os parâmetros originais ou use uma instância separada."
        )
    if controle["pronta"]:
        print(f"Base já preparada: {usuarios:,} usuários e {usuarios * relacoes:,} relações.")
        return

    def gravar(tx, consulta, **parametros):
        tx.run(consulta, **parametros).consume()

    inicios = range(0, usuarios, tamanho_lote)
    for inicio in inicios:
        lote = [
            usuario_sintetico(numero)
            for numero in range(inicio, min(inicio + tamanho_lote, usuarios))
        ]
        sessao.execute_write(gravar, CRIAR_USUARIOS, lote=lote)

    deslocamentos = [1 + numero * (usuarios - 1) // relacoes for numero in range(relacoes)]
    for inicio in inicios:
        lote = list(range(inicio, min(inicio + tamanho_lote, usuarios)))
        sessao.execute_write(
            gravar, CRIAR_RELACOES, lote=lote, deslocamentos=deslocamentos,
            usuarios=usuarios,
        )

    obtidos = sessao.run("""
        MATCH (:UsuarioBenchmarkPO)-[r:SEGUE_BENCHMARK_PO]->(:UsuarioBenchmarkPO)
        RETURN count(r) AS total
    """).single(strict=True)["total"]
    if obtidos != usuarios * relacoes:
        raise ValueError(f"Esperava {usuarios * relacoes} relações, encontrei {obtidos}.")

    sessao.run("""
        MATCH (c:ControleBenchmarkPO {nome: 'indices'})
        SET c.pronta = true
    """).consume()
    print(f"Base pronta: {usuarios:,} usuários e {obtidos:,} relações.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--usuarios", type=int, default=10000)
    parser.add_argument("--relacoes-por-usuario", type=int, default=10)
    parser.add_argument("--lote", type=int, default=1000)
    args = parser.parse_args()

    if args.usuarios < 100:
        parser.error("--usuarios deve ser pelo menos 100.")
    if not 1 <= args.relacoes_por_usuario < args.usuarios:
        parser.error("--relacoes-por-usuario deve ficar entre 1 e usuários menos 1.")
    if args.lote < 1:
        parser.error("--lote deve ser positivo.")

    try:
        with conectar() as sessao:
            preparar(sessao, args.usuarios, args.relacoes_por_usuario, args.lote)
    except (DriverError, Neo4jError, ValueError) as exc:
        parser.exit(1, f"Erro ao preparar a base: {exc}\n")


if __name__ == "__main__":
    main()
