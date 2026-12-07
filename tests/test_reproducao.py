import json
from pathlib import Path
import subprocess
import sys
import unittest

RAIZ = Path(__file__).resolve().parents[1]


def executar(script):
    saida = subprocess.check_output(
        [sys.executable, str(RAIZ / script), "--json"], text=True, encoding="utf-8"
    )
    return json.loads(saida)


class TesteResultadosDosArtigos(unittest.TestCase):
    def test_indices(self):
        resultado = executar("parte-1-neo4j/selecionar_indices.py")
        self.assertEqual(len(resultado["combinacoes"]), 8)
        self.assertEqual(resultado["modelo_1"]["indices"], ["e-mail", "idade"])
        self.assertEqual(resultado["modelo_2"]["indices"], ["idade", "cidade"])

    def test_roteamento(self):
        resultado = executar("parte-2-roteamento/resolver_rotas.py")
        self.assertEqual(resultado["pares_examinados"], 207)
        self.assertEqual(resultado["pares_viaveis"], 14)
        self.assertEqual(resultado["melhor_distancia_km"], 16)
        self.assertEqual(len(resultado["solucoes_otimas"]), 4)
        for solucao in resultado["solucoes_otimas"]:
            van = solucao["van"]
            caminhao = solucao["caminhão"]
            self.assertEqual(sorted(van["clientes"]), [1, 2])
            self.assertEqual(sorted(caminhao["clientes"]), [3, 4])
            self.assertEqual(van["km"] + caminhao["km"], 16)


if __name__ == "__main__":
    unittest.main()
