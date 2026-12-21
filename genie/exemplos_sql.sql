-- =====================================================================================
-- Consultas SQL de EXEMPLO para a Genie (aba Instructions > SQL queries).
-- Ensinam padrões de resposta. NÃO são os SQLs de benchmark (genie/benchmarks.sql):
-- a validação (Req. 3) não pode usar a mesma consulta que a Genie recebeu como exemplo.
-- Formato: cada bloco começa com "-- @id" e "-- @pergunta"; "-- @param: nome=valor" define
-- o valor usado nos testes locais. Parâmetros no Databricks: :nome (tipo Integer para ano).
-- =====================================================================================

-- @id: EX01
-- @pergunta: Como está a distribuição de alunos por nível de defasagem em um ano?
-- @param: ano=2025
SELECT faixa_defasagem,
       COUNT(*) AS n_alunos,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_alunos
FROM gold_aluno_ano
WHERE ano = :ano AND flag_comparavel = 1
GROUP BY faixa_defasagem
ORDER BY CASE faixa_defasagem WHEN 'Em fase' THEN 1 WHEN 'Moderada' THEN 2 ELSE 3 END;

-- @id: EX02
-- @pergunta: Como se comportam engajamento, desempenho e psicossocial em cada pedra em um ano?
-- @param: ano=2024
SELECT pedra,
       COUNT(*) AS n_alunos,
       ROUND(AVG(inde), 2) AS inde_medio,
       ROUND(AVG(ieg), 2)  AS ieg_medio,
       ROUND(AVG(ida), 2)  AS ida_medio,
       ROUND(AVG(ips), 2)  AS ips_medio,
       ROUND(AVG(ipv), 2)  AS ipv_medio
FROM gold_aluno_ano
WHERE ano = :ano AND flag_comparavel = 1 AND pedra IS NOT NULL
GROUP BY pedra
ORDER BY AVG(inde);

-- @id: EX03
-- @pergunta: Como evoluiu o INDE médio por fase ao longo dos anos?
SELECT fase_equiv AS fase_comparavel, ano, n_alunos, ROUND(inde_medio, 2) AS inde_medio
FROM gold_kpis_ano_fase
ORDER BY fase_equiv, ano;

-- @id: EX04
-- @pergunta: O engajamento é maior entre quem tem melhor desempenho acadêmico?
-- @param: ano=2024
SELECT CASE WHEN ida < 5 THEN '1. IDA abaixo de 5'
            WHEN ida < 7 THEN '2. IDA de 5 a 7'
            WHEN ida < 9 THEN '3. IDA de 7 a 9'
            ELSE '4. IDA de 9 a 10' END AS faixa_ida,
       COUNT(*) AS n_alunos,
       ROUND(AVG(ieg), 2) AS ieg_medio,
       ROUND(AVG(ipv), 2) AS ipv_medio
FROM gold_aluno_ano
WHERE ano = :ano AND flag_comparavel = 1 AND ida IS NOT NULL AND ieg IS NOT NULL
GROUP BY 1
ORDER BY 1;

-- @id: EX05
-- @pergunta: Quantos alunos aparecem pela primeira vez na base em cada ano?
SELECT ano,
       COUNT(*) AS n_alunos,
       SUM(CASE WHEN vinculo_tipo IN ('novo', 'novo_sem_historico', 'novo_sem_match', 'ambiguo') THEN 1 ELSE 0 END) AS n_primeira_aparicao
FROM gold_aluno_ano
WHERE ano >= 2023
GROUP BY ano
ORDER BY ano;

-- @id: EX06
-- @pergunta: Como variou o desempenho (IDA) e o engajamento (IEG) dos mesmos alunos de um ano para o outro, por fase?
-- @param: ano=2024
SELECT fase_equiv AS fase_comparavel,
       COUNT(*) AS n_alunos,
       ROUND(AVG(delta_ida), 2) AS variacao_media_ida,
       ROUND(AVG(delta_ieg), 2) AS variacao_media_ieg
FROM gold_variacao_anual
WHERE ano = :ano
GROUP BY fase_equiv
ORDER BY fase_equiv;

-- @id: EX07
-- @pergunta: Existe diferença de defasagem severa entre meninas e meninos por ano?
SELECT ano, genero,
       COUNT(*) AS n_alunos,
       ROUND(100.0 * SUM(CASE WHEN faixa_defasagem = 'Severa' THEN 1 ELSE 0 END) / COUNT(*), 2) AS pct_defasagem_severa
FROM gold_aluno_ano
WHERE flag_comparavel = 1 AND genero IS NOT NULL
GROUP BY ano, genero
ORDER BY ano, genero;
