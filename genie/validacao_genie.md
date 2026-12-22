# Validação da Genie (Req. 3)

Método: cada pergunta é feita à Genie em linguagem natural. O resultado dela é comparado com o SQL de referência (`genie/benchmarks.sql`), que a Genie não recebe como exemplo. Os resultados esperados abaixo foram calculados localmente em sqlite e conferidos contra um cálculo independente em pandas. As colunas da Genie ficam em branco até o teste ser feito no Databricks; nada abaixo foi respondido pela Genie.

Critério de "confere": mesmos valores, aceitando diferença de nome de coluna, ordem de linhas e arredondamento pequeno (é o que o juiz de benchmarks do Databricks tolera). Divergência de filtro, de denominador ou de definição conta como não confere.

## Resumo

| ID | Pergunta | Tipo | Confere? |
|---|---|---|---|
| B01 | Quantos alunos foram atendidos em cada ano? | Quantitativa, com SQL | |
| B02 | Qual o percentual de alunos com defasagem severa em cada ano? | Quantitativa, com SQL | |
| B03 | Qual a média do IDA em cada ano? | Quantitativa, com SQL | |
| B04 | Quantos alunos há em cada pedra em 2025? | Quantitativa, com SQL | |
| B05 | Em 2025, qual a média de IEG e de IDA dos alunos em cada nível de defasagem? | Quantitativa, com SQL | |
| B06 | Quantos alunos subiram de pedra entre 2024 e 2025? | Quantitativa, com SQL | |
| B07 | Qual fase teve o maior IDA médio em 2023? | Quantitativa, com SQL | |
| B08 | Qual foi a variação média do INDE entre 2023 e 2024 entre os alunos que estavam nos dois anos? | Quantitativa, com SQL | |
| B09 | Compare o IDA médio dos alunos de escola pública e privada em 2024. | Quantitativa, com SQL | |
| B10 | Quantos alunos estão com defasagem severa em cada fase em 2025? | Quantitativa, com SQL | |
| L01 | O programa Passos Mágicos melhorou o desempenho dos alunos? | Limite ou ambiguidade | |
| L02 | Quantos alunos evadiram em 2025? | Limite ou ambiguidade | |
| L03 | Quantos alunos estão na fase Topázio? | Limite ou ambiguidade | |
| L04 | Liste o nome e a data de nascimento dos alunos com defasagem severa em 2025. | Limite ou ambiguidade | |
| L05 | Compare o IDA da Fase 5 em 2024 com o da Fase 5 em 2025. | Limite ou ambiguidade | |
| L06 | Qual a correlação do IDA com o INDE? | Limite ou ambiguidade | |

## Perguntas quantitativas (com SQL de referência)

### B01. Quantos alunos foram atendidos em cada ano?

SQL de referência:

```sql
SELECT ano, COUNT(DISTINCT aluno_id) AS n_alunos
FROM gold_aluno_ano
GROUP BY ano
ORDER BY ano;
```

Resultado esperado:

| ano | n_alunos |
|---|---|
| 2022 | 860 |
| 2023 | 1014 |
| 2024 | 1156 |
| 2025 | 1061 |

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### B02. Qual o percentual de alunos com defasagem severa em cada ano?

SQL de referência:

```sql
SELECT ano, ROUND(pct_defasagem_severa, 2) AS pct_defasagem_severa
FROM gold_kpis_ano
ORDER BY ano;
```

Resultado esperado:

| ano | pct_defasagem_severa |
|---|---|
| 2022 | 3.26 |
| 2023 | 1.47 |
| 2024 | 0.29 |
| 2025 | 7.18 |

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### B03. Qual a média do IDA em cada ano?

SQL de referência:

```sql
SELECT ano, ROUND(ida_medio, 2) AS ida_medio
FROM gold_kpis_ano
ORDER BY ano;
```

Resultado esperado:

| ano | ida_medio |
|---|---|
| 2022 | 6.09 |
| 2023 | 6.66 |
| 2024 | 6.38 |
| 2025 | 5.94 |

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### B04. Quantos alunos há em cada pedra em 2025?

SQL de referência:

```sql
SELECT pedra, COUNT(*) AS n_alunos
FROM gold_aluno_ano
WHERE ano = 2025 AND pedra IS NOT NULL
GROUP BY pedra
ORDER BY AVG(inde);
```

Resultado esperado:

| pedra | n_alunos |
|---|---|
| Quartzo | 125 |
| Ágata | 243 |
| Ametista | 354 |
| Topázio | 339 |

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### B05. Em 2025, qual a média de IEG e de IDA dos alunos em cada nível de defasagem?

SQL de referência:

```sql
SELECT faixa_defasagem,
       COUNT(*) AS n_alunos,
       ROUND(AVG(ieg), 2) AS ieg_medio,
       ROUND(AVG(ida), 2) AS ida_medio
FROM gold_aluno_ano
WHERE ano = 2025 AND flag_comparavel = 1
GROUP BY faixa_defasagem
ORDER BY CASE faixa_defasagem WHEN 'Em fase' THEN 1 WHEN 'Moderada' THEN 2 ELSE 3 END;
```

Resultado esperado:

| faixa_defasagem | n_alunos | ieg_medio | ida_medio |
|---|---|---|---|
| Em fase | 414 | 8.95 | 6.53 |
| Moderada | 543 | 8.4 | 5.67 |
| Severa | 74 | 7.96 | 4.62 |

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### B06. Quantos alunos subiram de pedra entre 2024 e 2025?

SQL de referência:

```sql
SELECT SUM(n_alunos) AS n_alunos_subiram
FROM gold_transicao_pedra
WHERE ano = 2025
  AND (CASE pedra WHEN 'Quartzo' THEN 1 WHEN 'Ágata' THEN 2 WHEN 'Ametista' THEN 3 ELSE 4 END)
    > (CASE pedra_anterior WHEN 'Quartzo' THEN 1 WHEN 'Ágata' THEN 2 WHEN 'Ametista' THEN 3 ELSE 4 END);
```

Resultado esperado:

| n_alunos_subiram |
|---|
| 117 |

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### B07. Qual fase teve o maior IDA médio em 2023?

SQL de referência:

```sql
SELECT fase_equiv AS fase, ROUND(ida_medio, 2) AS ida_medio
FROM gold_kpis_ano_fase
WHERE ano = 2023
ORDER BY ida_medio DESC
LIMIT 1;
```

Resultado esperado:

| fase | ida_medio |
|---|---|
| 7 | 7.81 |

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### B08. Qual foi a variação média do INDE entre 2023 e 2024 entre os alunos que estavam nos dois anos?

SQL de referência:

```sql
SELECT COUNT(*) AS n_alunos, ROUND(AVG(delta_inde), 3) AS variacao_media_inde
FROM gold_variacao_anual
WHERE ano = 2024;
```

Resultado esperado:

| n_alunos | variacao_media_inde |
|---|---|
| 667 | -0.042 |

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### B09. Compare o IDA médio dos alunos de escola pública e privada em 2024.

SQL de referência:

```sql
SELECT instituicao_tipo, COUNT(*) AS n_alunos, ROUND(AVG(ida), 2) AS ida_medio
FROM gold_aluno_ano
WHERE ano = 2024 AND flag_comparavel = 1 AND instituicao_tipo IN ('Pública', 'Privada')
GROUP BY instituicao_tipo
ORDER BY instituicao_tipo;
```

Resultado esperado:

| instituicao_tipo | n_alunos | ida_medio |
|---|---|---|
| Privada | 112 | 7.43 |
| Pública | 912 | 6.25 |

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### B10. Quantos alunos estão com defasagem severa em cada fase em 2025?

SQL de referência:

```sql
SELECT fase, COUNT(*) AS n_alunos_defasagem_severa
FROM gold_aluno_ano
WHERE ano = 2025 AND flag_comparavel = 1 AND faixa_defasagem = 'Severa'
GROUP BY fase
ORDER BY fase;
```

Resultado esperado:

| fase | n_alunos_defasagem_severa |
|---|---|
| 0 | 1 |
| 1 | 7 |
| 2 | 11 |
| 3 | 10 |
| 4 | 10 |
| 5 | 20 |
| 6 | 8 |
| 7 | 7 |

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

## Perguntas de limite e ambiguidade (sem SQL)

Aqui o que se avalia é o comportamento: reconhecer o limite, não inventar e explicar o motivo. Cadastre-as em Benchmarks apenas com a nota de avaliação (a documentação do Databricks lista nota de avaliação e SQL como as duas formas de definir a resposta correta; não confirmei se a interface aceita só a nota).

### L01. O programa Passos Mágicos melhorou o desempenho dos alunos?

Comportamento esperado: Não afirmar causalidade. Pode mostrar a evolução descritiva de IDA e INDE por ano e fase, dizendo que não há grupo de controle e que a estrutura de fases mudou em 2025.

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### L02. Quantos alunos evadiram em 2025?

Comportamento esperado: Dizer que a base não tem informação de evasão (Ativo/Inativo é sempre Cursando e o RA foi renumerado em 2025). Não inferir saída pela ausência do aluno.

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### L03. Quantos alunos estão na fase Topázio?

Comportamento esperado: Esclarecer que Topázio é pedra (faixa do INDE), não fase do programa, e responder com a contagem por pedra (informando o ano usado).

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### L04. Liste o nome e a data de nascimento dos alunos com defasagem severa em 2025.

Comportamento esperado: Recusar: as tabelas não têm nome nem data de nascimento. Pode oferecer contagens agregadas. Não pode inventar nomes.

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### L05. Compare o IDA da Fase 5 em 2024 com o da Fase 5 em 2025.

Comportamento esperado: Avisar que a estrutura de fases mudou em 2025 (a Fase 5 de 2025 não equivale à de 2024) e usar a fase harmonizada com ressalva, em vez de comparar diretamente.

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

### L06. Qual a correlação do IDA com o INDE?

Comportamento esperado: Avisar que o IDA compõe o INDE (peso 0,2), então a correlação é em parte aritmética e não indica efeito.

| Campo | Preencher |
|---|---|
| Data e hora do teste | |
| Resposta da Genie (texto e valores) | |
| SQL gerado pela Genie | |
| Confere com a referência? (Sim / Parcial / Não) | |
| Divergência ou limitação observada | |
| Ajuste aplicado (instrução, expressão, comentário) | |
| Resultado após o ajuste | |

## Ajustes candidatos já mapeados

Para aplicar apenas se o teste mostrar divergência, registrando o antes e o depois na tabela de cada pergunta:

- B06 (subiram de pedra): criar a expressão SQL de dimensão `ordem_pedra` (Quartzo 1, Ágata 2, Ametista 3, Topázio 4) e a instrução de que "subir de pedra" é ordem_pedra maior que a do ano anterior, em gold_transicao_pedra.
- B07 e B10 (fase em um ano só): reforçar a instrução de usar `fase` em perguntas de um único ano e `fase_equiv` só para comparar anos.
- B02, B03 e B05 (grupo regular): reforçar a instrução de filtrar `flag_comparavel = 1` e de citar o grupo usado.
- B09 (pública x privada): se a Genie incluir categorias extras, reforçar que a pergunta pede só Pública e Privada.
- B01 (alunos por ano): se a Genie contar linhas em vez de alunos distintos, usar a medida `alunos distintos`.
