# Índices e rotas

**Autores:** Victor Alves Ribeiro Fernandes e Pedro Calderón Nunes.  
Pesquisa Operacional · Centro Universitário de Brasília (CEUB).

| Slide | Conteúdo |
| --- | --- |
| 1 | Índices e rotas. Dois problemas de otimização com grafos. |
| 2 | Experimento no Neo4j com 100 mil usuários e 1 milhão de relações `SEGUE`. Com cache aquecido de 512 MiB, e-mail passou de 18,710 para 2,394 ms, idade de 14,511 para 1,899 ms e cidade com travessia de 40,753 para 17,420 ms. |
| 3 | Com orçamento de 6 MiB, maximizar o ganho de leitura sob teto de 500 ms de manutenção escolhe e-mail e idade. Minimizar manutenção com ganho mínimo de 10.000 ms escolhe idade e cidade. |
| 4 | Na frota heterogênea, a van leva até 6 unidades e o caminhão leva até 10. Cada cliente recebe sua demanda em uma visita. |
| 5 | O vértice 0 é o depósito. Os clientes 1 a 4 pedem 2, 4, 4 e 5 unidades. Os arcos têm distâncias simétricas em quilômetros. |
| 6 | A variável binária z(k,r) seleciona uma rota para um veículo. O objetivo minimiza a distância total, com uma visita por cliente e até uma rota por veículo. |
| 7 | O Python enumera 207 pares candidatos. Depois de verificar o atendimento, restam 14 pares viáveis. |
| 8 | A van faz 0 → 1 → 2 → 0 em 6 km. O caminhão faz 0 → 3 → 4 → 0 em 10 km. Total de 16 km. |
| 9 | Como a demanda é 15, a van precisa levar 5 ou 6 unidades. Se ela atende os grupos {1,2}, {1,3} ou {4}, os melhores totais são 16, 28 ou 24 km, respectivamente. |
| 10 | As duas aplicações usam decisões binárias sob restrições. Na Parte 1, a prioridade muda os índices selecionados. Na Parte 2, a capacidade decide quais atribuições são viáveis. |

Consulte a [Parte 1](../parte-1-neo4j/README.md), a [Parte 2](../parte-2-roteamento/README.md) e as [referências](README.md).
