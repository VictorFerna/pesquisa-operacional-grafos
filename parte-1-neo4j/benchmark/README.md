# Benchmark de índices no Neo4j com Python

**Autores do projeto:** Victor Alves Ribeiro Fernandes e Pedro Calderón Nunes.

O laboratório da [Parte 1](../README.md) gera uma rede social sintética e executa **as mesmas consultas, com os mesmos parâmetros, em duas condições**. O objetivo é observar o efeito de índices de e-mail, idade e cidade. A base, os tempos obtidos em sua máquina e a configuração deste laboratório são próprios desta reprodução didática. O [estudo acadêmico](../../docs/README.md) documenta o experimento e seus resultados.

## O que tem na pasta

| Arquivo | Função |
| --- | --- |
| [compose.yaml](compose.yaml) | Sobe o Neo4j Community local e guarda o banco em um volume. |
| [requirements.txt](requirements.txt) | Declara o driver oficial do Neo4j para Python. |
| [conexao.py](conexao.py) | Lê a senha do terminal, verifica a conexão e abre uma sessão do banco. |
| [preparar_base.py](preparar_base.py) | Gera usuários e relações sintéticas em lotes. |
| [benchmark_indices.py](benchmark_indices.py) | Alterna as duas condições, mede latência e salva um CSV. |

## 1. Instalar e subir o Neo4j no Windows

Instale [Python 3](https://www.python.org/downloads/windows/) (versão 3.10 ou superior) e [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/) com o backend WSL 2. Abra o Docker Desktop e aguarde o serviço iniciar. Abra um PowerShell na raiz do repositório e execute:

```powershell
cd parte-1-neo4j/benchmark
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

$senhaNeo4j = Read-Host "Escolha a senha local do Neo4j (8 caracteres ou mais)" -AsSecureString
$env:NEO4J_PASSWORD = [System.Net.NetworkCredential]::new('', $senhaNeo4j).Password
docker compose up -d
docker compose logs --tail 30 neo4j
```

Quando o Neo4j terminar de iniciar, abra o [Neo4j Browser local](http://localhost:7474). Entre com o usuário `neo4j` e a senha escolhida. Na primeira conexão, selecione o servidor local e use `bolt://localhost:7687` se o Browser pedir a URI. Para conferir a conexão, execute `RETURN 1 AS ok` no Browser.

O Docker expõe a porta **7474** para o Browser e a **7687** para o driver Python. O volume mantém os dados e a senha entre reinicializações. Se abrir outro PowerShell, defina `NEO4J_PASSWORD` novamente com a mesma senha antes de executar os scripts.

## 2. Gerar os dados e rodar o benchmark

No mesmo terminal:

```powershell
.\.venv\Scripts\python.exe preparar_base.py
.\.venv\Scripts\python.exe benchmark_indices.py --perfil
```

A preparação padrão cria **10.000 usuários** e **100.000 relações**. Rodar a preparação outra vez com os mesmos parâmetros reaproveita a base. Para um primeiro teste rápido em uma instância vazia, escolha `--usuarios 1000 --relacoes-por-usuario 4` na preparação e `--rodadas 5` na medição. Para a escala do artigo, escolha `--usuarios 100000 --relacoes-por-usuario 10` antes de gerar a base.

Se quiser experimentar outra escala depois que já existir uma base, pare a instância atual e suba outro projeto Compose com `docker compose -p po-benchmark-alternativo up -d`. O novo projeto tem volume próprio. Rodar os dois servidores ao mesmo tempo requer portas diferentes.

| Consulta | O que o Cypher faz | Índice candidato |
| --- | --- | --- |
| **Q1** | Encontra um usuário por e-mail. | `po_bench_email` |
| **Q2** | Conta usuários dentro de um intervalo de idades. | `po_bench_idade` |
| **Q3** | Filtra usuários por cidade e conta as relações de saída. | `po_bench_cidade` |

Por padrão, o script faz **5 rodadas de aquecimento e 20 medidas por consulta em cada condição**. Primeiro remove os três índices candidatos para medir a linha de base. Depois cria os três índices do tipo `RANGE`, espera que fiquem ativos e repete as medidas. A chave única em `id` permanece ativa nas duas condições. Execute uma comparação por vez na instância local, já que as fases alteram o mesmo conjunto de índices.

## 3. Ler o resultado e conferir os índices

O terminal mostra a **mediana em milissegundos** para cada consulta. O arquivo `resultados/benchmark.csv` contém uma linha por condição, consulta e rodada. A medição vai do envio da consulta ao consumo dos registros em Python, então inclui o trabalho do driver e da comunicação local.

Com `--perfil`, o terminal também mostra o plano de execução de cada consulta fora das rodadas cronometradas. Procure operadores como `NodeIndexSeek` e `NodeIndexSeekByRange`. O Neo4j escolhe o plano conforme a consulta e a distribuição dos dados. Na Q3, mesmo usando índice, o banco ainda percorre as relações de saída. Com poucos dados ou em execuções curtas, a diferença de tempo pode oscilar. Use os tempos junto com os planos para interpretar o experimento.

Para comparar as condições em momentos diferentes e manter os dois CSVs:

```powershell
.\.venv\Scripts\python.exe benchmark_indices.py --modo sem-indices --perfil --csv resultados/sem.csv
.\.venv\Scripts\python.exe benchmark_indices.py --modo com-indices --perfil --csv resultados/com.csv
```

No Neo4j Browser, confira os índices candidatos ativos depois da condição indexada:

```cypher
SHOW INDEXES YIELD name, type, state, labelsOrTypes, properties
WHERE name IN ['po_bench_email', 'po_bench_idade', 'po_bench_cidade']
RETURN name, type, state, labelsOrTypes, properties
```

## 4. Como o Neo4j e o Python trabalham juntos

O **Neo4j** é o servidor que armazena e consulta o grafo. A **label** `UsuarioBenchmarkPO` identifica nós de usuários, e `SEGUE_BENCHMARK_PO` é o tipo de relação direcionada entre eles. Nome, e-mail, idade e cidade são propriedades dos nós. O **Cypher** é a linguagem enviada ao servidor. O **driver Python** abre uma sessão via Bolt, envia o Cypher com seus parâmetros e devolve os registros ao programa.

```python
from conexao import conectar

consulta = """
MATCH (u:UsuarioBenchmarkPO {email: $email})
RETURN u.nome AS nome, u.cidade AS cidade
"""

with conectar() as sessao:
    registros = sessao.run(consulta, email="usuario10@exemplo.test").data()
    print(registros)
```

No exemplo, `$email` é um **parâmetro Cypher**. O Python envia o valor separadamente. Na preparação da base, `UNWIND` transforma uma lista do Python em linhas para o Neo4j e `MERGE` encontra ou cria os elementos em cada lote.

Para enxergar o grafo no Browser depois da preparação:

```cypher
MATCH (u:UsuarioBenchmarkPO)-[r:SEGUE_BENCHMARK_PO]->(v:UsuarioBenchmarkPO)
RETURN u, r, v
LIMIT 25
```

Para parar o Neo4j mantendo os dados no volume, execute `docker compose down` na pasta do benchmark.

## Referências oficiais

- [Instalação do Neo4j em Docker](https://neo4j.com/docs/operations-manual/current/docker/introduction/)
- [Conexão com o driver Python](https://neo4j.com/docs/python-manual/current/connect/)
- [Índices de busca no Cypher](https://neo4j.com/docs/cypher-manual/current/indexes/search-performance-indexes/create-indexes/)
- [Procedimentos `db.awaitIndex` e `db.awaitIndexes`](https://neo4j.com/docs/operations-manual/current/procedures/built-in-procedures/)
