# Pesquisa Operacional aplicada a grafos

Trabalho acadêmico de Pesquisa Operacional do Centro Universitário de Brasília (CEUB). O projeto apresenta duas aplicações de **Programação Linear Inteira Binária (PLIB)** e verifica soluções pequenas por enumeração completa.

| Etapa | Decisão | Resultado |
| --- | --- | --- |
| [Parte 1 — Índices no Neo4j](parte-1-neo4j/README.md) | Escolher índices de e-mail, idade e cidade, considerando desempenho, espaço e custo de manutenção | **E-mail + idade** quando a prioridade é maximizar o benefício de leitura. **Idade + cidade** quando a prioridade é minimizar manutenção com ganho mínimo de leitura. |
| [Parte 2 — Roteamento com frota heterogênea](parte-2-roteamento/README.md) | Atribuir rotas a uma van e a um caminhão, atendendo quatro clientes | **16 km** de distância mínima. A van atende 1 e 2, e o caminhão atende 3 e 4. |

## Reproduzir os modelos

Com Python 3.10 ou superior, na raiz do projeto:

```sh
python parte-1-neo4j/selecionar_indices.py
python parte-2-roteamento/resolver_rotas.py
python -m unittest discover -s tests -v
```

Os scripts usam a biblioteca padrão. O primeiro reproduz a seleção de índices com os coeficientes publicados no artigo. O segundo resolve a instância de roteamento com a matriz de distâncias do artigo. Ambos aceitam `--json` para exportar resultados na saída padrão.

## Materiais

- [Artigo da Parte 1](docs/artigo-parte-1-neo4j.pdf) e [artigo da Parte 2](docs/artigo-parte-2-roteamento.pdf).
- [Apresentação editável](docs/apresentacao.pptx) com resumo do experimento em Neo4j, formulação do roteamento e demonstração dos resultados.
- [Autoria, fontes e escopo de reprodução](docs/README.md).

## Autoria

**Manutenção deste repositório e apresentação:** [Victor Alves Ribeiro Fernandes](https://github.com/VictorFerna).

**Artigo da Parte 1:** Pedro Calderón Nunes e Victor Alves Ribeiro Fernandes. **Artigo e desenvolvimento da Parte 2:** Pedro Calderón Nunes.
