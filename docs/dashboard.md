# Dashboard executivo (AI/BI do Databricks)

Nome: **Passos Mágicos — Painel Executivo** (id `01f1fd4d89361f8eabb7f26b6c192b93`, workspace Free Edition). Estado: **publicado em 21/12/2026** (modo padrão "Share data permission": os visualizadores consultam com a credencial de quem publicou; sem notificação nem agendamento). Compartilhamento mantido no padrão (só o dono e os administradores do workspace), porque a Free Edition não oferece link público. Evidência: `evidencias/dashboard_publicado.jpg`.
Gerado pelo assistente de IA do próprio Databricks a partir de uma especificação em português, corrigido em uma segunda rodada e conferido manualmente contra os números do SQL de referência.

## Estrutura
Três datasets locais (metric views do dashboard), todos sobre as views da camada ouro:
- **Aluno-Ano**: sobre `gold_aluno_ano`; 8 medidas e 7 campos. Médias usam `AVG(x) FILTER (WHERE flag_comparavel = 1)`; `% defasagem severa` só considera o grupo regular; `Alunos atendidos` é `COUNT(DISTINCT aluno_id)` em todos os grupos.
- **Variação Anual**: sobre `gold_variacao_anual`.
- **Transição de Pedras**: sobre `gold_transicao_pedra`.

Filtros globais: **Gênero**, **Ano**, **Tipo de Instituição**. O filtro de Ano está ligado aos 3 datasets; Gênero e Tipo de Instituição só existem no dataset Aluno-Ano, então não filtram a página Trajetória (isso está dito na caixa de leitura da página).

| Página | Widgets | Pergunta do Datathon |
|---|---|---|
| Visão Geral | 4 contadores (alunos atendidos, INDE, IDA, % defasagem severa); linhas de INDE, IDA e IEG por ano; barras 100% de níveis de defasagem por ano; barras 100% de pedras por ano | Q1 (IAN e defasagem), Q2 (IDA no tempo), Q10 (pedras) |
| Fases e Indicadores | IDA por fase e ano; mapa de calor de % de defasagem severa por fase e ano; IEG médio por faixa de IDA; indicadores médios por pedra | Q1, Q2, Q3 (IEG × IDA), Q8 (indicadores × pedra) |
| Trajetória | Matriz de transição de pedras; variação média anual de INDE, IDA e IEG | Q10 (evolução), Q2 |
| Percepção, Psicossocial e Risco | Autoavaliação (IAA) comparada ao IDA; IPP médio por nível de defasagem; variação do IPS e variação de IDA e IEG; % de alunos com IPV de 8,35 ou mais; perfil de quem passa do corte do IPV; alunos por faixa de prioridade; % que passa a Quartzo no ano seguinte, por faixa de prioridade | Q4, Q5, Q6, Q7, Q9 |

A página 4 usa 5 datasets SQL (IAA × IDA, IPP × defasagem, variação do IPS, IPV e corte do ponto de virada, regra de risco), todos no nível aluno-ano do grupo regular, com `ano`, `genero` e `instituicao_tipo`, de modo que os três filtros globais se aplicam a todos. Foram criados pelo assistente do Databricks a partir das consultas que eu escrevi; as faixas usam os mesmos limiares de `src/analise.py`. Na página 1, a caixa de leitura ganhou o aviso de que a defasagem severa de 2025 não é comparável com a dos anos anteriores.

## Conferência manual (21/12/2026)
- Contadores sem filtro: INDE 7,30; IDA 6,27; defasagem severa 3,1%; alunos distintos ~1,96 mil. Batem com a média ponderada das views (3.871 alunos regulares; 119 em defasagem severa; 1.964 alunos distintos, após a revisão v2 da prata).
- Com **Ano = 2025**: INDE 7,37, IDA 5,9 e defasagem severa 7,2%, iguais a `gold_kpis_ano`.
- Tooltip das pedras em 2023: Ágata 246, Ametista 381, Quartzo 72, Topázio 232, total 931, igual à base.
- Variação média 2024: IDA −0,45 e IEG −0,78; 2025: IDA −0,59 e IEG +0,20, iguais ao `gold_variacao_anual`.

## Conferência da página 4 (21/12/2026)
Rodei a lógica SQL dos 5 datasets, agregada, no SQL Editor e comparei com `src/analise.py`: a regra de risco bate exatamente no teste (t = 2024: Alta 85 alunos com desfecho, 26 eventos, 30,6%; Média 73, 21, 28,8%; Baixa 523, 24, 4,6%; valores da revisão v2) e nas transições de treino (522 e 622 alunos, 35 e 51 eventos); IAA superestima 55,1 / 45,9 / 52,3 / 61,5%; IPS 644 / 699 / 621 pares (ΔIDA −0,31 / −0,31 / −0,39); IPP médio por faixa; IPV acima de 8,35: 13,1 / 34,8 / 15,6 / 27,2%. A tabela de perfil do IPV no dashboard (2.978 e 881 alunos; IDA 5,86 e 7,66) é igual à do Python.
A conferência achou uma diferença **do meu script**, já corrigida: o Python contava alunos sem IPV como "abaixo do corte" (34,3% em 2023 em vez de 34,8%).
Detalhes de leitura: as taxas por faixa de prioridade em 2023 têm poucos alunos (Alta: 26 com desfecho, 46%) e 2025 não tem desfecho (não há 2026); o gráfico de alunos por faixa mostra o dimensionamento em cada ano.

## Defeitos encontrados e corrigidos
| Defeito | Correção |
|---|---|
| Gráfico de variação média estava **empilhado**, somando variações de indicadores diferentes (a barra de 2024 chegava a −1,3) | Barras agrupadas, séries "Variação do INDE/IDA/IEG" |
| Matriz de transição e tabela de pedras em ordem alfabética (escondia a diagonal de permanência) | Ordem Quartzo, Ágata, Ametista, Topázio |
| Legenda de fases listava as fases 8 e 9, sem dados no grupo regular | Filtro de fase 0 a 7 |
| Rótulos em inglês ("% of Alunos") e nomes de campo nas legendas | "% de alunos", "Nível de defasagem", "Pedra" |
| Título salvo com sufixo de data | Renomeado manualmente |

## Limitações
- **Cobertura:** Q1 a Q7, Q9 e Q10 têm widgets. A decomposição do INDE (Q8) e os insights (Q11) ficam no documento de entrega, não no dashboard.
- Os gráficos da página 4 usam a paleta padrão do Databricks, sem as cores da minha análise; por exemplo, "Superestima" aparece em verde, o que pode sugerir algo positivo.
- O gráfico de pedras conta todos os alunos com pedra (todos os grupos); os de defasagem e as médias usam só o grupo regular. As caixas de leitura explicam isso.
- Comparações de fase entre 2024 e 2025 usam a equivalência do documento PEDE e exigem cautela (nota na página 2).
- Acesso: o dashboard está publicado, mas só abre para quem tiver login com acesso ao workspace (Free Edition, uma conta). Por isso as evidências visuais ficam em `evidencias/dashboard_*.jpg` e na apresentação; quem precisar abrir ao vivo deve ser adicionado pelo dono no botão Share.
