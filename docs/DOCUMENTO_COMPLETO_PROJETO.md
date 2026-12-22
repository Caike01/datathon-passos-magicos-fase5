# Datathon Fase 5 — Passos Mágicos: documento completo do projeto

Conceitos, passo a passo, resultados, entregáveis e onde está cada arquivo. Escrito em 21/12/2026 e atualizado em 22/12/2026 (revisão do tratamento com o grupo, versão 2 das camadas e documento de entrega no formato da Fase 3).

> **Como ler:** a seção 1 resume tudo em uma página; a 2 liga cada exigência do enunciado ao que foi entregue; a 3 explica os conceitos; a 4 conta o desenvolvimento em ordem; a 10 lista todos os caminhos. Quem só precisa entregar vai direto à seção 11 (checklist).

## 1. Resumo em uma página

**O desafio.** O Datathon da Fase 5 (PosTech) pede, para a Associação Passos Mágicos, uma análise de ponta a ponta: dados preparados em Databricks, dashboard AI/BI, um agente Genie configurado e validado, apresentação gerencial e vídeo. A base é a PEDE (pesquisa de desenvolvimento educacional) de 2022 a 2025: **4.091 registros aluno-ano de 1.964 alunos** (versão 2 da camada prata).

**O que foi construído.**
- Pipeline Python que transforma a base bruta em uma tabela limpa (camada prata) com relatório de qualidade dos dados.
- Camada ouro em Spark SQL (9 views, em modelo estrela), documentada e com 115 descrições de campos, executada no Databricks Free Edition e testada contra pandas.
- Dashboard AI/BI com 4 páginas e 3 filtros globais, **publicado**.
- Agente Genie sobre 8 views, com instruções, 6 perguntas sugeridas, 7 consultas de exemplo e 16 benchmarks: **13 de 16 (81%) na primeira execução e 16 de 16 (100%) nas três seguintes**, inclusive depois da versão 2 da prata.
- Análise das 11 perguntas do enunciado, com estatística explicada e limites declarados.
- Revisão do tratamento a partir das melhorias propostas pelo grupo (versão 2): vínculo de 2025 com data de nascimento e tolerância, remoção de duplicata e modelo estrela.
- Documento de entrega no formato da Fase 3 do grupo (35 páginas, DOCX e PDF): problema, arquitetura, passo a passo das camadas bronze, prata e ouro, tratamentos, dashboard e Genie, análises, recomendações e conclusão; uma apresentação em slides de apoio; e repositório no GitHub.

**O que os dados mostram (resumo).**
1. O desempenho acadêmico (IDA) caiu de forma consistente em 2024 (−0,45) e 2025 (−0,59) **nos mesmos alunos**; a alta aparente de 2023 foi efeito de quem entrou e saiu da base.
2. O engajamento (IEG) é o indicador mais ligado a bons resultados: no quartil mais engajado, 58% dos alunos estão em Topázio e nenhum em Quartzo.
3. IDA, IEG e IPV explicam cerca de dois terços da diferença de INDE entre Topázio e Quartzo.
4. A autoavaliação (IAA) quase não acompanha o desempenho (correlação de 0,11 a 0,15) e fica mais de 2 pontos acima do IDA em 46% a 61% dos alunos.
5. A defasagem severa salta de 0,3% (2024) para 7,2% (2025), mas **isso não é comparável**: a numeração das fases mudou em 2025. Tratar como alerta, não como piora comprovada.
6. Uma regra simples de prioridade (4 sinais) separa bem quem corre risco de cair para Quartzo: 30,6% dos de prioridade alta contra 4,6% dos de prioridade baixa (teste 2024→2025). Em 2025 há 157 alunos em prioridade alta e 103 em média. Um modelo estatístico não melhorou a regra (AUC 0,843 contra 0,837 só com o INDE).

**Estado.** Tudo o que o enunciado pede está pronto. O vídeo foi gravado pelo grupo; falta colar o link no TXT de entrega. Os nomes do grupo estão na capa do documento de entrega.

## 2. Exigências do enunciado e onde cada uma foi atendida

### 2.1 Entregáveis obrigatórios (arquivo TXT com todos os links)

| # | Entregável | O que foi feito | Onde ver | Estado |
|---|---|---|---|---|
| 1 | Repositório GitHub | Código de ingestão e preparação, SQL, análise, testes e documentação das decisões | https://github.com/Caike01/datathon-passos-magicos-fase5 | Pronto |
| 2 | Camada analítica no Databricks | Esquema `workspace.passos_magicos` com a tabela prata e 9 views ouro, 115 descrições de campo, verificações de qualidade | Seção 10.3; `sql/`; `docs/dq_checks.csv`; `evidencias/databricks_catalogo_tabelas_views.jpg` | Pronto |
| 3 | Dashboard executivo | AI/BI Dashboard de 4 páginas, filtros Gênero, Ano e Tipo de Instituição | Seção 10.3; `docs/dashboard.md`; `evidencias/dashboard_*.jpg` | Pronto (publicado) |
| 4 | Genie configurado | Instruções, descrição, 8 views, 7 exemplos SQL, 6 perguntas sugeridas | Seção 10.3; `genie/`; `evidencias/genie_*.jpg` | Pronto |
| 5 | Validação do Genie | 16 perguntas testadas contra SQL de referência; divergências analisadas e corrigidas | `genie/resultados_validacao.md`; `genie/validacao_genie.md`; `evidencias/genie_benchmark_*.jpg` | Pronto |
| 6 | Apresentação gerencial | Documento de entrega no formato da Fase 3 (35 páginas), com o passo a passo das camadas, resultados, recomendações e conclusão | `relatorio/Datathon_Fase5_Passos_Magicos.pdf` e `.docx` (slides de apoio em `apresentacao/`) | Pronto |
| 7 | Vídeo de até 5 minutos | Gravação com pelo menos uma pessoa do grupo, mostrando o dashboard, uma exploração no Genie e os insights | Roteiro sugerido na seção 12 | Gravado pelo grupo; colar o link no TXT |

### 2.2 Requisitos da Genie

| Requisito | Como foi atendido | Arquivo |
|---|---|---|
| 1. Contexto e semântica de negócio | Dicionário de indicadores, fórmulas, granularidade, relacionamento entre tabelas e limites de leitura; virou instruções e descrições de campo da Genie | `docs/dicionario_metricas.md`; `genie/instrucoes_gerais.md`; `sql/04_comentarios.sql` |
| 2. Perguntas de negócio preparadas | 6 perguntas na página inicial da Genie e um banco de apoio por tipo (comparação entre anos, por fase, entre grupos, indicadores associados, risco) | `genie/perguntas_sugeridas.md` |
| 3. Validação das respostas | 16 benchmarks, 10 com SQL de referência e 6 de limite, executados quatro vezes, com análise de divergências | `genie/resultados_validacao.md` |
| 4. Exploração além do dashboard | Fluxo painel → pergunta na Genie → hipótese, demonstrado na seção 6.4 do documento de entrega | `relatorio/` (seção 6.4) |

### 2.3 Critérios de avaliação (pesos do enunciado)

| Critério | Peso | Onde está a evidência |
|---|---|---|
| Análise e visão de negócio | 25% | `docs/analise_resultados.md`; documento de entrega, seções 7 e 8 |
| Dashboard e storytelling | 20% | Dashboard publicado; `docs/dashboard.md`; documento de entrega, seção 6.1 |
| Databricks e SQL | 20% | `sql/03_gold.sql`, `04_comentarios.sql`, `05_dashboard_datasets_pagina4.sql`; `tests/` |
| Genie e validação | 20% | `genie/`; documento de entrega, seções 6.2 e 6.3 |
| Qualidade e reprodutibilidade | 15% | README, `requirements.txt`, `docs/decisoes_tecnicas.md`, `docs/dq_checks.csv`, testes |

## 3. Conceitos

### 3.1 O negócio e os indicadores

A **Associação Passos Mágicos** atende crianças e jovens em vulnerabilidade social com educação, apoio psicossocial e ampliação de visão de mundo. A **PEDE** (Pesquisa Extensiva do Desenvolvimento Educacional) mede cada aluno por indicadores de 0 a 10:

| Sigla | Nome | O que mede | Como é calculado |
|---|---|---|---|
| INDE | Índice de Desenvolvimento Educacional | Nota global do aluno no ano | Fases 0 a 10: 0,1·IAN + 0,2·IDA + 0,2·IEG + 0,1·IAA + 0,1·IPS + 0,1·IPP + 0,2·IPV. A Fase 11 (Casa Mágica) e a Fase 12 têm fórmulas próprias |
| IAN | Adequação de Nível | Se o aluno está na fase certa para a idade | 10 se a defasagem é 0 ou positiva; 5 se de −1 a −2; 2,5 se menor que −2 |
| IDA | Desempenho Acadêmico | Notas | Média de Matemática, Português e Inglês (as disciplinas disponíveis) |
| IEG | Engajamento | Participação nas atividades | Soma das pontuações das tarefas dividida pelo número de tarefas |
| IAA | Autoavaliação | Como o aluno se vê | Média das respostas do aluno |
| IPS | Psicossocial | Aspectos psicossociais | Média das avaliações dos psicólogos |
| IPP | Psicopedagógico | Avaliação pedagógica | Média das avaliações da equipe pedagógica; não existe em 2022 |
| IPV | Ponto de Virada | Se o aluno deu "a virada" | Avaliação longitudinal da equipe; não há fórmula aritmética |

- **Defasagem** = fase efetiva − fase ideal para a idade. Valores negativos significam atraso. Faixas: **Em fase** (0 ou mais), **Moderada** (−1 e −2) e **Severa** (−3 ou menos).
- **Pedras** (Quartzo, Ágata, Ametista, Topázio) são **faixas do INDE do aluno no ano**, não fases do programa. Nos dados, os cortes são 6, 7 e 8: Quartzo até 6; Ágata acima de 6 até 7; Ametista acima de 7 até 8; Topázio acima de 8. (O enunciado as chama de "fases"; ver decisão D1.)
- **Fases** do programa vão de Alfa a 10 até 2024; em 2025 a estrutura foi reorganizada (Alfa a 13). Em 2024 e 2025 a coluna "Fase" da base, na verdade, traz a **turma** (por exemplo, `4M`); a fase é o número inicial.
- **Grupo regular** é o grupo comparável (fases Alfa a 7). **Casa Mágica**, **Universitário** e **Formado** têm indicadores ou fórmulas diferentes e ficam fora das médias e comparações, mas entram nas contagens.
- **Circularidade:** como o INDE é soma ponderada dos outros indicadores, relacioná-lo a eles é em parte aritmética. Por isso a análise decompõe a diferença do INDE em vez de falar em "efeito".
- **Convenção do texto:** *Fato* vem direto dos dados; *Interpretação* é leitura do fato; *Hipótese* não foi testada; *Recomendação* é ação sugerida. **Associação não é causalidade.**

### 3.2 Dados e arquitetura em camadas

| Conceito | Significado neste projeto |
|---|---|
| Arquitetura em camadas (medalhão) | Bruta (arquivo original) → **prata** (limpa e harmonizada, 1 linha por aluno e ano) → **ouro** (views prontas para análise, dashboard e Genie) |
| Camada prata | Tabela `silver_aluno_ano`: 4.091 linhas, 46 colunas, 1.964 alunos distintos (versão 2); sem nome, e-mail, data de nascimento, escola ou avaliador |
| Camada ouro | 9 views em Spark SQL (fato aluno-ano, KPIs, defasagem, trajetória, variação anual, transição de pedras, dimensão do aluno e de/para do RA de 2025) |
| `aluno_id` | Chave estável do aluno. Em 2022 a 2024 vem do RA; em 2025 o RA foi renumerado, então o vínculo é feito pelo INDE histórico, pelo gênero e pela data de nascimento (ver D2) |
| Sinalizadores (`flag_*`) | Colunas que marcam problemas (placeholder "INCLUIR", valores acima de 10, zeros suspeitos, linhas sem indicadores) sem apagar o dado original |
| `flag_comparavel` | 1 para o grupo regular; é o filtro das médias e comparações |

### 3.3 Databricks, dashboard e Genie

| Conceito | O que é |
|---|---|
| Databricks Free Edition | Plataforma de dados gratuita, com uma conta e um warehouse serverless |
| Unity Catalog | Organiza os dados em catálogo, esquema e tabela. Aqui: catálogo `workspace`, esquema `passos_magicos` |
| View | Consulta salva que se comporta como tabela; a camada ouro é feita de views |
| `COMMENT ON` | Descrição gravada em tabelas e colunas; a Genie lê esses textos para entender os dados |
| AI/BI Dashboard | Painel do Databricks com datasets (consultas), widgets, páginas e filtros globais. Metric view é um dataset com medidas pré-definidas |
| Genie | Agente que responde perguntas em linguagem natural gerando SQL sobre as tabelas escolhidas |
| Instruções gerais | Texto que ensina o agente o contexto, as regras de negócio e o que não responder |
| Consulta de exemplo | Par pergunta e SQL que o agente usa como modelo |
| Benchmark | Pergunta com resposta esperada; um "juiz" (modelo de linguagem do Databricks) classifica cada resposta como Good ou Bad |
| Pergunta sugerida (*Common question*) | Pergunta que aparece para o usuário na página inicial da Genie |

### 3.4 Estatística usada (em linguagem simples)

| Método | Para quê | Onde |
|---|---|---|
| Correlação de Spearman | Força da associação entre dois indicadores sem supor linha reta; vai de −1 a 1 | Q3, Q4, Q5, Q6, Q7 |
| Teste de Wilcoxon pareado | Testar se a variação dos **mesmos alunos** entre dois anos é diferente de zero | Q2, Q10 |
| Bootstrap (intervalo de confiança) | Margem de incerteza de médias e diferenças, por reamostragem | Q2, Q9, Q10 |
| Kruskal-Wallis | Comparar um indicador entre três ou mais grupos (ex.: IPP por nível de defasagem) | Q6 |
| Regressão linear padronizada (erro robusto HC3) | Peso relativo de cada indicador sobre o IPV | Q7 |
| Decomposição do INDE | Quanto de cada indicador (peso × diferença de média) explica a distância entre duas pedras | Q8 |
| Regra por bandeiras (lift) | Regra simples de prioridade: cada sinal de alerta é uma bandeira | Q9 |
| Regressão logística e AUC | Testar se um modelo preditivo supera a regra. AUC 0,5 é acaso; 1 é perfeito | Q9 |
| Treino e teste no tempo | Definir limiares em anos passados e testar no ano seguinte | Q9 |

## 4. Passo a passo do desenvolvimento

As etapas 0 a 8 foram feitas em 21/12/2026 (versão 1); as etapas 9 e 10, em 22/12/2026. A ordem importa: cada etapa só começou depois de a anterior ser conferida.

### Etapa 0 — Entender o enunciado e confirmar padrões
- Li o PDF do Datathon, extraí os 7 entregáveis, os 4 requisitos da Genie, as 11 perguntas e os critérios de avaliação.
- Com a autorização do grupo, baixei os dois arquivos oficiais (base e documento "Pontos importantes") do repositório da FIAP para `data/raw/`.
- Padrões confirmados: entrega da apresentação gerencial (PPTX e PDF na primeira versão; depois substituída por um relatório em formato de documento, ver Etapa 7); vídeo com alguém aparecendo; evidências por prints além de links; texto em português; modelo preditivo decidido só depois de ver se há dados para ele.
- **Resultado:** lista de exigências (seção 2) e perfil inicial dos dados. O diagrama abaixo mostra o fluxo completo da solução e a que etapa pertence cada peça.

![Fluxo da solução, com o número da etapa de cada peça](figuras_documento/fig_00_fluxo_solucao.png)

### Etapa 1 — Preparar os dados (camada prata)
- Script `src/pede_prep.py` lê o Excel, harmoniza as abas de 2022 a 2025 (colunas com nomes diferentes), cria `aluno_id`, vincula os alunos de 2025, calcula `fase`, `fase_equiv`, `grupo_fase` e os sinalizadores, e descarta dados pessoais.
- Cada verificação de qualidade foi registrada em `docs/dq_checks.csv` (por exemplo: o INDE da base bate com a fórmula em 100% das linhas do grupo regular de 2023 a 2025; o IAN bate com a regra de defasagem em 100%).
- **Resultado (versão 1; a versão 2 está na Etapa 9):** `data/derived/silver_aluno_ano.csv` (4.092 linhas, 41 colunas, 1.974 alunos) e `docs/dq_checks.csv`: 57 verificações, 33 passaram, 14 são informativas e 10 são pontos de atenção já tratados (por exemplo, o texto "INCLUIR" de 2024 virou nulo e os valores acima de 10 de 2023 e 2024 foram truncados só na ouro).

![Perfil da camada prata: registros por ano e grupo, vínculo dos alunos de 2025 e resultado das verificações de qualidade](figuras_documento/fig_01_prata_perfil.png)

### Etapa 2 — Construir e testar a camada ouro
- `sql/03_gold.sql` cria 7 views (9 na versão 2, Etapa 9): `gold_aluno_ano`, `gold_kpis_ano_fase`, `gold_defasagem_ano_fase`, `gold_kpis_ano`, `gold_trajetoria`, `gold_variacao_anual` e `gold_transicao_pedra`.
- Como o Databricks não roda no computador, o SQL foi escrito em formato portável e testado com `sqlite3`: `tests/test_gold_sqlite.py` compara cada view com o cálculo em pandas (8 testes na versão 1 e 10 na versão 2, todos passando).
- **Resultado:** ouro validada localmente antes de ir ao Databricks. A captura abaixo é a saída real do teste (a tabela final é o `gold_kpis_ano`: INDE, IDA, IEG, IPV e percentuais por ano).

![Saída do teste da camada ouro: verificações contra pandas, todas passando](figuras_documento/fig_02_testes_ouro.png)

### Etapa 3 — Levar para o Databricks
- O login no Databricks e o envio do CSV foram feitos pelo dono da conta.
- Tabela `workspace.passos_magicos.silver_aluno_ano`; executados `03_gold.sql` e `04_comentarios.sql` (96 descrições de campo na versão 1 e 115 na versão 2, além das descrições de tabela, geradas por `src/gerar_genie.py` a partir do dicionário).
- Conferência: os KPIs por ano no Databricks batem com os do sqlite e do pandas.
- **Resultado:** esquema com a tabela prata e as views ouro (10 objetos na versão 2; evidência em `evidencias/databricks_catalogo_tabelas_views.jpg`).

![Catálogo do Databricks: esquema passos_magicos com a tabela prata e as 9 views ouro (versão 2)](../evidencias/databricks_catalogo_tabelas_views.jpg)

### Etapa 4 — Configurar e validar a Genie
- Instruções gerais em 8 blocos (contexto, regras de média e contagem, defasagem, pedras, causalidade, limites) em `genie/instrucoes_gerais.md`; 6 views conectadas na versão 1 (todas menos `gold_trajetoria`) e 8 na versão 2; 7 consultas de exemplo; 6 perguntas sugeridas; descrição em português.
- 16 benchmarks (`genie/benchmarks.sql`): 10 com SQL de referência e 6 de limite (causalidade, evasão, dados pessoais, comparação de fase entre 2024 e 2025). O SQL de referência foi conferido contra pandas **antes** do teste.
- **Run 1:** 13 de 16 (81%). Três falhas: B04 (contagem por pedra perdeu alunos por filtro indevido), B10 (usou a fase equivalente no lugar da fase do ano) e L01 (concluiu que o programa "melhorou", o que é causalidade).
- Ajustei as instruções (v2) para esses três pontos e rodei de novo. **Run 2:** 16 de 16 (100%).
- **Limite honesto:** os ajustes foram feitos olhando exatamente as perguntas que falharam; 100% não garante o mesmo resultado em perguntas novas. Ver `genie/resultados_validacao.md`.

![Genie configurada: nome e descrição em português (aba About da configuração)](../evidencias/genie_agente_configurado_sobre.jpg)

![Perguntas sugeridas cadastradas na Genie (Configure, About, Common questions)](../evidencias/genie_perguntas_sugeridas.jpg)

![Primeira execução dos benchmarks: 13 de 16 (81%)](../evidencias/genie_benchmark_run1_13de16_81pct.jpg)

![Segunda execução dos benchmarks, com as instruções v2: 16 de 16 (100%)](../evidencias/genie_benchmark_run2_16de16_100pct.jpg)

### Etapa 5 — Dashboard (páginas 1 a 3)
- Criado com o assistente de IA do próprio Databricks a partir de uma especificação em português; depois **conferido número a número** contra o SQL.
- Defeitos achados e corrigidos: gráfico empilhado que somava variações de indicadores diferentes; pedras em ordem alfabética (escondia a diagonal de permanência); rótulos em inglês; fases 8 e 9 sem dados na legenda; título com sufixo de data.
- **Resultado:** Visão Geral, Fases e Indicadores, Trajetória; 3 datasets locais; filtros de Gênero, Ano e Tipo de Instituição.

![Página Visão Geral: contadores e evolução dos indicadores](../evidencias/dashboard_p1_visao_geral.jpg)

![Filtro de Ano em 2025 aplicado: os contadores mudam e batem com a view gold_kpis_ano](../evidencias/dashboard_filtro_ano_2025.jpg)

![Página Fases e Indicadores](../evidencias/dashboard_p2_fases_indicadores.jpg)

![Página Trajetória: matriz de transição de pedras e variação média anual](../evidencias/dashboard_p3_trajetoria.jpg)

### Etapa 6 — Analisar as 11 perguntas e completar o dashboard (página 4)
- `src/analise.py` responde Q1 a Q11 com tabelas, 7 gráficos e `relatorio_numerico.txt`; a interpretação está em `docs/analise_resultados.md`.
- Página 4 do dashboard ("Percepção, Psicossocial e Risco"): 5 datasets SQL (`sql/05_dashboard_datasets_pagina4.sql`) cobrindo Q4, Q5, Q6, Q7 e Q9. A regra de risco do dashboard bate exatamente com a do Python.
- A conferência achou um erro **no próprio script** (o percentual de IPV acima do corte em 2023 contava IPV ausente como "abaixo": 34,3% em vez de 34,8%); foi corrigido.

![Q7: pesos dos indicadores sobre o IPV e corte do ponto de virada (gráfico gerado por src/analise.py)](analise/fig_q7_ipv.png)

![Página 4 do dashboard: autoavaliação comparada ao desempenho e IPP por nível de defasagem](../evidencias/dashboard_p4_percepcao_e_ipp.jpg)

![Página 4 do dashboard: IPV e perfil de quem passa do corte](../evidencias/dashboard_p4_ipv_e_perfil.jpg)

![Página 4 do dashboard: alunos por faixa de prioridade e percentual que passa a Quartzo](../evidencias/dashboard_p4_risco.jpg)

### Etapa 7 — Relatório gerencial
- A primeira versão do item 6 foi uma apresentação em slides (17 slides, `src/gerar_apresentacao.py`). A forma esperada pela banca é um documento, então o item passou a ser um **relatório gerencial** em Word e PDF: capa, sumário, 6 seções, 3 anexos, 13 figuras e 12 tabelas numeradas, com fonte em cada figura e tabela. A apresentação em slides ficou como material de apoio (por exemplo, para o vídeo) em `apresentacao/`.
- O relatório é gerado por `src/gerar_figuras_relatorio.py` (gráficos a partir das tabelas de `docs/analise/`) e `src/gerar_relatorio.py` (documento Word); o PDF sai do Word (`docs/exportar_documento.ps1`).
- Estrutura: 1. Sumário executivo; 2. Contexto, dados e método; 3. Resultados da análise (as 11 perguntas); 4. Dashboard e Genie como apoio à decisão; 5. Recomendações; 6. Limitações; Anexos A (decisões técnicas), B (qualidade dos dados) e C (reprodutibilidade e localização dos arquivos).
- Padrão visual institucional: fundo branco, fonte única (Calibri), texto corrido, paleta contida (azul, vermelho de alerta e cinzas, validada para daltonismo) e tabelas com linhas finas. Os textos foram escritos em linguagem direta, sem travessões e sem frases de efeito.
- Cada página foi conferida nas imagens exportadas; os ajustes feitos incluíram a numeração cruzada de figuras e tabelas, o sumário executivo em uma página e a remoção da faixa de aviso do console nas capturas de tela.
- Em 22/12/2026, a pedido do grupo, o relatório foi substituído pelo documento de entrega no formato da Fase 3 (Etapa 10).

### Etapa 8 — Organizar, publicar e documentar
- Pastas separadas: `1_DESENVOLVIMENTO` (tudo o que foi feito; é o repositório) e `2_ENTREGA_APP_POS` (o que vai para o aplicativo da pós).
- Verificação de privacidade antes de subir: nenhum e-mail, token, identificador de aluno ou dado pessoal nos arquivos versionados; `data/` fica só no computador.
- GitHub: repositório público criado e enviado (72 arquivos no primeiro envio, nenhum da pasta `data/`). Databricks: dashboard publicado; Genie finalizada (nome, descrição, perguntas sugeridas). Arquivo TXT de links e este documento.

![Repositório no GitHub (ramo main, pastas apresentacao, docs, evidencias, genie, relatorio, sql, src e tests)](../evidencias/github_repositorio.jpg)

![Dashboard publicado no Databricks (versão publicada, atualizada há 10 segundos no momento da captura)](../evidencias/dashboard_publicado.jpg)

### Etapa 9 — Revisão do tratamento com o grupo (versão 2 das camadas)
- O grupo enviou um pacote com um script próprio de tratamento, as tabelas resultantes (fato, dimensão do aluno e de/para do RA de 2025) e uma planilha de revisão manual dos vínculos.
- Reexecutei o script sobre a base original (ele reproduziu os arquivos) e comparei com a prata da versão 1: todos os campos coincidiram nas 4.092 linhas, e o vínculo de 2025 coincidiu em 1.056 dos 1.062 RAs. Cada divergência foi conferida na base original (`docs/revisao_tratamento_grupo.md`).
- Incorporado como regra no código: data de nascimento e gênero no vínculo de 2025 (aceitando dia e mês trocados), INDE histórico com tolerância de 0,001 (corrigiu um erro de arredondamento da versão 1), desempate por nascimento e ingresso, rota por nascimento, gênero e ingresso quando não há INDE histórico, remoção do registro duplicado de 2025, modelo estrela (`gold_dim_aluno` e `gold_de_para_ra_2025`) e instituição de ensino em dois níveis (decisões D2, D8, D9 e D10).
- Não adotado: dados pessoais nas tabelas publicadas, vínculos só pelo ano de nascimento (dois casos contradizem o ano de ingresso) e decisões manuais fora do código.
- **Resultado:** 4.091 linhas, 46 colunas e 1.964 alunos; 758 RAs de 2025 ligados ao histórico (753 com confiança alta e 5 com média) e nenhum ambíguo; 59 verificações de qualidade e 10 testes da ouro. As conclusões das análises não mudaram; os números de 2025 mudaram pouco (por exemplo, a variação do IDA dos mesmos alunos passou de −0,58 para −0,59).
- Databricks: o dono da conta enviou o CSV da versão 2 pela interface (tabela de apoio no esquema `default`), que foi gravado na tabela definitiva com `CREATE OR REPLACE TABLE` e `CAST` em cada coluna; as views e as descrições foram reexecutadas. A conferência bateu com o local: 4.091 linhas, 1.964 alunos, soma de verificação CRC32 igual, 115 descrições, 9 views e KPIs por ano iguais.
- Genie: instruções atualizadas (dimensão do aluno, de/para do RA, instituição em dois níveis e vínculo de 2025) e duas views novas; **run 3:** 16 de 16. Cinco critérios de avaliação ainda traziam números da versão 1; foram corrigidos e o **run 4** também deu 16 de 16. O dashboard foi republicado e atualizado.
- Os quatro outros integrantes foram convidados como usuários do workspace; as permissões de edição são concedidas pelo dono da conta.

![Conferência da camada prata versão 2 no Databricks: linhas, alunos, soma de verificação, descrições, views e KPIs por ano](../evidencias/databricks_validacao_prata_v2.jpg)

![Terceira execução dos benchmarks, com a prata versão 2: 16 de 16 (100%)](../evidencias/genie_benchmark_run3_16de16_100pct.jpg)

![Quarta execução dos benchmarks, com os critérios atualizados para a versão 2: 16 de 16 (100%)](../evidencias/genie_benchmark_run4_16de16_100pct.jpg)

### Etapa 10 — Documento de entrega no formato da Fase 3
- O grupo pediu que o PDF do portal seguisse o documento entregue na Fase 3: Times New Roman 12 justificado, entrelinha 1,25 e recuo na primeira linha; títulos em negrito 18, 16 e 13; legendas acima de tabelas e figuras; tabelas com cabeçalho vinho; marcadores "●"; capa "DATATHON / FASE 5 / FIAP" com os cinco integrantes, os RMs e a data.
- Estrutura: 1 Compreensão do problema; 2 Base de dados e escopo; 3 Arquitetura da solução; 4 Pipeline de engenharia de dados (passo a passo da bronze à ouro, em 12 etapas, e conferência da carga); 5 Tratamentos e regras de transformação (inclui o vínculo de 2025, a deduplicação e a revisão do grupo); 6 Dashboard e Genie; 7 Análises e resultados; 8 Recomendações; 9 Conclusão; 10 Referências; 11 Links de acesso.
- Gerado por `src/gerar_relatorio.py` (20 tabelas e 16 figuras); o PDF sai do Word. Arquivo: `relatorio/Datathon_Fase5_Passos_Magicos.pdf`. A cópia da entrega, com os links do Databricks, é montada por `src/montar_entrega.py` em `2_ENTREGA_APP_POS/03_DOCUMENTO_DE_ENTREGA/`.

![Páginas do documento de entrega no formato da Fase 3](figuras_documento/fig_07_relatorio.png)

## 5. Decisões técnicas

| # | Decisão | Motivo |
|---|---|---|
| D1 | Q10: tratar as pedras como faixas de INDE e analisar também a evolução por fase (Alfa a 10) | No documento PEDE, as fases vão de Alfa a 13 e as pedras classificam o INDE; o enunciado chama as pedras de "fases" |
| D2 | Chave do aluno: RA em 2022 a 2024; em 2025 vínculo pelo INDE histórico com tolerância, gênero e data de nascimento (sem INDE histórico, por nascimento, gênero e ingresso, só com candidato único), com a confiança registrada | O RA foi renumerado em 2025 (o INDE de 2024 do mesmo RA coincide em 1 de 458). Na versão 2, o vínculo foi validado em 753 de 753, 499 de 499 e 329 de 329 casos |
| D3 | Usar a pedra gravada na base e os cortes observados 6/7/8 | Os cortes 6,2/7,4/8,5 do PDF só reproduzem a pedra gravada em 66% a 72% das linhas; 6/7/8 não têm sobreposição em nenhum ano |
| D4 | "INCLUIR" vira nulo; valores acima de 10 são truncados só na ouro; zeros suspeitos ficam sinalizados | Preserva o dado bruto e o torna rastreável |
| D5 | Casa Mágica, Universitário e Formado ficam fora das comparações por fase, mas entram nas contagens | Fórmula própria do INDE e ausência de indicadores |
| D6 | Dados brutos e tabelas por aluno não vão ao GitHub público | Menores de idade; a base tem data de nascimento, escola e nomes de avaliadores |
| D7 | Usar a tabela de equivalência de fases do documento PEDE para comparar 2024 e 2025, mantendo 2025 destacado | Aceita pelo grupo. A Q11 mostrou depois que a defasagem de 2025 não é comparável, e por isso é tratada como alerta |
| D8 | Remover registros repetidos no mesmo ano com avaliações; sinalizar os iguais sem avaliações | Um registro de 2025 era cópia de outro e virava um segundo aluno; dois de 2024 sem avaliações podem ser gêmeos |
| D9 | Modelo estrela por views: fato aluno-ano, dimensão do aluno e de/para do RA de 2025 | Derivados da prata, sem carga extra no Databricks |
| D10 | Instituição de ensino em dois níveis (tipo e detalhe) | O tipo serve às comparações; o detalhe preserva bolsa, apadrinhamento e parcerias |

## 6. Problemas encontrados e como foram resolvidos

| Problema | Como foi resolvido |
|---|---|
| Os cortes de pedra do PDF não batem com a base | Adotados os cortes observados 6/7/8 (D3). Um primeiro número de divergência (25% a 57%) estava inflado por grafia sem acento ("Agata") e foi corrigido para 28% a 34% |
| RA renumerado em 2025 impede ligar os mesmos alunos | Vínculo pelo INDE histórico com validação cruzada (D2) |
| Falso alarme de qualidade (INDE de 2022 arredondado) | Tolerância de 0,001 no teste |
| O upload do CSV caiu no esquema `default` | `ALTER TABLE ... RENAME TO workspace.passos_magicos.silver_aluno_ano` |
| Um clique por coordenada no Databricks acionou um assistente de IA ("Benchmark Expansion") | Interrompido; conferi que os benchmarks não mudaram; passei a clicar por texto |
| Genie errou 3 de 16 no primeiro teste | Instruções reescritas (v2) para contagem simples, fase de um só ano e causalidade; 16 de 16 no segundo teste |
| Gráfico do dashboard somava variações de indicadores diferentes | Trocado por barras agrupadas |
| O script Python contava IPV ausente como "abaixo do corte" | Corrigido (34,3% para 34,8%) e reconferido no dashboard |
| O vínculo de 2025 falhava quando o INDE ficava na fronteira de arredondamento | Comparação com tolerância de 0,001 (Etapa 9) |
| Um registro de 2025 repetido virava dois alunos | Remoção do registro repetido (D8) |
| Critérios da Genie com números da versão 1 depois da carga da versão 2 | Critérios corrigidos e teste repetido (run 4, 16 de 16) |
| A apresentação em slides não tinha o formato esperado pela banca | Substituída por um relatório em formato de documento (Etapa 7); os slides ficaram como apoio |
| Faltavam LibreOffice e pptxgenjs | Usei python-pptx, python-docx e o Office instalado para gerar os PDFs; nenhum pacote foi instalado sem autorização |
| Metadados dos arquivos com o autor padrão da biblioteca ou o nome do usuário do Windows | Autor ajustado para o usuário do GitHub antes da publicação |

## 7. Resultados da análise (Q1 a Q11)

População: grupo regular, 3.871 registros aluno-ano (860, 951, 1.029 e 1.031 por ano), indicadores truncados em 10. Pares de anos consecutivos do mesmo aluno: 581, 667 e 723. Detalhes e ressalvas em `docs/analise_resultados.md`.

| Pergunta | Resposta curta | Números-chave |
|---|---|---|
| Q1 Defasagem (IAN) | A maioria está em defasagem moderada. Os alunos de 16 anos ou mais são o grupo prioritário em 2022 a 2024. O salto de 2025 não é comparável (Q11) | Em fase 30%, 42%, 48% e 40%; severa 3,3%, 1,5%, 0,3% e 7,2%; 84,1% dos de 16+ em atraso |
| Q2 Desempenho (IDA) | Tendência consistente de queda em 2024 e 2025 | IDA 6,09; 6,66; 6,38; 5,94. Mesmos alunos: +0,12 (não significativo), −0,45 e −0,59 (p < 0,001) |
| Q3 Engajamento (IEG) | IEG alto anda junto com IDA e IPV altos; um indicador alto sozinho não basta | ρ com IDA 0,45 a 0,60; quartil mais alto de IEG: 58% Topázio; mais baixo: 38% Quartzo |
| Q4 Autoavaliação (IAA) | Não acompanha desempenho nem engajamento e é otimista | ρ 0,11 a 0,15; IAA mais de 2 pontos acima do IDA em 55%, 46%, 52% e 61% |
| Q5 Psicossocial (IPS) | Sem padrão robusto ligado a mudanças de IDA ou IEG | ρ de 0,02 a 0,11; IPS com poucos valores distintos (ruído) |
| Q6 Psicopedagógico (IPP) | Reforça moderadamente os sinais de defasagem | ρ 0,17, 0,20 e 0,28; IPP médio em 2025: 7,94 (em fase), 7,51 e 6,83 (severa) |
| Q7 Ponto de virada (IPV) | Seguido por IPP, IDA e IEG; psicossociais quase não contam; IPV sem calibração estável | R² 0,63; ponto de virada de 2022 equivale a IPV ≥ cerca de 8,35 |
| Q8 Visão multidimensional | Resultados melhores combinam IDA e IEG altos | IDA 27,7%, IEG 21,4%, IPV 18,4% da diferença Topázio−Quartzo (3,10 pontos) |
| Q9 Risco | Regra simples funciona; modelo não acrescenta | Alta 30,6%, Média 28,8%, Baixa 4,6% passam a Quartzo; AUC 0,843 contra 0,837 |
| Q10 Efetividade | Sem evolução positiva consistente; não dá para atribuir ao programa | Variação do INDE dos mesmos alunos: −0,03, −0,04 e −0,22; metade permanece na pedra |
| Q11 Descobertas | Defasagem de 2025 não comparável; IEG acionável; fila de acompanhamento; lacuna escola privada × pública | Fase efetiva +2,21 e ideal +2,78 em 2025 (antes cerca de +0,7 e +0,5); IDA privada − pública: 1,18; 0,28; 1,18; 1,67 |

![Engajamento (IEG) e pedras: no maior quartil, 58% estão em Topázio](analise/fig_q3_ieg_pedra.png)

![Decomposição da diferença de INDE entre Topázio e Quartzo](analise/fig_q8_decomposicao_inde.png)

![Regra de prioridade: percentual que passa a Quartzo no ano seguinte (teste 2024 para 2025)](analise/fig_q9_regra_risco.png)

![Defasagem de 2025: a fase ideal avançou mais que a fase efetiva](analise/fig_q11_defasagem_2025.png)

**Regra de prioridade (Q9).** Quatro sinais: INDE até 7, IEG abaixo de 7,5, IDA abaixo de 5,5 e IPV abaixo de 7. Prioridade **alta** com 3 ou 4 sinais, **média** com 2, **baixa** com 0 ou 1. Alvo: aluno que não estava em Quartzo e passa a Quartzo no ano seguinte.

**Recomendações priorizadas**

| # | Ação | Impacto | Viabilidade | Evidência |
|---|---|---|---|---|
| 1 | Recalcular a defasagem com uma tabela única de fases antes de comparar anos | Alto | Alta | Forte |
| 2 | Usar a regra de prioridade (alta e média) para direcionar o acompanhamento | Alto | Alta | Moderada (teste em uma transição) |
| 3 | Monitorar o engajamento (IEG) como alerta precoce | Alto | Alta | Forte, mas associativa |
| 4 | Padronizar identificador do aluno, status de evasão e ponto de virada anuais | Alto | Média | Forte |
| 5 | Investigar a queda do IDA nas fases iniciais em 2025 | Médio | Média | Moderada |
| 6 | Revisar o questionário de autoavaliação e a codificação dos zeros | Médio | Alta | Forte |
| 7 | Estudar a lacuna entre escola privada e pública | Médio | Média | Moderada |

## 8. Genie: configuração e validação

- **Agente:** "Passos Mágicos — Genie (Datathon Fase 5)", sobre `gold_aluno_ano`, `gold_kpis_ano_fase`, `gold_defasagem_ano_fase`, `gold_kpis_ano`, `gold_variacao_anual`, `gold_transicao_pedra`, `gold_dim_aluno` e `gold_de_para_ra_2025`; warehouse Serverless Starter.
- **Contexto semântico:** instruções gerais (`genie/instrucoes_gerais.md`) e 115 descrições de campo (`sql/04_comentarios.sql`), ambas derivadas do dicionário de métricas.
- **O que a Genie não deve responder com segurança:** causalidade, evasão, comparação de fase entre 2024 e 2025 sem ressalva, correlação de componentes com o INDE como "efeito" e dados pessoais. Nesses casos ela declara a limitação (benchmarks L01 a L06).

| | Run 1 | Run 2 | Run 3 | Run 4 |
|---|---|---|---|---|
| Instruções | v1 | v2 | v2 atualizadas e prata versão 2 | iguais ao run 3; critérios com valores da versão 2 |
| Resultado | 13 de 16 (81%) | 16 de 16 (100%) | 16 de 16 (100%) | 16 de 16 (100%) |
| Falhas | B04, B10, L01 | nenhuma | nenhuma | nenhuma |

Limites da validação: 16 perguntas, ajustes feitos sobre as mesmas perguntas, uma execução por run, juiz que também é modelo de linguagem. Antes de usar com gestores, testar perguntas novas. Os prints estão nas Etapas 4 e 9.

## 9. Dashboard

| Página | Conteúdo | Perguntas |
|---|---|---|
| Visão Geral | 4 contadores (alunos atendidos, INDE, IDA, % defasagem severa), evolução de INDE, IDA e IEG, níveis de defasagem e pedras por ano | Q1, Q2, Q10 |
| Fases e Indicadores | IDA por fase e ano, mapa de calor de defasagem severa, IEG por faixa de IDA, indicadores por pedra | Q1, Q2, Q3, Q8 |
| Trajetória | Matriz de transição de pedras e variação média anual de INDE, IDA e IEG | Q2, Q10 |
| Percepção, Psicossocial e Risco | IAA × IDA, IPP × defasagem, variação do IPS, IPV e perfil acima do corte, alunos por faixa de prioridade e % que passa a Quartzo | Q4, Q5, Q6, Q7, Q9 |

Filtros globais: Gênero, Ano e Tipo de Instituição. Conferência: contadores sem filtro (INDE 7,30; IDA 6,27; defasagem severa 3,1%) e com Ano = 2025 (INDE 7,37; IDA 5,9; severa 7,2%) batem com as views. Limites: Q8 e Q11 ficam no documento de entrega; as caixas de leitura de cada página explicam os filtros e o aviso de 2025. Publicado em modo padrão (os visualizadores consultam com a credencial do publicador). Os prints das páginas estão nas Etapas 5, 6 e 8.

## 10. Onde está tudo (caminhos)

### 10.1 No computador

A raiz do projeto é a pasta `Datathon_Fase5`, dentro de Downloads.

```
Datathon_Fase5\
  LEIA-ME_PRIMEIRO.md          mapa das duas pastas
  1_DESENVOLVIMENTO\           tudo o que foi feito (é o repositório do GitHub)
    README.md  requirements.txt  .gitignore
    src\        pede_prep.py  analise.py  gerar_genie.py  gerar_apresentacao.py
                gerar_figuras_documento.py  gerar_documento.py  montar_entrega.py
                gerar_figuras_relatorio.py  gerar_relatorio.py
    sql\        03_gold.sql  04_comentarios.sql  05_dashboard_datasets_pagina4.sql
    genie\      instrucoes_gerais.md  perguntas_sugeridas.md  exemplos_sql.sql  benchmarks.sql
                validacao_genie.md  resultados_validacao.md
    docs\       dicionario_metricas.md  decisoes_tecnicas.md  dq_checks.csv  dashboard.md
                analise_resultados.md  revisao_tratamento_grupo.md  exportar_documento.ps1
                DOCUMENTO_COMPLETO_PROJETO.md/.docx/.pdf
                analise\   (tabelas csv, gráficos png, relatorio_numerico.txt)
                figuras_documento\   (figuras geradas para este documento)
    relatorio\     Datathon_Fase5_Passos_Magicos.docx/.pdf  figuras\   (item 6 do enunciado)
    apresentacao\  Passos_Magicos_Datathon_Fase5.pptx/.pdf  exportar.ps1   (slides de apoio)
    evidencias\    prints do dashboard, da Genie e do catálogo
    tests\         test_gold_sqlite.py  sqlite_env.py
    data\          raw\ (base e documento oficiais)  derived\ (prata)   <- só no computador, não vai ao GitHub
  2_ENTREGA_APP_POS\           o que vai para o aplicativo da pós
    01_ENTREGA_LINKS.txt         arquivo TXT com todos os links (o que o enunciado pede)
    02_DOCUMENTO_COMPLETO_DO_PROJETO.docx/.pdf
    03_DOCUMENTO_DE_ENTREGA\     Datathon - Fase 5.docx/.pdf (item 6, com os links do Databricks)
    04_EVIDENCIAS\               prints
    05_VIDEO\                    colocar aqui o arquivo ou o link do vídeo
    CHECKLIST_ENTREGA.md
```

### 10.2 No GitHub

Repositório: https://github.com/Caike01/datathon-passos-magicos-fase5 (público, ramo `main`). Arquivos principais:

| O quê | Caminho |
|---|---|
| Documento de entrega (item 6) | `relatorio/Datathon_Fase5_Passos_Magicos.pdf` e `.docx` |
| Revisão do tratamento (versão 2) | `docs/revisao_tratamento_grupo.md` |
| Slides de apoio | `apresentacao/Passos_Magicos_Datathon_Fase5.pdf` e `.pptx` |
| Validação da Genie | `genie/resultados_validacao.md` e `genie/validacao_genie.md` |
| Resultados interpretados | `docs/analise_resultados.md` |
| Decisões técnicas | `docs/decisoes_tecnicas.md` |
| Dicionário de métricas | `docs/dicionario_metricas.md` |
| Camada ouro | `sql/03_gold.sql` |
| Este documento | `docs/DOCUMENTO_COMPLETO_PROJETO.md` (também `.docx` e `.pdf`) |

### 10.3 No Databricks

Workspace Free Edition (conta do grupo). Os links abaixo só abrem para quem tem login com acesso ao workspace; nos arquivos públicos, `<WORKSPACE>` e `<ORG>` substituem o endereço real, que consta apenas no TXT de entrega e na versão deste documento que vai ao aplicativo da pós.

| Objeto | Identificação | Endereço |
|---|---|---|
| Esquema com a camada analítica | catálogo `workspace`, esquema `passos_magicos` (tabela prata e 9 views) | https://<WORKSPACE>.cloud.databricks.com/explore/data/workspace/passos_magicos?o=<ORG> |
| Tabela prata | `workspace.passos_magicos.silver_aluno_ano` | no esquema acima |
| Views ouro | `gold_aluno_ano`, `gold_kpis_ano_fase`, `gold_defasagem_ano_fase`, `gold_kpis_ano`, `gold_trajetoria`, `gold_variacao_anual`, `gold_transicao_pedra`, `gold_dim_aluno`, `gold_de_para_ra_2025` | no esquema acima |
| Dashboard publicado | "Passos Mágicos — Painel Executivo", id `01f1fd4d89361f8eabb7f26b6c192b93` | https://<WORKSPACE>.cloud.databricks.com/dashboardsv3/01f1fd4d89361f8eabb7f26b6c192b93/published?o=<ORG> |
| Dashboard (rascunho, edição) | mesmo id | https://<WORKSPACE>.cloud.databricks.com/sql/dashboardsv3/01f1fd4d89361f8eabb7f26b6c192b93?o=<ORG> |
| Genie | "Passos Mágicos — Genie (Datathon Fase 5)", id `01f1fd48da9e17f881c1964c7ac4b2eb` | https://<WORKSPACE>.cloud.databricks.com/genie/rooms/01f1fd48da9e17f881c1964c7ac4b2eb?o=<ORG> |
| Execuções dos benchmarks | run 1 `01f1fd4a0e2c1c20bf516204bf760ef4`; run 2 `01f1fd4af2e3102f936f52703e49faf9`; run 3 `01f1fe1089a9118aa8ff7b250e0a9cc9`; run 4 `01f1fe1204fd1538890c077586defb30` | na aba Benchmark da Genie |

## 11. Como reproduzir

1. `pip install -r requirements.txt` (Python 3.14 foi o testado).
2. Baixar `BASE DE DADOS PEDE - DATATHON.xlsx` e `PEDE_ Pontos importantes - 2025.pdf` de https://github.com/FIAP/Pos_Tech_DTAT/tree/main/Fase%205/Datathon para `data/raw/`.
3. `python src/pede_prep.py` gera a prata e o relatório de qualidade.
4. `python tests/test_gold_sqlite.py` valida a ouro (10 testes).
5. `python src/analise.py` gera tabelas e gráficos; `python src/gerar_genie.py` confere benchmarks e exemplos; `python src/gerar_figuras_relatorio.py` e `python src/gerar_relatorio.py` montam o documento de entrega (o PDF sai do Word, `docs/exportar_documento.ps1`); `python src/gerar_apresentacao.py` monta os slides de apoio.
6. No Databricks: carregar a prata como tabela, executar `sql/03_gold.sql` e `sql/04_comentarios.sql`, criar a Genie e o dashboard conforme `genie/` e `docs/dashboard.md`.

### Checklist de entrega

- [ ] Colocar o link (ou o arquivo) do vídeo gravado em `05_VIDEO` e no item 7 do TXT.
- [x] Nomes do grupo na capa do documento de entrega e no TXT.
- [ ] Conferir se quem avalia consegue abrir o dashboard e a Genie (a Free Edition não tem link público; as evidências em imagem e o relatório cobrem esse caso).
- [ ] Enviar `01_ENTREGA_LINKS.txt` no aplicativo da pós.

## 12. Roteiro sugerido para o vídeo (até 5 minutos)

| Tempo | Conteúdo |
|---|---|
| 0:00 a 0:30 | Quem somos, o caso Passos Mágicos e o que o painel responde |
| 0:30 a 2:00 | Dashboard: 4 páginas, filtro de Ano em 2025, KPI de defasagem severa (7,2%) e o aviso de comparabilidade |
| 2:00 a 3:30 | Genie: pergunta "Quantos alunos estão com defasagem severa em cada fase em 2025?", aprofundar com uma segunda pergunta e formular a hipótese (mudança de fases) |
| 3:30 a 4:30 | Principais insights: IDA em queda, engajamento como alerta, regra de prioridade (157 + 103 alunos) |
| 4:30 a 5:00 | Limitações e próximos passos |

## 13. Limitações

- Quatro anos e 581 a 723 alunos por transição; sem grupo de controle; sem registro de saída (a base só mostra quem fica).
- IPV, IPP, IPS e IAA são avaliações, com avaliadores e calibração que mudam entre anos.
- A estrutura de fases mudou em 2025, o que afeta fase e defasagem; o vínculo dos alunos de 2025 é inferido pelo INDE histórico, pelo gênero e pela data de nascimento (758 alunos ligados, 753 com confiança alta).
- Associações não provam causa; os testes estatísticos não foram corrigidos para comparações múltiplas.
- O modelo preditivo não foi adotado porque não superou o INDE sozinho e há poucos eventos (35, 51 e 71 por transição).
- A validação da Genie usa 16 perguntas e um juiz automático; vale repetir com perguntas novas.
- O acesso ao Databricks é restrito ao dono (Free Edition); o documento de entrega e as imagens são a evidência para quem não consegue abrir os links.

## Anexo — Lista de siglas

IAN, IDA, IEG, IAA, IPS, IPP, IPV e INDE: indicadores da seção 3.1. PEDE: pesquisa de desenvolvimento educacional. RA: registro do aluno. KPI: indicador-chave. SQL: linguagem de consulta. AUC: área sob a curva ROC. IC: intervalo de confiança. ρ: coeficiente de Spearman.
