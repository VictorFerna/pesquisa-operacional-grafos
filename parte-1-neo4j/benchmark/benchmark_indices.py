"""Compara três consultas Neo4j na mesma base, com e sem índices de propriedades."""

import argparse
import csv
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from neo4j.exceptions import DriverError, Neo4jError

from conexao import conectar
from preparar_base import usuario_sintetico


INDICES = {
    "po_bench_email": "email",
    "po_bench_idade": "idade",
    "po_bench_cidade": "cidade",
}

CONSULTAS = {
    "Q1_email": """
        MATCH (u:UsuarioBenchmarkPO {email: $email})
        RETURN u.nome AS nome, u.email AS email
    """,
    "Q2_idade": """
        MATCH (u:UsuarioBenchmarkPO)
        WHERE u.idade >= $minimo AND u.idade <= $maximo
        RETURN count(u) AS total
    """,
    "Q3_cidade_segue": """
        MATCH (u:UsuarioBenchmarkPO {cidade: $cidade})
              -[:SEGUE_BENCHMARK_PO]->(:UsuarioBenchmarkPO)
        RETURN count(*) AS total
    """,
}


def configurar_indices(sessao, ativar):
    existentes = set()
    for indice in sessao.run("""
        SHOW INDEXES YIELD name, type, labelsOrTypes, properties
        WHERE name IN $nomes OR 'UsuarioBenchmarkPO' IN labelsOrTypes
        RETURN name, type, labelsOrTypes, properties
    """, nomes=list(INDICES)):
        nome = indice["name"]
        if nome in INDICES:
            if (indice["type"] != "RANGE"
                    or indice["labelsOrTypes"] != ["UsuarioBenchmarkPO"]
                    or indice["properties"] != [INDICES[nome]]):
                raise ValueError(f"O índice {nome} tem uma definição diferente da esperada.")
            existentes.add(nome)
        elif not set(indice["properties"] or []).isdisjoint(INDICES.values()):
            raise ValueError(f"O índice adicional {nome} interfere no benchmark.")

    if ativar:
        for nome, propriedade in INDICES.items():
            sessao.run(f"""
                CREATE RANGE INDEX {nome} IF NOT EXISTS
                FOR (u:UsuarioBenchmarkPO) ON (u.{propriedade})
            """).consume()
            sessao.run("CALL db.awaitIndex($nome, 120)", nome=nome).consume()
        return

    for nome in sorted(existentes):
        sessao.run(f"DROP INDEX {nome} IF EXISTS").consume()


def nomes_operadores(plano):
    if not plano:
        return []
    nomes = [plano.get("operatorType", "?")]
    for filho in plano.get("children", []):
        nomes.extend(nomes_operadores(filho))
    return nomes


def medir(sessao, fase, parametros, rodadas, aquecimento, perfil):
    for _ in range(aquecimento):
        for nome, consulta in CONSULTAS.items():
            sessao.run(consulta, **parametros[nome]).consume()

    amostras = []
    respostas = {}
    for rodada in range(1, rodadas + 1):
        for nome, consulta in CONSULTAS.items():
            inicio = perf_counter_ns()
            registros = sessao.run(consulta, **parametros[nome]).data()
            tempo_ms = (perf_counter_ns() - inicio) / 1_000_000

            anterior = respostas.setdefault(nome, registros)
            if registros != anterior:
                raise ValueError(f"O resultado de {nome} mudou durante {fase}.")
            amostras.append((fase, nome, rodada, tempo_ms))

    print(f"\n{fase}")
    if perfil:
        for nome, consulta in CONSULTAS.items():
            resumo = sessao.run("PROFILE " + consulta, **parametros[nome]).consume()
            operadores = nomes_operadores(resumo.profile)
            print(f"  {nome}: {' > '.join(operadores)}")
    return amostras, respostas


def comparar(sessao, args):
    controle = sessao.run("""
        MATCH (c:ControleBenchmarkPO {nome: 'indices', pronta: true})
        RETURN c.usuarios AS usuarios
    """).single()
    if controle is None:
        raise ValueError("Execute preparar_base.py antes de medir as consultas.")

    exemplo = usuario_sintetico(controle["usuarios"] // 2)
    parametros = {
        "Q1_email": {"email": exemplo["email"]},
        "Q2_idade": {"minimo": 30, "maximo": 34},
        "Q3_cidade_segue": {"cidade": exemplo["cidade"]},
    }
    fases = ("sem-indices", "com-indices") if args.modo == "ambos" else (args.modo,)
    amostras = []
    referencia = None
    for fase in fases:
        configurar_indices(sessao, ativar=fase == "com-indices")
        medidas, respostas = medir(
            sessao, fase, parametros, args.rodadas, args.aquecimento, args.perfil,
        )
        if referencia is not None and respostas != referencia:
            raise ValueError("As duas fases retornaram resultados diferentes. Confira a base.")
        referencia = respostas
        amostras.extend(medidas)
    return amostras


def salvar_csv(arquivo, amostras):
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=arquivo.parent) as diretorio:
        caminho = Path(diretorio) / arquivo.name
        with caminho.open(mode="w", encoding="utf-8", newline="") as temporario:
            gravador = csv.writer(temporario)
            gravador.writerow(("condicao", "consulta", "rodada", "latencia_ms"))
            for fase, nome, rodada, tempo_ms in amostras:
                gravador.writerow((fase, nome, rodada, f"{tempo_ms:.6f}"))
        caminho.replace(arquivo)


def mostrar_resumo(amostras):
    grupos = {}
    for fase, nome, _, tempo_ms in amostras:
        grupos.setdefault((fase, nome), []).append(tempo_ms)

    print("\nMedianas de latência (ms)")
    for nome in CONSULTAS:
        valores = {
            fase: median(grupos[(fase, nome)])
            for fase in ("sem-indices", "com-indices") if (fase, nome) in grupos
        }
        resumo = " | ".join(f"{fase}: {tempo:.3f}" for fase, tempo in valores.items())
        print(f"{nome}: {resumo}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rodadas", type=int, default=20)
    parser.add_argument("--aquecimento", type=int, default=5)
    parser.add_argument("--modo", choices=("ambos", "sem-indices", "com-indices"), default="ambos")
    parser.add_argument("--perfil", action="store_true", help="Mostra os operadores do PROFILE.")
    parser.add_argument("--csv", type=Path, default=Path("resultados/benchmark.csv"))
    args = parser.parse_args()
    if args.rodadas < 1 or args.aquecimento < 0:
        parser.error("Use pelo menos uma rodada e um aquecimento maior ou igual a zero.")

    try:
        with conectar() as sessao:
            amostras = comparar(sessao, args)
        salvar_csv(args.csv, amostras)
        mostrar_resumo(amostras)
        print(f"\nCSV salvo em: {args.csv.resolve()}")
    except (DriverError, Neo4jError, OSError, ValueError) as exc:
        parser.exit(1, f"Erro ao executar o benchmark: {exc}\n")


if __name__ == "__main__":
    main()
