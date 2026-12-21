-- =====================================================================================
-- Datasets SQL da página 4 do dashboard AI/BI ("Percepção, Psicossocial e Risco").
-- Cada consulta é um dataset do dashboard; todos trazem ano, genero e instituicao_tipo
-- para que os filtros globais (Gênero, Ano, Tipo de Instituição) se apliquem a todos.
-- Os limiares são os mesmos de src/analise.py (Q4, Q5, Q6, Q7 e Q9).
-- Depende das views criadas por sql/03_gold.sql (esquema workspace.passos_magicos).
-- As páginas 1 a 3 usam datasets locais (metric views) sobre gold_aluno_ano,
-- gold_variacao_anual e gold_transicao_pedra, descritos em docs/dashboard.md.
-- =====================================================================================

-- D1 iaa_vs_ida (Q4): autoavaliação comparada ao desempenho, sem IAA = 0
SELECT ano, genero, instituicao_tipo,
       CASE WHEN iaa - ida < -2 THEN '1. Subestima (IAA mais de 2 pontos abaixo do IDA)'
            WHEN iaa - ida <= 2 THEN '2. Alinhada (diferença de até 2 pontos)'
            ELSE '3. Superestima (IAA mais de 2 pontos acima do IDA)' END AS faixa_iaa_ida
FROM workspace.passos_magicos.gold_aluno_ano
WHERE flag_comparavel = 1 AND iaa > 0 AND ida IS NOT NULL;

-- D2 ipp_defasagem (Q6): IPP por nível de defasagem (existe de 2023 em diante)
SELECT ano, genero, instituicao_tipo,
       CASE faixa_defasagem WHEN 'Em fase' THEN '1. Em fase' WHEN 'Moderada' THEN '2. Moderada' ELSE '3. Severa' END AS nivel_defasagem,
       ipp
FROM workspace.passos_magicos.gold_aluno_ano
WHERE flag_comparavel = 1 AND ipp IS NOT NULL;

-- D3 ips_variacao (Q5): variação do IPS e variação de IDA e IEG entre anos consecutivos
WITH t AS (
  SELECT aluno_id, ano, genero, instituicao_tipo, flag_comparavel, ips, ida, ieg,
         LAG(ips) OVER w AS ips_ant, LAG(ida) OVER w AS ida_ant, LAG(ieg) OVER w AS ieg_ant,
         LAG(ano) OVER w AS ano_ant, LAG(flag_comparavel) OVER w AS comp_ant
  FROM workspace.passos_magicos.gold_aluno_ano
  WINDOW w AS (PARTITION BY aluno_id ORDER BY ano))
SELECT ano, genero, instituicao_tipo,
       CASE WHEN ips - ips_ant <= -1 THEN '1. IPS caiu 1 ponto ou mais'
            WHEN ips - ips_ant < 1 THEN '2. IPS estável'
            ELSE '3. IPS subiu 1 ponto ou mais' END AS variacao_ips,
       ida - ida_ant AS delta_ida, ieg - ieg_ant AS delta_ieg
FROM t
WHERE ano_ant = ano - 1 AND flag_comparavel = 1 AND comp_ant = 1 AND ips IS NOT NULL AND ips_ant IS NOT NULL;

-- D4 ipv_ponto_de_virada (Q7): corte de IPV de 8,35 (inferido do rótulo "Atingiu PV" de 2022)
SELECT ano, genero, instituicao_tipo,
       CASE WHEN ipv >= 8.35 THEN '2. IPV de 8,35 ou mais' ELSE '1. IPV abaixo de 8,35' END AS faixa_ipv,
       CASE WHEN ipv >= 8.35 THEN 1 ELSE 0 END AS acima_do_corte,
       ida, ieg, ipp, ips, iaa
FROM workspace.passos_magicos.gold_aluno_ano
WHERE flag_comparavel = 1 AND ipv IS NOT NULL;

-- D5 risco (Q9): regra de prioridade (4 sinais no ano) e desfecho "passa a Quartzo no ano seguinte"
WITH b AS (
  SELECT aluno_id, ano, genero, instituicao_tipo, flag_comparavel, pedra, inde, ieg, ida, ipv, ips, ian, idade,
         LEAD(ano) OVER w AS ano_seg, LEAD(pedra) OVER w AS pedra_seg, LEAD(flag_comparavel) OVER w AS comp_seg
  FROM workspace.passos_magicos.gold_aluno_ano
  WINDOW w AS (PARTITION BY aluno_id ORDER BY ano)),
c AS (
  SELECT *,
         (CASE WHEN inde <= 7 THEN 1 ELSE 0 END + CASE WHEN ieg < 7.5 THEN 1 ELSE 0 END
          + CASE WHEN ida < 5.5 THEN 1 ELSE 0 END + CASE WHEN ipv < 7 THEN 1 ELSE 0 END) AS bandeiras
  FROM b
  WHERE flag_comparavel = 1 AND pedra IS NOT NULL AND pedra <> 'Quartzo'
    AND inde IS NOT NULL AND ieg IS NOT NULL AND ida IS NOT NULL AND ipv IS NOT NULL
    AND ips IS NOT NULL AND ian IS NOT NULL AND idade IS NOT NULL)
SELECT ano, genero, instituicao_tipo,
       CASE WHEN bandeiras >= 3 THEN '3. Alta' WHEN bandeiras = 2 THEN '2. Média' ELSE '1. Baixa' END AS faixa_prioridade,
       CASE WHEN ano_seg = ano + 1 AND comp_seg = 1 AND pedra_seg IS NOT NULL
            THEN CASE WHEN pedra_seg = 'Quartzo' THEN 1 ELSE 0 END END AS virou_quartzo
FROM c;
