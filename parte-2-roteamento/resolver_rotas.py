"""Resolve por enumeração a instância de roteamento do artigo."""

import argparse
from collections import Counter
from itertools import permutations, product
import json
from math import prod
from pathlib import Path

INSTANCIA = Path(__file__).with_name("instancia.json")


def candidatas(clientes, demandas, capacidade, deposito, custos):
    rotas = [{"clientes": (), "percurso": (), "carga": 0, "km": 0}]
    for tamanho in range(1, len(clientes) + 1):
        for visita in permutations(clientes, tamanho):
            carga = sum(demandas[cliente] for cliente in visita)
            if carga <= capacidade:
                percurso = (deposito, *visita, deposito)
                km = sum(custos[a][b] for a, b in zip(percurso, percurso[1:]))
                rotas.append({"clientes": visita, "percurso": percurso, "carga": carga, "km": km})
    return rotas


def resolver(dados):
    clientes = dados["clientes"]
    veiculos = dados["veiculos"]
    opcoes = [
        candidatas(
            clientes, dados["demandas"], veiculo["capacidade"],
            dados["deposito"], dados["distancias_km"],
        )
        for veiculo in veiculos
    ]
    cobertura = Counter(clientes)
    viaveis = []
    for rotas in product(*opcoes):
        visitas = Counter(cliente for rota in rotas for cliente in rota["clientes"])
        if visitas == cobertura:
            viaveis.append((sum(rota["km"] for rota in rotas), rotas))
    melhor = min((km for km, _ in viaveis), default=None)
    otimos = [
        dict(zip((v["nome"] for v in veiculos), rotas))
        for km, rotas in viaveis if km == melhor
    ]
    return {
        "pares_examinados": prod(map(len, opcoes)),
        "pares_viaveis": len(viaveis),
        "melhor_distancia_km": melhor,
        "solucoes_otimas": otimos,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Emite o resultado em JSON.")
    args = parser.parse_args()
    dados = json.loads(INSTANCIA.read_text(encoding="utf-8"))
    resultado = resolver(dados)
    if args.json:
        print(json.dumps(resultado, indent=2, ensure_ascii=False))
        return
    print(f"Pares examinados: {resultado['pares_examinados']}")
    print(f"Pares viáveis: {resultado['pares_viaveis']}")
    if not resultado["solucoes_otimas"]:
        print("Sem solução viável.")
        return
    print(f"Distância ótima: {resultado['melhor_distancia_km']} km")
    print(f"Pares ótimos: {len(resultado['solucoes_otimas'])}")
    for veiculo, rota in resultado["solucoes_otimas"][0].items():
        percurso = " → ".join(map(str, rota["percurso"]))
        print(f"{veiculo.capitalize()}: {percurso}, carga {rota['carga']}, {rota['km']} km")


if __name__ == "__main__":
    main()
