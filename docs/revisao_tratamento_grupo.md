# Revisão do tratamento a partir das melhorias propostas pelo grupo (22/12/2026)

Este documento registra a crítica ao material enviado pelo grupo (`dataton_7787.zip`), a varredura feita no tratamento anterior e o que foi incorporado na versão 2 das camadas prata e ouro.

## 1. O que o grupo entregou

| Arquivo | Conteúdo |
|---|---|
| `tratamento_pede.py` | Script de tratamento: empilha as quatro abas, padroniza campos, cria `id_aluno` e o de/para do RA de 2025 |
| `fato_pede.csv` | Fato com uma linha por aluno e ano (4.092 linhas, 41 colunas) |
| `dim_aluno.csv` | Dimensão com uma linha por aluno (1.970 alunos) |
| `de_para_ra_2025.csv` | Como cada RA de 2025 foi ligado ao histórico, com método e confiança |
| `pede_tratado.xlsx` | As três tabelas e uma aba de qualidade (tratamentos e validações cruzadas) |
| `dim_aluno(bronze).xlsx` | Revisão manual dos vínculos (coluna OBS: "Link por INDE", "Apenas 2025", "Excluir" e ligações manuais) |

O script foi reexecutado sobre a base original e reproduziu exatamente os arquivos entregues.

## 2. Comparação com o tratamento anterior

**Campos.** As 4.092 linhas foram casadas por ano e RA. Gênero, idade, ano de nascimento, ano de ingresso, fase, fase ideal, defasagem, INDE, pedra, turma e os dez indicadores e notas coincidem em todas as linhas. A única diferença é proposital: o grupo limita a 10 os valores acima de 10 (122 IAA de 2024 e 26 IPV de 2023) na própria fato; o nosso tratamento preserva o valor bruto na prata e limita só na ouro (decisão D4).

**Vínculo de 2025.** Em 1.056 dos 1.062 RAs de 2025 os dois tratamentos chegam ao mesmo aluno. As divergências e as decisões manuais do grupo foram conferidas uma a uma na base original:

| RA 2025 | Grupo | Tratamento anterior | Evidência na base | Decisão na v2 |
|---|---|---|---|---|
| RA-345 | RA-1281 | ambíguo | Dois alunos de 2024 com INDE quase idêntico (7,98289); a data de nascimento desfaz o empate | Ligado (grupo correto) |
| RA-476 | RA-1437 | ambíguo | Mesmo caso do anterior | Ligado (grupo correto) |
| RA-602 | RA-1472 | sem correspondência | INDE 2024, nascimento, gênero e ingresso iguais; o tratamento anterior falhou por arredondamento (ver seção 4) | Ligado (grupo correto) |
| RA-1036 | sem vínculo no script; ligado a RA-76 na revisão manual | RA-76 | INDE 2022 e 2024, nascimento e gênero iguais | Ligado |
| RA-325 | ligado a RA-985 na revisão manual | ambíguo | INDE 2023 e 2024, nascimento e gênero iguais | Ligado |
| RA-536 | retirado da dimensão na revisão manual, mas mantido na fato | ambíguo | Cópia de RA-325: todos os campos iguais (notas, avaliadores, escola, nascimento), só a turma muda | Registro duplicado removido |
| RA-950 | RA-468 na revisão manual | sem histórico | Nascimento com dia e mês trocados, gênero e ingresso iguais | Ligado (confiança média) |
| RA-372 | RA-846 na revisão manual | sem histórico | Nascimento, gênero e ingresso iguais | Ligado (confiança média) |
| RA-516 | RA-957 na revisão manual | sem histórico | Nascimento com dia e mês trocados, gênero e ingresso iguais | Ligado (confiança média) |
| RA-824 | "Excluir" | sem histórico | Nascimento, gênero e ingresso iguais a RA-234 | Ligado (confiança média) |
| RA-825 | "Excluir" | sem histórico | Nascimento com dia e mês trocados, gênero e ingresso iguais a RA-391 | Ligado (confiança média) |
| RA-228 | RA-809 (confiança média) | sem histórico | Só o ano de nascimento bate; o ingresso contradiz (2024 contra 2022) | Não ligado |
| RA-499 | RA-852 (confiança média) | sem histórico | Só o ano de nascimento bate; o ingresso contradiz (2023 contra 2022) | Não ligado |

## 3. Crítica ao material do grupo

**O que o grupo acertou e foi incorporado**
- Usar a data de nascimento e o gênero para confirmar e desempatar o vínculo de 2025, aceitando dia e mês trocados (erro de conversão do Excel em 2023).
- Comparar o INDE histórico com tolerância, e não por igualdade exata. Isso expôs um defeito no tratamento anterior.
- Separar fato, dimensão do aluno e de/para do RA (modelo em estrela), com método e nível de confiança de cada vínculo.
- Detalhar a instituição de ensino (apadrinhamento, bolsa 100%, empresa parceira, Rede Decisão).
- Registrar os tratamentos e as validações cruzadas numa aba de qualidade.

**O que não foi adotado, e por quê**
1. **Dados pessoais na fato.** Nome, data de nascimento completa e nome da escola de menores de idade não devem ir para camadas publicadas (Databricks e GitHub). Na v2, a data de nascimento é usada só em memória, durante o vínculo, e não é gravada.
2. **Rota "nascimento + gênero + ingresso" sem data completa.** O script aceita o vínculo quando o histórico só tem o ano de nascimento, sem exigir ingresso igual. Os dois casos que entraram assim (RA-228 e RA-499) têm o ano de ingresso em contradição. Na v2 essa rota exige data completa (ou com dia e mês trocados), gênero e ingresso iguais, e candidato único.
3. **Duplicata não tratada.** RA-325 e RA-536 são o mesmo registro em duas turmas. O script desfaz o vínculo dos dois (regra 1:1) e cria dois alunos novos; a revisão manual retira RA-536 da dimensão, mas ele continua na fato, deixando dimensão e fato inconsistentes. Na v2 o registro repetido é removido na prata.
4. **Revisão manual fora do código.** As decisões estão numa planilha, sem como reproduzi-las, e "Excluir" é ambíguo (excluir da revisão ou da base?). Na v2 as decisões viraram regras no código; nenhum registro real de 2025 foi excluído. Os oito casos marcados "Excluir" foram reavaliados: dois têm correspondência por nascimento, gênero e ingresso (RA-824 e RA-825) e foram ligados; os outros seis ficam como alunos sem histórico, marcados como "ingresso anterior sem vínculo".
5. **Truncamento na fato.** Limitar a 10 na própria fato apaga o valor original. Mantida a decisão D4 (valor bruto na prata, limite na ouro).
6. **Falta de grupos e de fase equivalente.** O script não separa Casa Mágica, Universitário e Formado nem traduz as fases de 2025. Sem isso, médias por fase misturam grupos com regras próprias (ex.: Casa Mágica é a fase 11 de 2025). Mantidos `grupo_fase`, `fase_equiv_2022_24`, os sinalizadores de qualidade e os testes automatizados.
7. **Campos extras.** Indicado, Atingiu PV, Rec. Psicologia, Destaques e as classificações (Cg, Cf, Ct) só existem em 2022, e Ativo/Inativo é sempre "Cursando". Incorporados `atingiu_pv`, `indicado` e `rec_psicologia` (2022); os demais ficaram de fora.
8. **"Escola JP II" (2022, 2 registros).** O grupo classifica como "outros". Mantida como privada, com a ressalva "inferido pelo nome" no detalhe.

## 4. Varredura do tratamento anterior

| Ponto | Problema encontrado | Correção na v2 |
|---|---|---|
| Vínculo por INDE | Igualdade após arredondar em 5 casas: valores na fronteira (8,773575) arredondam para lados diferentes e o vínculo falha (RA-602) | Comparação com tolerância de 0,001 |
| Desempate | INDE quase idêntico entre dois alunos deixava o vínculo ambíguo (RA-345 e RA-476) | Desempate pela data de nascimento e, depois, pelo ingresso |
| Duplicatas | Registro repetido em 2025 não era detectado; virava dois alunos | Remoção de registros iguais com avaliações; iguais sem avaliações ficam sinalizados (RA-1644 e RA-1646, possivelmente gêmeos) |
| Data de nascimento | Descartada antes do vínculo | Usada em memória no vínculo e não gravada |
| Modelo de dados | Uma única tabela por aluno e ano | Views `gold_dim_aluno` e `gold_de_para_ra_2025`, derivadas da prata, sem carga extra no Databricks |
| Validação cruzada | Só INDE 2022 e 2023 | Também INDE 2024 (753 de 753) |
| Dependências | Views ouro, descrições da Genie, testes, dashboard e análises dependem das colunas da prata | Colunas mantidas; novas colunas e views descritas; testes ampliados (10 testes) |

## 5. Resultado da versão 2

| Item | Antes | Depois |
|---|---|---|
| Registros aluno-ano | 4.092 | 4.091 (1 duplicata removida) |
| Alunos distintos | 1.974 | 1.964 |
| RAs de 2025 ligados ao histórico | 749 | 758 (753 com confiança alta e 5 com média) |
| Vínculos ambíguos | 4 | 0 |
| Pares de anos consecutivos 2024 para 2025 | 719 | 723 |
| Validação cruzada do INDE histórico | 100% (INDE 2022 e 2023) | 100% (INDE 2022, 2023 e 2024) |
| Views da camada ouro | 7 | 9 |
| Testes automatizados | 8 | 10 |

## 6. Impacto nas análises

As conclusões não mudam. Os números que mudaram, todos ligados a 2025:
- Variação do IDA dos mesmos alunos de 2024 para 2025: de −0,58 para −0,59 (IC de −0,72 a −0,44).
- AUC do modelo logístico e do INDE sozinho: de 0,842 e 0,836 para 0,843 e 0,837.
- Taxa de passagem a Quartzo de 2024 para 2025: de 10,5% para 10,4%; faixa baixa com 523 alunos (antes 519).
- Fase efetiva dos mesmos alunos em 2025: de +2,22 para +2,21.
- Contagens de 2025 com um aluno a menos (1.061 registros; 1.031 no grupo regular); Topázio em 2025: 339.
- Alunos de 2025 fora do Quartzo: 906 (antes 907); prioridade alta e média continuam 157 e 103.
