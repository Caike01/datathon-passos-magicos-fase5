-- =====================================================================================
-- Perguntas de BENCHMARK / VALIDAÇÃO da Genie (Req. 3) com SQL de referência.
-- Cada pergunta é feita à Genie em linguagem natural; o SQL abaixo NÃO é mostrado a ela
-- (não fica em Instructions). O resultado esperado é calculado em src/gerar_genie.py e
-- conferido contra pandas. No Databricks, cadastre cada bloco em Benchmarks > Add benchmark
-- (pergunta + "SQL Answer") e rode "Run benchmarks".
-- As perguntas L01 a L05 (limites) não têm SQL: ver docs na validacao_genie.md.
-- =====================================================================================

-- @id: B01
-- @pergunta: Quantos alunos foram atendidos em cada ano?
SELECT ano, COUNT(DISTINCT aluno_id) AS n_alunos
FROM gold_aluno_ano
GROUP BY ano
ORDER BY ano;

-- @id: B02
-- @pergunta: Qual o percentual de alunos com defasagem severa em cada ano?
SELECT ano, ROUND(pct_defasagem_severa, 2) AS pct_defasagem_severa
FROM gold_kpis_ano
ORDER BY ano;

-- @id: B03
-- @pergunta: Qual a média do IDA em cada ano?
SELECT ano, ROUND(ida_medio, 2) AS ida_medio
FROM gold_kpis_ano
ORDER BY ano;

-- @id: B04
-- @pergunta: Quantos alunos há em cada pedra em 2025?
SELECT pedra, COUNT(*) AS n_alunos
FROM gold_aluno_ano
WHERE ano = 2025 AND pedra IS NOT NULL
GROUP BY pedra
ORDER BY AVG(inde);

-- @id: B05
-- @pergunta: Em 2025, qual a média de IEG e de IDA dos alunos em cada nível de defasagem?
SELECT faixa_defasagem,
       COUNT(*) AS n_alunos,
       ROUND(AVG(ieg), 2) AS ieg_medio,
       ROUND(AVG(ida), 2) AS ida_medio
FROM gold_aluno_ano
WHERE ano = 2025 AND flag_comparavel = 1
GROUP BY faixa_defasagem
ORDER BY CASE faixa_defasagem WHEN 'Em fase' THEN 1 WHEN 'Moderada' THEN 2 ELSE 3 END;

-- @id: B06
-- @pergunta: Quantos alunos subiram de pedra entre 2024 e 2025?
SELECT SUM(n_alunos) AS n_alunos_subiram
FROM gold_transicao_pedra
WHERE ano = 2025
  AND (CASE pedra WHEN 'Quartzo' THEN 1 WHEN 'Ágata' THEN 2 WHEN 'Ametista' THEN 3 ELSE 4 END)
    > (CASE pedra_anterior WHEN 'Quartzo' THEN 1 WHEN 'Ágata' THEN 2 WHEN 'Ametista' THEN 3 ELSE 4 END);

-- @id: B07
-- @pergunta: Qual fase teve o maior IDA médio em 2023?
SELECT fase_equiv AS fase, ROUND(ida_medio, 2) AS ida_medio
FROM gold_kpis_ano_fase
WHERE ano = 2023
ORDER BY ida_medio DESC
LIMIT 1;

-- @id: B08
-- @pergunta: Qual foi a variação média do INDE entre 2023 e 2024 entre os alunos que estavam nos dois anos?
SELECT COUNT(*) AS n_alunos, ROUND(AVG(delta_inde), 3) AS variacao_media_inde
FROM gold_variacao_anual
WHERE ano = 2024;

-- @id: B09
-- @pergunta: Compare o IDA médio dos alunos de escola pública e privada em 2024.
SELECT instituicao_tipo, COUNT(*) AS n_alunos, ROUND(AVG(ida), 2) AS ida_medio
FROM gold_aluno_ano
WHERE ano = 2024 AND flag_comparavel = 1 AND instituicao_tipo IN ('Pública', 'Privada')
GROUP BY instituicao_tipo
ORDER BY instituicao_tipo;

-- @id: B10
-- @pergunta: Quantos alunos estão com defasagem severa em cada fase em 2025?
SELECT fase, COUNT(*) AS n_alunos_defasagem_severa
FROM gold_aluno_ano
WHERE ano = 2025 AND flag_comparavel = 1 AND faixa_defasagem = 'Severa'
GROUP BY fase
ORDER BY fase;
