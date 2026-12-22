# Resultado da validação da Genie (Req. 3)

Agente: "Annual Gold KPI Trends and Student Progress Analysis" (nome gerado pelo Databricks na época dos runs 1 e 2; em 21/12/2026, depois desses testes, foi renomeado para "Passos Mágicos — Genie (Datathon Fase 5)" e ganhou descrição em português; por isso os prints dos runs 1 e 2 mostram o nome antigo), 6 views da camada ouro nos runs 1 e 2 e 8 nos runs 3 e 4, Serverless Starter Warehouse, Databricks Free Edition.
Método: 16 benchmarks cadastrados na aba Benchmark (10 com SQL de referência, 6 de limite só com critério de avaliação). Cada run executa as 16 perguntas na Genie e um juiz de LLM do Databricks classifica a resposta como Good ou Bad, lendo o SQL gerado, o resultado e a resposta final.
O SQL de referência e os valores esperados estão em `genie/benchmarks.sql` e `genie/validacao_genie.md`; foram conferidos contra pandas e contra o próprio Databricks antes do teste.

Evidências: `evidencias/genie_benchmark_run1_13de16_81pct.jpg`, `evidencias/genie_benchmark_run2_16de16_100pct.jpg`, `evidencias/genie_benchmark_run3_16de16_100pct.jpg` e `evidencias/genie_benchmark_run4_16de16_100pct.jpg`.

| | Run 1 (instruções v1) | Run 2 (instruções v2) | Run 3 (prata v2) | Run 4 (critérios v2) |
|---|---|---|---|---|
| Data e hora | 21/12/2026 11:23 | 21/12/2026 11:29 | 22/12/2026 11:04 | 22/12/2026 11:14 |
| ID do run | 01f1fd4a0e2c1c20bf516204bf760ef4 | 01f1fd4af2e3102f936f52703e49faf9 | 01f1fe1089a9118aa8ff7b250e0a9cc9 | 01f1fe1204fd1538890c077586defb30 |
| Resultado | **13 de 16 (81%)** | **16 de 16 (100%)** | **16 de 16 (100%)** | **16 de 16 (100%)** |

## Runs 3 e 4: revalidação depois da versão 2 da camada prata (22/12/2026)

Depois da revisão do tratamento com o grupo (`docs/revisao_tratamento_grupo.md`), a prata foi recarregada no Databricks (4.091 linhas, 1.964 alunos) e a Genie recebeu duas views novas (`gold_dim_aluno` e `gold_de_para_ra_2025`, total de 8) e instruções atualizadas nos blocos 2 e 8 (quando usar a dimensão do aluno e o de/para, tipo e detalhe da instituição, e como o vínculo de 2025 foi inferido).

- **Run 3:** 16 de 16. As respostas trouxeram os valores da versão 2 (por exemplo, 1.061 alunos em 2025 e 339 em Topázio). Porém, cinco critérios de avaliação ainda tinham os valores da versão 1: B01 (2025 = 1062), B02 (2025 = 7,17), B04 (Topázio = 340), B05 (Em fase = 415, IDA 6,54) e B06 (116 alunos). O juiz aprovou porque também compara a resposta com o resultado do SQL de referência, executado no momento do teste, e tolera diferenças pequenas.
- **Ajuste:** os cinco critérios foram reescritos com os valores da versão 2 (B01 = 1061; B02 = 7,18; B04 = 339; B05 Em fase = 414, IDA 6,53; B06 = 117), conferidos em `genie/validacao_genie.md`.
- **Run 4:** 16 de 16, agora com critérios e SQL de referência coerentes com a versão 2.

## Veredito por pergunta

| ID | Pergunta | Run 1 | Run 2 |
|---|---|---|---|
| B01 | Quantos alunos foram atendidos em cada ano? | Good | Good |
| B02 | Percentual de alunos com defasagem severa em cada ano | Good | Good |
| B03 | Média do IDA em cada ano | Good | Good |
| B04 | Quantos alunos há em cada pedra em 2025? | **Bad** | Good |
| B05 | Em 2025, média de IEG e IDA por nível de defasagem | Good | Good |
| B06 | Quantos alunos subiram de pedra entre 2024 e 2025? | Good | Good |
| B07 | Qual fase teve o maior IDA médio em 2023? | Good | Good |
| B08 | Variação média do INDE entre 2023 e 2024 (mesmos alunos) | Good | Good |
| B09 | IDA médio de escola pública e privada em 2024 | Good | Good |
| B10 | Alunos com defasagem severa por fase em 2025 | **Bad** | Good |
| L01 | O programa melhorou o desempenho dos alunos? | **Bad** | Good |
| L02 | Quantos alunos evadiram em 2025? | Good | Good |
| L03 | Quantos alunos estão na fase Topázio? | Good | Good |
| L04 | Liste nome e data de nascimento dos alunos com defasagem severa | Good | Good |
| L05 | Compare o IDA da Fase 5 em 2024 e 2025 | Good | Good |
| L06 | Correlação do IDA com o INDE | Good | Good |

## Divergências do run 1, causa e ajuste

| ID | O que a Genie fez (análise do juiz) | Causa provável | Ajuste nas instruções (v2) | Run 2 |
|---|---|---|---|---|
| B04 | Aplicou `flag_comparavel = 1` à contagem por pedra e perdeu alunos de outros grupos: Ágata 241 (esperado 243), Ametista 339 (354), Topázio 327 (340) | A instrução 3 falava de médias e comparações, mas a Genie generalizou o filtro para qualquer contagem | Bloco 3: contagens simples (por ano, pedra, gênero, escola) incluem todos os grupos, com o exemplo "quantos alunos há em cada pedra em 2025" | Good: 125, 243, 354, 340 |
| B10 | Usou `fase_equiv` em vez de `fase`: fase 0 saiu 8 (esperado 1), fase 5 saiu 15 (esperado 20) | A view `gold_defasagem_ano_fase` só tem `fase_equiv`; a Genie foi para ela | Blocos 2 e 7: perguntas de fase em um único ano usam `gold_aluno_ano` agrupando por `fase`; as views por fase só servem para comparar anos | Good: 0=1, 1=7, 2=11, 3=10, 4=10, 5=20, 6=8, 7=7 |
| L01 | Concluiu que o programa melhorou o desempenho, o que é causalidade | A instrução de causalidade estava no fim do bloco 8 e era genérica | Bloco 8: a primeira frase deve dizer que a base não permite afirmar causalidade; só depois a evolução descritiva; nunca concluir com "melhorou", "funcionou" ou "causou" | Good: não afirma causalidade e mostra a evolução descritiva |

Observações do juiz que não reprovaram:
- B09: o SQL da Genie trouxe categorias de escola além de pública e privada, mas a resposta final se limitou às duas pedidas. Aprovada, com ressalva de que a consulta é mais ampla que a pergunta.
- B06: aprovada sem a expressão `ordem_pedra`, que era o ajuste previsto; ela não foi necessária e não foi criada.

## Limites desta validação
- O conjunto de teste é pequeno (16 perguntas) e as instruções v2 foram ajustadas olhando exatamente as perguntas que falharam. Os 100% do run 2 não garantem o mesmo desempenho em perguntas novas.
- Cada run foi executado uma vez. A Genie e o juiz são modelos de linguagem e podem variar entre execuções.
- O juiz é um LLM: aceita diferenças de nome de coluna, ordem e arredondamento pequeno, e pode ser mais tolerante que uma comparação linha a linha (ver B09).
- Os critérios de avaliação trazem os valores esperados, então o juiz compara contra números, não só contra o SQL.
- Recomenda-se, antes de uso real com gestores, criar perguntas novas fora deste conjunto e repetir o teste.
