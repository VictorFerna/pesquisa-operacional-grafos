"""Abre uma sessão do Neo4j a partir das variáveis de ambiente."""

import os
from contextlib import contextmanager

from neo4j import GraphDatabase


@contextmanager
def conectar():
    senha = os.environ.get("NEO4J_PASSWORD")
    if not senha:
        raise ValueError("Defina a variável de ambiente NEO4J_PASSWORD.")

    uri = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
    usuario = os.environ.get("NEO4J_USERNAME", "neo4j")
    database = os.environ.get("NEO4J_DATABASE", "neo4j")

    with GraphDatabase.driver(uri, auth=(usuario, senha)) as driver:
        driver.verify_connectivity()
        with driver.session(database=database) as sessao:
            yield sessao
