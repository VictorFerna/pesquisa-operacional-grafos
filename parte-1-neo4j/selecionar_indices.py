"""Enumera as combinações de índices para os dois modelos do artigo."""

import argparse
from decimal import Decimal
from itertools import product
import json
from pathlib import Path

DADOS = Path(__file__).with_name("coeficientes.json")


def enumerar(dados):
    indices = dados["indices"]
    combinacoes = []
    for escolhas in product((0, 1), repeat=len(indices)):
        incluidos = [indice for indice, ativo in zip(indices, escolhas) if ativo]
        beneficio = sum((i["beneficio_ms"] for i in incluidos), Decimal(0))
        espaco = sum((i["espaco_mib"] for i in incluidos), Decimal(0))
        manutencao = sum((i["manutencao_ms"] for i in incluidos), Decimal(0))
        cabe_no_espaco = espaco <= dados["orcamento_mib"]
        combinacoes.append({
            "configuracao": "".join(map(str, escolhas)),
            "indices": [i["nome"] for i in incluidos],
            "beneficio_ms": beneficio,
            "espaco_mib": espaco,
            "manutencao_ms": manutencao,
            "viavel_modelo_1": cabe_no_espaco and manutencao <= dados["teto_manutencao_ms"],
            "viavel_modelo_2": cabe_no_espaco and beneficio >= dados["beneficio_minimo_ms"],
        })
    modelo_1 = max(
        (c for c in combinacoes if c["viavel_modelo_1"]),
        key=lambda c: c["beneficio_ms"],
        default=None,
    )
    modelo_2 = min(
        (c for c in combinacoes if c["viavel_modelo_2"]),
        key=lambda c: c["manutencao_ms"],
        default=None,
    )
    return {"modelo_1": modelo_1, "modelo_2": modelo_2, "combinacoes": combinacoes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emite o resultado em JSON.")
    args = parser.parse_args()
    dados = json.loads(DADOS.read_text(encoding="utf-8"), parse_float=Decimal)
    resultado = enumerar(dados)
    if args.json:
        print(json.dumps(resultado, indent=2, ensure_ascii=False, default=str))
        return
    print("Configuração | Índices        | Benefício (ms) | Espaço (MiB) | Manutenção (ms) | M1 | M2")
    for c in resultado["combinacoes"]:
        nomes = ", ".join(c["indices"]) or "nenhum"
        m1 = "sim" if c["viavel_modelo_1"] else "não"
        m2 = "sim" if c["viavel_modelo_2"] else "não"
        print(f"{c['configuracao']:12} | {nomes:14} | {c['beneficio_ms']:14.2f} | "
              f"{c['espaco_mib']:12.4f} | {c['manutencao_ms']:15.3f} | {m1:3} | {m2:3}")
    for numero in (1, 2):
        escolha = resultado[f"modelo_{numero}"]
        if escolha is None:
            print(f"Modelo {numero}: sem combinação viável")
            continue
        nomes = ", ".join(escolha["indices"]) or "nenhum índice"
        print(f"Modelo {numero}: {nomes}")


if __name__ == "__main__":
    main()
