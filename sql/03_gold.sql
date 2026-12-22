-- =====================================================================================
-- Passos Mágicos / Datathon Fase 5 - CAMADA OURO (views analíticas)
-- Entrada : tabela silver_aluno_ano (1 linha por aluno-ano; gerada por src/pede_prep.py)
-- Modelo  : fato aluno-ano (gold_aluno_ano) + dimensão do aluno (gold_dim_aluno) + de/para do RA de 2025
--           (gold_de_para_ra_2025), derivados da prata; nenhuma tabela extra precisa ser carregada.
-- Execução: Databricks (Spark SQL). Escrito em SQL portável para também rodar em sqlite3 (tests/).
-- Regras  : indicadores > 10 são truncados em 10 AQUI (a prata preserva o valor bruto);
--           comparações entre fases/anos usam apenas grupo_fase = 'Regular' (Casa Mágica,
--           Universitário e Formado entram nas contagens, mas não nas médias por fase).
-- =====================================================================================
USE CATALOG workspace;
CREATE SCHEMA IF NOT EXISTS passos_magicos;
USE SCHEMA passos_magicos;

-- 1) Fato aluno-ano, limpo e pronto para o dashboard e para o Genie -------------------
CREATE OR REPLACE VIEW gold_aluno_ano AS
SELECT
  ano,
  aluno_id,
  vinculo_tipo,
  vinculo_conf,
  CAST(fase_num AS INT)            AS fase,
  CAST(fase_equiv_2022_24 AS INT)  AS fase_equiv,
  estrutura_fases,
  grupo_fase,
  CASE WHEN grupo_fase = 'Regular' THEN 1 ELSE 0 END AS flag_comparavel,
  CAST(defasagem AS INT)           AS defasagem,
  faixa_defasagem,
  genero,
  CAST(idade AS INT)               AS idade,
  CAST(ano_ingresso AS INT)        AS ano_ingresso,
  instituicao_tipo,
  instituicao_detalhe,
  CASE WHEN ian > 10 THEN 10 ELSE ian END AS ian,
  CASE WHEN ida > 10 THEN 10 ELSE ida END AS ida,
  CASE WHEN ieg > 10 THEN 10 ELSE ieg END AS ieg,
  CASE WHEN iaa > 10 THEN 10 ELSE iaa END AS iaa,
  CASE WHEN ips > 10 THEN 10 ELSE ips END AS ips,
  CASE WHEN ipp > 10 THEN 10 ELSE ipp END AS ipp,
  CASE WHEN ipv > 10 THEN 10 ELSE ipv END AS ipv,
  inde,
  pedra,
  mat, por, ing,
  flag_ind_acima_10, flag_zero_ida, flag_zero_ieg, flag_zero_iaa, flag_sem_indicadores,
  flag_fase_inconsistente, flag_outlier_defasagem, flag_placeholder_incluir, flag_possivel_duplicata
FROM silver_aluno_ano;

-- 2) KPIs por ano e fase (apenas grupo regular) -------------------------------------
CREATE OR REPLACE VIEW gold_kpis_ano_fase AS
SELECT
  ano,
  fase_equiv,
  COUNT(*)  AS n_alunos,
  AVG(ian)  AS ian_medio,
  AVG(ida)  AS ida_medio,
  AVG(ieg)  AS ieg_medio,
  AVG(iaa)  AS iaa_medio,
  AVG(ips)  AS ips_medio,
  AVG(ipp)  AS ipp_medio,
  AVG(ipv)  AS ipv_medio,
  AVG(inde) AS inde_medio,
  100.0 * SUM(CASE WHEN faixa_defasagem = 'Em fase'  THEN 1 ELSE 0 END) / COUNT(*) AS pct_em_fase,
  100.0 * SUM(CASE WHEN faixa_defasagem = 'Severa'   THEN 1 ELSE 0 END) / COUNT(*) AS pct_defasagem_severa
FROM gold_aluno_ano
WHERE flag_comparavel = 1
GROUP BY ano, fase_equiv;

-- 3) Distribuição de defasagem por ano e fase (Q1 / IAN) ----------------------------
CREATE OR REPLACE VIEW gold_defasagem_ano_fase AS
SELECT
  ano,
  fase_equiv,
  faixa_defasagem,
  COUNT(*) AS n_alunos,
  100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY ano, fase_equiv) AS pct_na_fase
FROM gold_aluno_ano
WHERE flag_comparavel = 1
GROUP BY ano, fase_equiv, faixa_defasagem;

-- 4) KPIs por ano, visão geral para o topo do dashboard -----------------------------
CREATE OR REPLACE VIEW gold_kpis_ano AS
SELECT
  ano,
  COUNT(*)                                       AS n_registros,
  SUM(flag_comparavel)                           AS n_regulares,
  AVG(CASE WHEN flag_comparavel = 1 THEN inde END) AS inde_medio,
  AVG(CASE WHEN flag_comparavel = 1 THEN ida  END) AS ida_medio,
  AVG(CASE WHEN flag_comparavel = 1 THEN ieg  END) AS ieg_medio,
  AVG(CASE WHEN flag_comparavel = 1 THEN ipv  END) AS ipv_medio,
  100.0 * SUM(CASE WHEN flag_comparavel = 1 AND faixa_defasagem = 'Severa' THEN 1 ELSE 0 END)
        / SUM(flag_comparavel)                   AS pct_defasagem_severa,
  100.0 * SUM(CASE WHEN pedra = 'Topázio'  THEN 1 ELSE 0 END) / SUM(CASE WHEN pedra IS NOT NULL THEN 1 ELSE 0 END) AS pct_topazio,
  100.0 * SUM(CASE WHEN pedra = 'Quartzo'  THEN 1 ELSE 0 END) / SUM(CASE WHEN pedra IS NOT NULL THEN 1 ELSE 0 END) AS pct_quartzo
FROM gold_aluno_ano
GROUP BY ano;

-- 5) Trajetória: valores do ano anterior do mesmo aluno -------------------------------
CREATE OR REPLACE VIEW gold_trajetoria AS
SELECT
  ano, aluno_id, fase_equiv, grupo_fase, defasagem, ida, ieg, ipv, inde, pedra,
  LAG(ano)       OVER w AS ano_anterior,
  LAG(inde)      OVER w AS inde_anterior,
  LAG(ida)       OVER w AS ida_anterior,
  LAG(ieg)       OVER w AS ieg_anterior,
  LAG(ipv)       OVER w AS ipv_anterior,
  LAG(pedra)     OVER w AS pedra_anterior,
  LAG(defasagem) OVER w AS defasagem_anterior
FROM gold_aluno_ano
WINDOW w AS (PARTITION BY aluno_id ORDER BY ano);

-- 6) Variação ano a ano (só anos consecutivos, grupo regular no ano corrente) -------
CREATE OR REPLACE VIEW gold_variacao_anual AS
SELECT
  ano, aluno_id, fase_equiv,
  inde, inde_anterior, inde - inde_anterior AS delta_inde,
  ida - ida_anterior AS delta_ida,
  ieg - ieg_anterior AS delta_ieg,
  ipv - ipv_anterior AS delta_ipv,
  defasagem - defasagem_anterior AS delta_defasagem,
  pedra_anterior, pedra
FROM gold_trajetoria
WHERE ano_anterior = ano - 1
  AND grupo_fase = 'Regular';

-- 7) Matriz de transição entre pedras (ano anterior -> ano) -------------------------
CREATE OR REPLACE VIEW gold_transicao_pedra AS
SELECT
  ano, pedra_anterior, pedra, COUNT(*) AS n_alunos
FROM gold_variacao_anual
WHERE pedra_anterior IS NOT NULL AND pedra IS NOT NULL
GROUP BY ano, pedra_anterior, pedra;

-- 8) Dimensão do aluno: 1 linha por aluno (modelo em estrela, proposta do grupo) -----
CREATE OR REPLACE VIEW gold_dim_aluno AS
WITH u AS (
  SELECT aluno_id, ano, ra_origem, genero, ano_nasc, ano_ingresso, grupo_fase, vinculo_tipo, vinculo_conf,
         ROW_NUMBER() OVER (PARTITION BY aluno_id ORDER BY ano DESC) AS rn
  FROM silver_aluno_ano
)
SELECT
  aluno_id,
  MAX(CASE WHEN rn = 1 THEN genero END)            AS genero,
  MAX(CASE WHEN rn = 1 THEN ano_nasc END)          AS ano_nasc,
  MIN(ano_ingresso)                                AS ano_ingresso,
  MIN(ano)                                         AS primeiro_ano,
  MAX(ano)                                         AS ultimo_ano,
  COUNT(*)                                         AS anos_na_base,
  MAX(CASE WHEN rn = 1 THEN grupo_fase END)        AS grupo_fase_ultimo_ano,
  MAX(CASE WHEN ano <= 2024 THEN ra_origem END)    AS ra_2022_2024,
  MAX(CASE WHEN ano = 2025 THEN ra_origem END)     AS ra_2025,
  MAX(CASE WHEN ano = 2025 THEN vinculo_tipo END)  AS vinculo_2025_metodo,
  MAX(CASE WHEN ano = 2025 THEN vinculo_conf END)  AS vinculo_2025_confianca
FROM u
GROUP BY aluno_id;

-- 9) De/para do RA de 2025 (o RA foi renumerado em 2025) ----------------------------
CREATE OR REPLACE VIEW gold_de_para_ra_2025 AS
SELECT
  s.ra_origem     AS ra_2025,
  s.aluno_id,
  l.ra_2022_2024,
  s.vinculo_tipo  AS metodo_vinculo,
  s.vinculo_conf  AS confianca
FROM silver_aluno_ano s
LEFT JOIN (SELECT aluno_id, MAX(ra_origem) AS ra_2022_2024 FROM silver_aluno_ano WHERE ano <= 2024 GROUP BY aluno_id) l
  ON l.aluno_id = s.aluno_id
WHERE s.ano = 2025;
