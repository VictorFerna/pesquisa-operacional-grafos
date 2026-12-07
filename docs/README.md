# Documentação e fontes

**Autores do projeto:** Victor Alves Ribeiro Fernandes e Pedro Calderón Nunes.

- [Parte 1 — Otimização da seleção de índices em bancos de dados orientados a grafos por programação linear inteira](artigo-parte-1-neo4j.pdf), Pedro Calderón Nunes e Victor Alves Ribeiro Fernandes. As seções 6 e 7 descrevem os modelos e os resultados.
- [Parte 2 — Roteamento de veículos com frota heterogênea em uma instância de quatro clientes](artigo-parte-2-roteamento.pdf), Pedro Calderón Nunes. O exemplo e o código estão nas páginas 2 a 5.
- [Apresentação](apresentacao.pptx), com roteiro nas notas dos slides. Autores: Victor Alves Ribeiro Fernandes e Pedro Calderón Nunes.
- TOTH, Paolo; VIGO, Daniele (org.). *Vehicle Routing: Problems, Methods, and Applications*. 2. ed. SIAM / Mathematical Optimization Society, 2014. Referência para a abordagem de seleção de rotas usada na Parte 2.

Os scripts deste repositório reproduzem os modelos a partir dos artigos. Os dados da Parte 1 contêm os coeficientes publicados para o cenário de decisão. As consultas Cypher ilustram a carga de leitura do estudo. A repetição do benchmark exige a base sintética e o ambiente descritos no artigo, além do controle das condições de execução. A Parte 2 usa a matriz de distâncias e as demandas fictícias publicadas no artigo.
