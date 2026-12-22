# Dicionário de métricas e semântica de negócio (Req. 1)

Base: PEDE (Passos Mágicos), abas 2022 a 2025. Este documento é a fonte para o contexto semântico do Genie.
Cada afirmação traz a origem: **[Doc]** = documento oficial "PEDE Pontos importantes 2025"; **[Dado]** = verificado na base
(ver `dq_checks.csv`); **[Inf]** = inferência nossa, ainda sem confirmação da Passos Mágicos.

## 1. Granularidade e tabelas

| Tabela / view | Granularidade | Uso |
|---|---|---|
| `silver_aluno_ano` | 1 linha por aluno em cada ano (4.091 linhas, 1.964 alunos distintos; revisão v2) | Base limpa e harmonizada; valores brutos preservados |
| `gold_aluno_ano` | igual à prata, indicadores truncados em 10 | Fato principal do dashboard e do Genie |
| `gold_kpis_ano_fase` | ano x fase (só grupo regular) | Médias dos indicadores, % em fase, % defasagem severa |
| `gold_defasagem_ano_fase` | ano x fase x faixa de defasagem | Q1 (IAN) |
| `gold_kpis_ano` | ano | Cartões de KPI do topo do dashboard |
| `gold_trajetoria` | aluno-ano com valores do ano anterior | Base de variações |
| `gold_variacao_anual` | aluno-ano, só anos consecutivos, grupo regular | Q2, Q5, Q9, Q10 |
| `gold_transicao_pedra` | ano x pedra anterior x pedra | Q10 |
| `gold_dim_aluno` | 1 linha por aluno (1.964) | Dimensão do aluno: gênero, ano de nascimento, primeiro e último ano, RAs e vínculo de 2025 |
| `gold_de_para_ra_2025` | 1 linha por RA de 2025 (1.061) | De/para do RA renumerado em 2025 para o `aluno_id` e o RA de 2022 a 2024, com método e confiança |

Relacionamento: todas as views derivam de `silver_aluno_ano`; a chave do aluno é `aluno_id` (ver seção 5). O modelo é em estrela: `gold_aluno_ano` (fato) se liga a `gold_dim_aluno` (dimensão) por `aluno_id`; `gold_de_para_ra_2025` documenta o vínculo de 2025. Não há outras tabelas.

## 2. Indicadores (escala 0 a 10)

| Indicador | Significado | Cálculo [Doc] |
|---|---|---|
| IAN | Adequação de nível (defasagem) | 10 se D >= 0; 5 se -2 <= D < 0; 2,5 se D < -2, com D = Fase efetiva - Fase ideal |
| IDA | Desempenho acadêmico | Média de Matemática, Português e Inglês (fases Alfa a 10); na Fase 11, média de todas as disciplinas do boletim |
| IEG | Engajamento | Soma das pontuações das tarefas registradas / número de tarefas |
| IAA | Autoavaliação | Média das respostas do aluno (0 a 10) |
| IPS | Psicossocial | Média das avaliações dos psicólogos |
| IPP | Psicopedagógico | Média das avaliações pedagógicas (na Fase 11 é substituído pelo ITP) |
| IPV | Ponto de virada | Análise longitudinal da equipe (progresso acadêmico, engajamento, desenvolvimento emocional); não há fórmula aritmética |
| INDE | Índice global | Fases 0 a 10: `0,1·IAN + 0,2·IDA + 0,2·IEG + 0,1·IAA + 0,1·IPS + 0,1·IPP + 0,2·IPV` |

[Dado] O INDE reportado bate com a fórmula acima em 100% das linhas do grupo regular em 2023, 2024 e 2025 (tolerância 0,02). Em 2022 não dá para recalcular porque a aba não tem IPP.
[Dado] O IAN bate com a regra de defasagem em 100% das linhas.
[Doc] Fase 11 (Casa Mágica): `0,5·IDA + 0,1·IEG + 0,1·IAA + 0,1·IPS + 0,1·ITP + 0,1·OE` (sem IAN). Fase 12: `0,1·IAN + 0,4·IDA + 0,2·IEG + 0,1·IAA + 0,2·IPS`.

Limitações de interpretação:
- Como o INDE é soma ponderada de IAN, IDA, IEG, IAA, IPS, IPP e IPV, a correlação desses indicadores com o INDE é em parte aritmética (circularidade). Nunca apresentar como "efeito".
- IPV e IPP são avaliações humanas (subjetivas, com avaliadores diferentes ao longo do tempo).
- Inglês tem 55% a 67% de nulos (só algumas fases cursam); o IDA considera as disciplinas disponíveis.
- IPP não existe em 2022; Q6 só cobre 2023 a 2025.

## 3. Pedra (faixa do INDE)

Pedras são **faixas de INDE do aluno no ano**, não fases do programa. [Dado] Cortes usados nos dados: Quartzo <= 6; Ágata > 6 e <= 7;
Ametista > 7 e <= 8; Topázio > 8. Os cortes 6,2 / 7,4 / 8,5 da Figura 3 do documento não reproduzem a pedra gravada na base
(escala padronizada diferente): 28% a 34% das pedras gravadas divergem desses cortes, conforme o ano [Dado]. A pedra usada nas análises é a gravada na base.
Em relação aos cortes 6/7/8, só 21 linhas divergem: 20 em 2022, com INDE até 0,06 acima do corte (7,004 a 7,028 como Ágata e 8,003 a 8,058 como Ametista), e 1 em 2025 com INDE exatamente 7,000 (resíduo de arredondamento).

## 4. Defasagem

`defasagem = fase efetiva - fase ideal` [Doc]. Valores negativos indicam atraso. Faixas: **Em fase** (>= 0), **Moderada** (-1 e -2), **Severa** (<= -3) [Doc].
[Dado] Defasagens <= -5 (2 linhas: 2022 e 2025) parecem erro de cadastro (sinalizadas por `flag_outlier_defasagem`).

## 5. Chave do aluno e vínculo entre anos

- 2022 a 2024: `aluno_id` deriva do RA. [Dado] Validado: o INDE histórico do mesmo RA coincide entre abas (600/600, 690/690, 472/472).
- 2025: o RA foi renumerado [Dado]. Revisão v2 (com as melhorias propostas pelo grupo): cada aluno de 2025 é ligado ao histórico pelo INDE histórico da aba 2025 ("INDE 22", "INDE 23", "INDE 24") com tolerância de 0,001, mesmo gênero e nenhum INDE conflitante; empates são desfeitos pela data de nascimento (aceitando dia e mês trocados, erro de conversão do Excel em 2023) e depois pelo ano de ingresso. Quem não tem INDE histórico e declara ingresso antes de 2025 é ligado por data de nascimento completa, gênero e ingresso, só com candidato único. Um aluno anterior não pode ser ligado a dois alunos de 2025.
  Resultado: 753 ligados por INDE e data de nascimento (confiança alta), 5 por nascimento, gênero e ingresso (confiança média), 295 sem histórico (novos em 2025) e 8 com ingresso anterior a 2025 sem correspondência; nenhum caso ambíguo.
  Validação cruzada: o INDE histórico da aba 2025 é igual ao INDE do aluno ligado em 753/753 (2024), 499/499 (2023) e 329/329 (2022). A data de nascimento é usada só em memória e não é gravada. Colunas `vinculo_tipo` e `vinculo_conf` e a view `gold_de_para_ra_2025` registram o método e a confiança.
- `Ano ingresso` não é confiável como chave: [Dado] diverge entre abas para o mesmo aluno (59% a 74% de coincidência).

## 6. Fase e grupos comparáveis

- `fase` = fase do programa no ano. [Dado] Em 2024 e 2025 a coluna original `Fase` é a turma (ex.: `4M`, `11A`); a fase é o número inicial. Confere com Fase ideal + Defasagem em 99% das linhas.
- `grupo_fase`: **Regular** (comparável), **Casa Mágica** (2025: turma 11*; 2024: turma 7E [Inf, pela tabela de equivalência do documento]),
  **Universitário** (fase 8 em 2023 e 2024) e **Formado** (fase 9 em 2024). Só `Regular` entra nas médias por fase e nas variações; os demais entram nas contagens.
- [Doc] Em 2025 houve reestruturação das fases (Alfa a 13). `fase_equiv` traduz a fase de 2025 para a estrutura 2022-2024 pela tabela de equivalência do documento.
  Ressalva [Dado]: essa tabela não corresponde aos anos escolares das legendas de 2024 (a Fase 5 de 2024 é "1º EM" na base, mas equivale às Fases 6 e 7, 8º e 9º ano, em 2025). Por isso toda leitura de fase que cruza 2024 e 2025 deve ser tratada com cautela e `estrutura_fases` deve ficar visível.

## 7. Qualidade, tratamento e limites

| Item | Tratamento |
|---|---|
| `INCLUIR` em INDE/Pedra (38 linhas de 2024) | Vira nulo; `flag_placeholder_incluir` |
| Indicadores > 10 (IAA em 122 linhas de 2024; IPV em 26 de 2023) | Bruto na prata; truncado em 10 na ouro; `flag_ind_acima_10` |
| Zeros em IAA (190 em 2023) e IEG (109 em 2024) | Mantidos e sinalizados; podem ser "não avaliado" codificado como 0 [Inf] |
| 63 linhas de 2023 sem nenhum indicador (todas do grupo Universitário) | Mantidas; `flag_sem_indicadores` |
| Idade de 2023 (data do Excel) | Recuperada e confere com o ano de nascimento em 1.014/1.014 linhas |
| `Ativo/Inativo` é sempre "Cursando" | Não há evasão explícita; ausência em ano seguinte não prova saída (RA de 2025 foi renumerado) |
| `Atingiu PV`, `Indicado` e `Rec Psicologia` | Só existem em 2022; incorporados como `atingiu_pv`, `indicado` e `rec_psicologia` (nulos nos outros anos). Não há rótulo explícito de ponto de virada depois de 2022 |
| Registro repetido no mesmo ano (2025: RA-536 é cópia de RA-325, só muda a turma) | Removido na prata (DQ20) |
| Registros iguais sem avaliações (2024: RA-1644 e RA-1646, possivelmente gêmeos) | Mantidos; `flag_possivel_duplicata` (DQ21) |
| Instituição de ensino com rótulos diferentes entre anos | `instituicao_tipo` (comparações) e `instituicao_detalhe` (categoria detalhada) |
| Dados pessoais (nome, data de nascimento, escola, avaliadores) | Não entram na prata |

## 8. O que o Genie não deve responder com segurança
Causalidade ("o programa causou"), evasão, comparações de fase entre 2024 e 2025 sem ressalva, correlação de componentes com o INDE como se fosse efeito,
e qualquer pergunta sobre dados pessoais. Nesses casos deve declarar a limitação.
