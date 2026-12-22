# Análise das perguntas do Datathon (Etapa 4)

Reprodução: `python src/analise.py` (gera as tabelas e os gráficos em `docs/analise/`; os números abaixo vêm de `docs/analise/relatorio_numerico.txt`).

**População:** grupo regular (3.871 registros aluno-ano em 2022 a 2025), indicadores truncados em 10. Pares de anos consecutivos do mesmo aluno: 581 (2022→23), 667 (2023→24) e 723 (2024→25).
**Convenção:** [Fato] vem direto dos dados; [Interpretação] é leitura do que o fato significa; [Hipótese] não foi testada; [Recomendação] é ação sugerida. Associações **não** são causalidade.
**Cautelas que valem para tudo:** (1) em 2025 a estrutura de fases mudou, então comparações de fase e de defasagem com anos anteriores são frágeis (ver Q11); (2) IPV, IPP, IPS e IAA são avaliações (humanas ou por questionário), com avaliadores diferentes ao longo do tempo; (3) o INDE é soma ponderada de IAN, IDA, IEG, IAA, IPS, IPP e IPV, então relacioná-lo a esses componentes é em parte aritmético.

## Q1. Defasagem (IAN): perfil e grupos prioritários
| Ano | Alunos | Em fase | Moderada | Severa |
|---|---|---|---|---|
| 2022 | 860 | 259 (30,1%) | 573 (66,6%) | 28 (3,3%) |
| 2023 | 951 | 399 (42,0%) | 538 (56,6%) | 14 (1,5%) |
| 2024 | 1.029 | 495 (48,1%) | 531 (51,6%) | 3 (0,3%) |
| 2025 | 1.031 | 414 (40,2%) | 543 (52,7%) | 74 (7,2%) |

- [Fato] A maioria dos alunos está em defasagem moderada em todos os anos. De 2022 a 2024 a parcela em fase subiu de 30% para 48% e a severa caiu de 3,3% para 0,3%.
- [Fato] Em 2022 a 2024, 84,1% dos alunos de 16 anos ou mais estavam em atraso, contra 53% a 59% nas outras faixas de idade.
- [Interpretação] **Os alunos mais velhos são o grupo prioritário** quando se olha 2022 a 2024. O resultado de 2025 (7,2% severa) **não deve ser lido como piora**: ver Q11, onde a mudança de numeração das fases explica boa parte do salto.

## Q2. Desempenho acadêmico (IDA): melhora, estagnação ou queda?
| Ano | IDA médio (IC 95%) | Variação dos mesmos alunos (IC 95%) | % que melhorou |
|---|---|---|---|
| 2022 | 6,09 (5,95 a 6,22) | — | — |
| 2023 | 6,66 (6,56 a 6,77) | +0,12 (−0,02 a +0,25), p = 0,37 | 46,7% |
| 2024 | 6,38 (6,25 a 6,51) | −0,45 (−0,60 a −0,32), p < 0,001 | 42,4% |
| 2025 | 5,94 (5,83 a 6,05) | −0,59 (−0,72 a −0,44), p < 0,001 | 33,3% |

- [Fato] A alta de 2023 na média (+0,57) é quase toda efeito de composição: entre os mesmos alunos a variação foi +0,12 e não distinguível de zero.
- [Fato] Em 2024 e 2025 os mesmos alunos pioram, com significância, em duas transições seguidas.
- [Interpretação] **Há uma tendência consistente de queda do IDA em 2024 e 2025.** Para separar tendência de oscilação usei três critérios: variação pareada com intervalo de confiança, teste de Wilcoxon e repetição do sinal em transições consecutivas. Por fase, só 3 de 8 fases mantiveram o sinal entre 2022→23 e 2023→24, então as variações por fase são em grande parte oscilação. As maiores quedas de 2025 estão nas fases 0 e 1 (cerca de −1,0 ponto) e na fase 7 (−0,95, com poucos alunos).
- [Hipótese] A queda de 2025 pode ter relação com a reestruturação, ou com mudança nas avaliações; os dados não permitem separar.

## Q3. Engajamento (IEG) × desempenho (IDA) e ponto de virada (IPV)
- [Fato] Correlação de Spearman do IEG com o IDA: 0,45 a 0,60 por ano; com o IPV: 0,49 a 0,59.
- [Fato] Quartis de IEG dentro do ano: no menor quartil 38,4% dos alunos estão em Quartzo e 0,8% em Topázio; no maior, 0% em Quartzo e 58,3% em Topázio (IDA médio 4,81 contra 7,37; IPV 6,58 contra 8,24). Gráfico: `fig_q3_ieg_pedra.png`.
- [Fato] Combinação de IDA ≥ 7 e IEG ≥ 8,5: 1.223 alunos, 64,7% Topázio e 0% Quartzo. IDA < 7 e IEG < 8,5: 1.306 alunos, 31,1% Quartzo e 0,6% Topázio. Só um dos dois altos: 15% a 17% Topázio.
- [Interpretação] Engajamento alto está associado a melhor desempenho e a mais pontos de virada, e um indicador alto sozinho não basta para chegar ao Topázio.
- [Limite] A associação com pedra é em parte aritmética (o IEG pesa 0,2 no INDE). O IEG de 2024 tem 726 valores distintos contra 54 a 75 nos outros anos, o que sugere outro método de cálculo (ver Q11).

## Q4. Autoavaliação (IAA): coerente com desempenho e engajamento?
- [Fato] Correlação IAA × IDA: 0,11 a 0,15 por ano (sem IAA = 0); IAA × IEG: 0,13 a 0,21. É **fraca**.
- [Fato] A autoavaliação fica mais de 2 pontos acima do IDA em 55% (2022), 46% (2023), 52% (2024) e 61% (2025) dos alunos; só 0,4% a 1,3% ficam mais de 2 pontos abaixo. No conjunto, 28,5% dizem IAA ≥ 8 com IDA < 6; o inverso é 0,1%. Gráfico: `fig_q4_iaa_vs_ida.png`.
- [Fato] O desencontro cresce com a defasagem: diferença média de IAA − IDA de +2,1 (em fase), +2,5 (moderada) e +3,9 (severa).
- [Fato] **190 alunos regulares de 2023 têm IAA = 0** (20%), provável "não respondeu" codificado como zero; com eles, 2023 mostraria 21% de subestimação, que desaparece (1,3%) ao excluí-los.
- [Interpretação] **A percepção dos estudantes não acompanha seu desempenho nem seu engajamento**, e tende a ser otimista. IAA e IDA são medidos em instrumentos diferentes (questionário e notas), então a diferença de nível não é, sozinha, "superestimação"; o que merece investigação é a baixa correlação e o grupo de 28,5% com autoavaliação alta e notas baixas, sobretudo entre defasados.
- [Recomendação] Corrigir a codificação dos zeros e revisar o questionário de IAA.

## Q5. Aspectos psicossociais (IPS) e mudanças de desempenho ou engajamento
- [Fato] Correlação entre a variação do IPS e a variação do IDA: 0,05 (2023), 0,02 (2024), 0,11 (2025) e 0,006 no conjunto; com a variação do IEG: 0,03, 0,03, 0,15 e −0,06. O IPS do ano anterior também não prevê variações (|ρ| ≤ 0,07).
- [Fato] Alunos cujo IPS caiu 1 ponto ou mais, ficou estável ou subiu 1 ponto ou mais tiveram variação de IDA de −0,31, −0,31 e −0,40: praticamente igual. O IPS tem só 12 a 31 valores distintos por ano e mudou 1 ponto ou mais em 64% dos alunos, o que sugere muito ruído de medida.
- [Interpretação] **Não há padrão psicossocial robusto associado a mudanças de desempenho ou de engajamento** nestes dados. 2025 mostra a única associação positiva fraca (0,11 e 0,15), que vale acompanhar.
- [Limite] A ausência de associação pode vir da baixa resolução do IPS, não de ausência de efeito. Não dá para afastar nem confirmar relação com os dados disponíveis.
- [Recomendação] Para a equipe pedagógica, a revisão qualitativa de casos (por exemplo, os 644 pares com queda de 1 ponto ou mais) é mais informativa do que a regra estatística.

## Q6. Psicopedagógico (IPP) × defasagem (IAN)
| Ano | IPP médio: em fase | moderada | severa | Kruskal-Wallis p | ρ(IPP, defasagem) |
|---|---|---|---|---|---|
| 2023 | 7,67 | 7,50 | 6,96 (n=14) | 0,003 | 0,17 |
| 2024 | 7,70 | 7,41 | 7,26 (n=3) | < 0,001 | 0,20 |
| 2025 | 7,94 | 7,51 | 6,83 (n=74) | < 0,001 | 0,28 |

- [Fato] O IPP é mais alto para alunos em fase nos três anos, e o gradiente é estatisticamente significativo. Gráfico: `fig_q6_ipp_defasagem.png`.
- [Interpretação] **As avaliações psicopedagógicas reforçam, de forma moderada, os sinais de defasagem**, sem coincidir com eles.
- [Fato] Divergências que justificam análise aprofundada: alunos em fase com IPP no quartil inferior (80, 105 e 76 por ano) e alunos defasados com IPP no quartil superior (158, 122 e 126). Em 2025, os 74 alunos em defasagem severa têm IPP médio de 6,83.
- [Limite] A faixa severa tem 14 alunos em 2023 e 3 em 2024: não permite conclusão nesses anos.

## Q7. Ponto de virada (IPV)
- [Fato] Correlações do IPV (todos os anos): IPP 0,68; IDA 0,60; IEG 0,55; IAN 0,22; IPS 0,12; IAA 0,14.
- [Fato] Em regressão padronizada (2023 a 2025, n = 2.991, R² = 0,63): IPP 0,50; IDA 0,24; IEG 0,23; IAN 0,07; IPS −0,03; IAA −0,05. Sem o IPP o R² cai para 0,44. Gráfico: `fig_q7_ipv.png`.
- [Fato] Em 2022, "Atingiu PV = Sim" ocorre em 113 alunos, **todos com IPV ≥ 8,375**, e nenhum aluno com IPV ≤ 8,333 atingiu: o ponto de virada equivale a um corte de IPV em torno de 8,35. Alunos acima do corte têm IDA 7,66 e IEG 9,27, contra 5,86 e 8,06 abaixo.
- [Interpretação] Os indicadores acadêmicos e de engajamento **e a avaliação pedagógica (IPP)** estão associados ao IPV; os psicossociais e a autoavaliação praticamente não. Alunos com trajetórias distintas se diferenciam sobretudo pelo IDA e pelo IEG.
- [Limite] O IPV e o IPP são avaliações da mesma equipe, então parte da associação pode ser efeito do avaliador. Se o corte de 2022 valesse nos outros anos, a taxa de ponto de virada oscilaria entre 13% (2022), 35% (2023), 16% (2024) e 27% (2025), o que indica que o IPV **não tem calibração estável** entre anos. O rótulo "Atingiu PV" só existe em 2022.

## Q8. Visão multidimensional e INDE
- [Fato] Como o INDE é uma soma ponderada, a correlação dos componentes com ele é em parte aritmética e não informa sobre "efeito". Por isso decompus a diferença entre as médias de INDE de Topázio e Quartzo (3,10 pontos; 871 e 302 registros, 2023 a 2025) na contribuição de cada componente (peso × diferença de média). Gráfico: `fig_q8_decomposicao_inde.png`.
- [Fato] IDA 27,7%; IEG 21,4%; IPV 18,4%; IAN 10,6%; IAA 9,0%; IPS 6,7%; IPP 6,2%.
- [Fato] Combinações: IDA ≥ 7 e IEG ≥ 8,5 → INDE médio 8,2 (64,7% Topázio); IDA < 7 e IEG < 8,5 → 6,3 (31,1% Quartzo); um dos dois alto → 7,4 a 7,5.
- [Interpretação] **Os resultados mais favoráveis combinam desempenho acadêmico e engajamento altos; os mais desfavoráveis combinam os dois baixos.** IDA, IEG e IPV respondem por dois terços da distância entre as pedras extremas.

## Q9. Situações de risco: regra de priorização e modelo preditivo
**Definição do alvo.** Aluno do grupo regular que **não estava em Quartzo** (INDE ≤ 6) e passa a Quartzo no ano seguinte. Taxa: 6,7% (2022→23), 8,2% (2023→24) e 10,4% (2024→25). Quem já está em Quartzo já é identificado pelo próprio INDE; o objetivo da regra é o alerta antecipado.

**Regra transparente** (bandeiras escolhidas no treino, com lift ≥ 1,5 e cobertura ≥ 8%): INDE até 7; IEG abaixo de 7,5; IDA abaixo de 5,5; IPV abaixo de 7. Prioridade **Alta** = 3 ou 4 bandeiras; **Média** = 2; **Baixa** = 0 ou 1.

| Faixa (teste 2024→25) | Alunos | % dos alunos | Passaram a Quartzo | Taxa | % dos eventos capturados |
|---|---|---|---|---|---|
| Alta | 85 | 12,5% | 26 | 30,6% | 36,6% |
| Média | 73 | 10,7% | 21 | 28,8% | 29,6% |
| Baixa | 523 | 76,8% | 24 | 4,6% | 33,8% |

- [Fato] No teste fora da amostra, as faixas Alta e Média (23% dos alunos) capturam 66% dos eventos, com taxa de 29% a 31% contra 4,6% na Baixa (média geral 10,4%). Gráfico: `fig_q9_regra_risco.png`.
- [Fato] Aplicada a 2025 (previsão para 2026), a regra marca **157 alunos em prioridade Alta e 103 em Média**, de 906 regulares fora do Quartzo.
- [Interpretação] A regra é útil para priorizar o acompanhamento, e a prioridade Média é tão arriscada quanto a Alta no teste.

**Viabilidade de um modelo preditivo.**
- [Fato] A estrutura temporal permite (3 transições, mesmos alunos ligados por `aluno_id`), mas o rótulo é derivado (não há evasão nem ponto de virada explícitos depois de 2022) e há poucos eventos: 35, 51 e 71 por transição.
- [Fato] Regressão logística com 7 indicadores, treinada em 2022→23 e 2023→24 e testada em 2024→25: AUC 0,843 (IC 0,795 a 0,886). Usar só o INDE do ano anterior dá AUC 0,837 (IC 0,790 a 0,880). **A diferença é +0,006 (IC −0,012 a +0,023): o modelo não acrescenta valor.**
- [Interpretação] **O modelo é tecnicamente viável, mas não se justifica agora**: a informação está quase toda no INDE atual, e a regra simples entrega a mesma capacidade com total transparência.
- [Limites] Os limiares foram definidos nos dados de treino; o teste tem uma única transição; a taxa-base em 2025 (10,4%) é maior que no treino (7,5%), possivelmente afetada pela reestruturação; a bandeira "INDE até 7" já embute informação dos outros componentes. A regra mede priorização, não diagnóstico.

## Q10. Efetividade do programa
(Dec. D1: Quartzo, Ágata, Ametista e Topázio são faixas de INDE, não fases; analisei as pedras e as fases Alfa a 10.)

| Transição | Permanece | Sobe | Desce | Quartzo que sobe | Topázio que permanece | Variação média do INDE (IC 95%) |
|---|---|---|---|---|---|---|
| 2022→23 | 51,2% | 24,4% | 24,4% | 64,6% | 57,3% | −0,03 (−0,09 a +0,04) |
| 2023→24 | 50,2% | 24,1% | 25,8% | 52,4% | 65,7% | −0,04 (−0,10 a +0,02) |
| 2024→25 | 51,2% | 16,2% | 32,6% | 31,0% | 69,2% | −0,22 (−0,28 a −0,15) |

- [Fato] Entre os mesmos alunos, o INDE não mostra evolução positiva: variação média próxima de zero em 2023 e 2024 e queda em 2025. A metade permanece na mesma pedra.
- [Fato] Em corte transversal o INDE é maior nas fases finais (2024: 7,84 na fase 6 e 8,39 na fase 7, contra 7,11 na fase 3; 2025: 8,20 e 8,21 contra 7,14), mas não cresce de forma regular nas fases iniciais.
- [Interpretação] **Os indicadores não sugerem evolução positiva consistente ao longo das fases.** O gradiente em corte transversal nas fases finais é compatível com seleção (quem permanece é quem tem melhor desempenho), e não com ganho do aluno.
- [Limites que impedem atribuir mudanças ao programa] não há grupo de controle; não há registro de saída, então só vemos quem fica; idade e fase andam juntas; a numeração das fases mudou em 2025; IPV, IPP e IAA são avaliações subjetivas com calibração variável; e a regressão à média explica parte da alta dos alunos em Quartzo (64,6% sobem em 2023, 31,0% em 2025).

## Q11. Descobertas fora das perguntas anteriores e recomendações
**1. A defasagem de 2025 não é comparável com a dos anos anteriores.** [Fato] Para os mesmos alunos, a fase efetiva avançou +0,68 e +0,73 em 2023 e 2024, e **+2,21 em 2025**; a fase ideal, +0,55, +0,50 e **+2,78**. A defasagem média passou de +0,13 e +0,24 para −0,55, e 50,5% dos alunos "pioraram" contra 18% nos anos anteriores. Das 66 transições para defasagem severa com vínculo, 65 vinham da moderada. Por idade, a defasagem média de 13 a 15 anos foi de −0,1 a −0,5 em 2024 para −1,1 a −1,6 em 2025. Gráfico: `fig_q11_defasagem_2025.png`. [Interpretação] O salto de 0,3% para 7,2% de defasagem severa reflete em grande parte a nova tabela de fases, não necessariamente piora pedagógica. [Recomendação] Recalcular a defasagem histórica com a tabela de 2025 (ou o inverso) antes de qualquer comparação.

**2. IEG é o indicador mais associado a bons resultados e é o mais acionável** (Q3): alunos no quartil superior de engajamento têm 58% em Topázio e nenhum em Quartzo.

**3. Regra de acompanhamento** (Q9): 157 + 103 alunos em 2025 em prioridade Alta ou Média; fila viável para a equipe e testada fora da amostra.

**4. A queda do IDA é consistente em 2024 e 2025** (Q2), com as maiores quedas de 2025 nas fases 0 e 1.

**5. Há uma lacuna de desempenho entre escola privada e pública, que aumentou em 2025.** [Fato] IDA privada − pública: +1,18 (2022), +0,28 (2023, não significativa), +1,18 (2024) e +1,67 (2025, p < 0,001). Só 11% a 13% dos alunos estão em escola privada (muitos com apadrinhamento ou bolsa). [Limite] Associação; perfil e apoio dos grupos são diferentes. O IDA não difere por gênero em nenhum ano; o IEG das meninas é maior em 2023 (+0,11) e 2024 (+0,42).

**6. Qualidade de dados e instrumentos.** [Fato] IEG de 2024 com 726 valores distintos (54 a 75 nos outros anos); RA renumerado em 2025; `Ano ingresso` inconsistente entre abas; "Ativo/Inativo" sempre "Cursando"; 190 zeros em IAA em 2023; rótulo de ponto de virada só em 2022. [Recomendação] Manter um identificador estável do aluno, registrar situação (evasão) e ponto de virada todos os anos, e documentar mudanças de método. Isso habilita análises de evasão e um modelo preditivo de verdade.

### Priorização das recomendações
| # | Ação | Impacto | Viabilidade | Evidência |
|---|---|---|---|---|
| 1 | Recalcular a defasagem com uma tabela única de fases antes de comparar anos | Alto | Alta | Forte (decomposição por aluno) |
| 2 | Usar a regra de prioridade (Alta e Média) para direcionar acompanhamento | Alto | Alta | Moderada (teste em uma transição) |
| 3 | Monitorar engajamento (IEG) como alerta precoce | Alto | Alta | Forte, mas associativa |
| 4 | Padronizar identificador, status de evasão e ponto de virada anuais | Alto | Média | Forte (limites encontrados) |
| 5 | Investigar a queda do IDA nas fases iniciais em 2025 | Médio | Média | Moderada |
| 6 | Revisar o questionário de autoavaliação e a codificação dos zeros | Médio | Alta | Forte |
| 7 | Estudar a lacuna escola privada × pública | Médio | Média | Moderada |

## Limitações gerais
Amostra por transição de 581 a 723 alunos; apenas 4 anos; sem grupo de controle e sem registro de saída; avaliações subjetivas; reestruturação das fases em 2025; vínculo de 2025 inferido (758 alunos ligados ao histórico, 753 deles com INDE e data de nascimento confirmados); testes múltiplos sem correção, então p-valores isolados devem ser lidos com cautela.
