# Decisões técnicas

Validadas com o grupo em 21/12/2026 ("recomendações ok").

| # | Decisão | Motivo (evidência) |
|---|---|---|
| D1 | Q10: analisar as **pedras como faixas de INDE** (trajetória entre pedras) e a evolução por fase (Alfa a 10), avisando que o enunciado do Datathon chama as pedras de "fases" | No documento PEDE, as fases vão de Alfa a 13 e Quartzo/Ágata/Ametista/Topázio classificam o INDE |
| D2 | Chave do aluno: RA em 2022-2024; 2025 vinculado por INDE histórico, com confiança registrada | RA renumerado em 2025 (INDE 24 do mesmo RA coincide em 1 de 458); vínculo por INDE validado cruzadamente em 498/498 e 329/329 |
| D3 | Pedra: usar a pedra gravada na base e os cortes observados 6/7/8, documentando a divergência com a Figura 3 | Cortes 6,2/7,4/8,5 do PDF reproduzem a pedra gravada em só 66% a 72% das linhas (28% a 34% divergem); os cortes 6/7/8 não têm sobreposição entre pedras em nenhum dos 4 anos |
| D4 | `INCLUIR` vira nulo; > 10 truncado só na ouro; zeros sinalizados e mantidos | Bruto preservado e rastreável |
| D5 | Casa Mágica, Universitário e Formado ficam fora das comparações por fase, mas entram nas contagens | Fórmula do INDE própria (Fase 11) e ausência de indicadores (universitários 2023) |
| D6 | Dados brutos e tabelas por aluno não vão para o GitHub público; só código, SQL, documentação e agregados | Menores de idade; base tem data de nascimento, escola e, em 2025, nomes de avaliadores |
| D7 | Usar `fase_equiv` (tabela de equivalência do documento PEDE) para comparar fases entre 2024 e 2025, mantendo 2025 destacado (`estrutura_fases` visível) | Aceita pelo grupo ("D7 ok", 21/12/2026). A análise da Q11 mostrou depois que a **defasagem** de 2025 não é comparável com a dos anos anteriores; por isso ela é tratada como alerta, não como tendência |

## Achados que eram "a investigar" e foram resolvidos na análise
- A defasagem severa de 0,3% (2024) para 7,2% (2025) reflete, em grande parte, a nova tabela de fases e de idade ideal de 2025 (Q11: fase efetiva +2,22 e fase ideal +2,78 para os mesmos alunos, contra cerca de +0,7 e +0,5 nos anos anteriores).
- A queda do IDA médio (6,4 para 5,9) é consistente nos mesmos alunos em 2024 e 2025 (Q2); a causa não é separável com os dados.
