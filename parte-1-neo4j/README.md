# Parte 1 — Seleção de índices no Neo4j

**Autores do projeto:** Victor Alves Ribeiro Fernandes e Pedro Calderón Nunes.

O estudo usa uma rede social sintética com 100.000 nós de usuários e 1.000.000 de relacionamentos `SEGUE`. O experimento avaliou busca por e-mail (Q1), contagem por intervalo de idade (Q2) e filtro por cidade seguido de travessia (Q3). Também analisou armazenamento incremental e latência de inserção e atualização.

Em uma condição com cache aquecido de 512 MiB, Q1 passou de 18,710 para 2,394 ms, Q2 de 14,511 para 1,899 ms e Q3 de 40,753 para 17,420 ms. Os tempos são medianas da comparação entre o cenário sem os índices candidatos e o cenário com os três. Os testes individuais usados para obter os coeficientes tiveram protocolos próprios.

## Laboratório prático

[Benchmark com e sem índices e tutorial de instalação](benchmark/README.md).

## Modelos e reprodução

Cada índice tem uma variável $x_i$ igual a 1 se selecionado. O benefício de leitura é $\sum b_i x_i$, o espaço incremental é $\sum s_i x_i$ e a manutenção estimada é $\sum m_i x_i$.

| Modelo | Objetivo | Restrições | Combinação ótima |
| --- | --- | --- | --- |
| 1 | Maximizar benefício de leitura | Espaço ≤ 6 MiB e manutenção ≤ 500 ms | E-mail + idade |
| 2 | Minimizar sobrecusto de manutenção | Espaço ≤ 6 MiB e benefício ≥ 10.000 ms | Idade + cidade |

As frequências de consulta e os limites são hipóteses de um cenário ilustrativo. A formulação soma as estimativas individuais. Os ganhos das combinações selecionadas ainda dependem de validação direta no banco.

```sh
python parte-1-neo4j/selecionar_indices.py
```

O script lê [coeficientes.json](coeficientes.json), enumera as oito combinações e mostra a viabilidade em cada modelo. Use `--json` para consumir os resultados em outro programa. O arquivo [consultas.cypher](consultas.cypher) registra as consultas ilustrativas da carga de leitura e os índices candidatos para consulta manual no Neo4j. A [página de documentação](../docs/README.md) identifica o artigo original e registra o escopo da reprodução.
