"""Teste local da camada ouro: executa sql/03_gold.sql em sqlite3 (biblioteca padrão) sobre a prata
e compara cada view com um cálculo independente em pandas.

Uso:  python tests/test_gold_sqlite.py      (rode antes: python src/pede_prep.py)
Limite: valida a lógica e a sintaxe portável; não substitui a execução no Databricks (Spark SQL).
"""
import sys

import numpy as np
import pandas as pd

from sqlite_env import ROOT, build

con, silver = build()

q = lambda s: pd.read_sql_query(s, con)
falhas = []


def check(nome, ok, detalhe=""):
    print(("PASS " if ok else "FAIL ") + nome + (f"  [{detalhe}]" if detalhe else ""))
    if not ok:
        falhas.append(nome)


# T1 - a ouro preserva todas as linhas da prata
check("T1 linhas gold_aluno_ano == prata", q("select count(*) n from gold_aluno_ano").n[0] == len(silver),
      f"{len(silver)} linhas")

# T2 - nenhum indicador acima de 10 na ouro; prata tinha
g = q("select max(ian) a, max(ida) b, max(ieg) c, max(iaa) d, max(ips) e, max(ipp) f, max(ipv) g from gold_aluno_ano").iloc[0]
check("T2 indicadores truncados em 10 na ouro", g.max() <= 10, f"máx ouro={g.max():.3f}; máx prata={silver[['ian','ida','ieg','iaa','ips','ipp','ipv']].max().max():.3f}")

# T3 - médias por ano e fase (grupo regular), com truncamento, contra pandas
reg = silver[silver.grupo_fase == "Regular"].copy()
for c in ["ian", "ida", "ieg", "iaa", "ips", "ipp", "ipv"]:
    reg[c] = reg[c].clip(upper=10)
esp = reg.groupby(["ano", "fase_equiv_2022_24"]).agg(n=("aluno_id", "size"), ida=("ida", "mean"), ieg=("ieg", "mean"),
                                                      ipv=("ipv", "mean"), inde=("inde", "mean")).reset_index()
obs = q("select ano, fase_equiv fase, n_alunos n, ida_medio ida, ieg_medio ieg, ipv_medio ipv, inde_medio inde from gold_kpis_ano_fase")
mm = esp.merge(obs, left_on=["ano", "fase_equiv_2022_24"], right_on=["ano", "fase"], suffixes=("_e", "_o"))
ok = len(mm) == len(esp) == len(obs) and (mm.n_e == mm.n_o).all() and all(
    np.allclose(mm[f"{c}_e"], mm[f"{c}_o"], equal_nan=True, atol=1e-9) for c in ["ida", "ieg", "ipv", "inde"])
check("T3 gold_kpis_ano_fase == pandas (n e médias)", ok, f"{len(obs)} combinações ano x fase")

# T4 - distribuição de defasagem; percentuais somam 100 por ano x fase
esp = reg.groupby(["ano", "fase_equiv_2022_24", "faixa_defasagem"]).size().rename("n").reset_index()
obs = q("select ano, fase_equiv fase, faixa_defasagem, n_alunos n, pct_na_fase from gold_defasagem_ano_fase")
mm = esp.merge(obs, left_on=["ano", "fase_equiv_2022_24", "faixa_defasagem"], right_on=["ano", "fase", "faixa_defasagem"], suffixes=("_e", "_o"))
soma = obs.groupby(["ano", "fase"]).pct_na_fase.sum()
check("T4 gold_defasagem_ano_fase == pandas", len(mm) == len(esp) == len(obs) and (mm.n_e == mm.n_o).all())
check("T4b percentuais somam 100 por ano x fase", np.allclose(soma, 100.0), f"{len(soma)} grupos")

# T5 - variação anual: só anos consecutivos, grupo regular, contra pandas
s = silver.sort_values(["aluno_id", "ano"]).copy()
s["inde_ant"] = s.groupby("aluno_id").inde.shift(1)
s["ano_ant"] = s.groupby("aluno_id").ano.shift(1)
s = s[(s.ano_ant == s.ano - 1) & (s.grupo_fase == "Regular")]
s["delta"] = s.inde - s.inde_ant
esp = s.groupby("ano").agg(n=("aluno_id", "size"), delta=("delta", "mean")).reset_index()
obs = q("select ano, count(*) n, avg(delta_inde) delta from gold_variacao_anual group by ano")
mm = esp.merge(obs, on="ano", suffixes=("_e", "_o"))
check("T5 gold_variacao_anual == pandas (n e delta médio de INDE)",
      len(mm) == len(esp) == len(obs) and (mm.n_e == mm.n_o).all() and np.allclose(mm.delta_e, mm.delta_o, equal_nan=True))

# T6 - matriz de transição soma o mesmo total que a variação anual com pedra nos dois anos
tot = q("select sum(n_alunos) n from gold_transicao_pedra").n[0]
p = silver.sort_values(["aluno_id", "ano"]).copy()
p["ped_ant"] = p.groupby("aluno_id").pedra.shift(1)
p["ano_ant"] = p.groupby("aluno_id").ano.shift(1)
p = p[(p.ano_ant == p.ano - 1) & (p.grupo_fase == "Regular") & p.pedra.notna() & p.ped_ant.notna()]
check("T6 gold_transicao_pedra total == pandas", tot == len(p), f"{tot} transições")

# T7 - views de KPI geral existem e têm 4 anos
k = q("select * from gold_kpis_ano")
check("T7 gold_kpis_ano tem 4 anos", sorted(k.ano.tolist()) == [2022, 2023, 2024, 2025])
print(k.round(2).to_string(index=False))

# T8 - dimensão do aluno: 1 linha por aluno distinto, sem perder anos
d = q("select * from gold_dim_aluno")
check("T8 gold_dim_aluno: 1 linha por aluno e anos somam a prata",
      len(d) == silver.aluno_id.nunique() and d.aluno_id.is_unique and d.anos_na_base.sum() == len(silver),
      f"{len(d)} alunos")

# T9 - de/para do RA de 2025 igual ao arquivo gerado pela preparação
dp = q("select * from gold_de_para_ra_2025").sort_values("ra_2025").reset_index(drop=True)
ref = pd.read_csv(ROOT / "data" / "derived" / "de_para_ra_2025.csv").sort_values("ra_2025").reset_index(drop=True)
ok = len(dp) == len(ref) and (dp.aluno_id == ref.aluno_id).all() and (dp.ra_2022_2024.fillna("-") == ref.ra_2022_2024.fillna("-")).all()
check("T9 gold_de_para_ra_2025 == de_para_ra_2025.csv", ok,
      f"{len(dp)} RAs de 2025; {int(dp.ra_2022_2024.notna().sum())} ligados ao histórico")

print("\nRESULTADO:", "TODOS OS TESTES PASSARAM" if not falhas else f"FALHAS: {falhas}")
sys.exit(1 if falhas else 0)
