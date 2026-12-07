# Parte 2 — Roteamento com frota heterogênea

**Autores do projeto:** Victor Alves Ribeiro Fernandes e Pedro Calderón Nunes.

O depósito é o vértice `0`. Os clientes `1`, `2`, `3` e `4` pedem, respectivamente, 2, 4, 4 e 5 unidades. A van transporta até 6 unidades e o caminhão até 10. Cada veículo pode fazer até uma viagem, saindo e retornando ao depósito. Cada cliente recebe toda a demanda em uma visita.

## Modelo

Para cada veículo $k$, $R_k$ contém as rotas candidatas dentro de sua capacidade. A variável binária $z_{kr}$ vale 1 quando o veículo $k$ faz a rota $r$. O custo $c_r$ soma os trechos da rota, e o indicador $a_{ir}$ vale 1 se a rota visita o cliente $i$.

| Expressão | Leitura |
| --- | --- |
| $\min \sum_k \sum_{r\in R_k} c_r z_{kr}$ | Minimizar a distância total. |
| $\sum_k \sum_{r\in R_k} a_{ir} z_{kr}=1$ para cada $i$ | Atender cada cliente exatamente uma vez. |
| $\sum_{r\in R_k} z_{kr}\le 1$ para cada $k$ | Permitir até uma viagem por veículo. |

## Solução

```sh
python parte-2-roteamento/resolver_rotas.py
```

O script enumera as rotas e inclui a opção de veículo parado. A instância contém **207 pares**, dos quais **14** atendem a cobertura de clientes. A distância ótima é **16 km**.

| Veículo | Uma rota ótima | Carga | Distância |
| --- | --- | ---: | ---: |
| Van | 0 → 1 → 2 → 0 | 6 / 6 | 6 km |
| Caminhão | 0 → 3 → 4 → 0 | 9 / 10 | 10 km |

A matriz é simétrica. Cada rota ótima pode ser percorrida em dois sentidos, produzindo quatro pares ótimos com a mesma distância. A saída JSON inclui os quatro pares. O método é exato para a instância descrita na [documentação](../docs/README.md), cujos dados estão em [instancia.json](instancia.json).
