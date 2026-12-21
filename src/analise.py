"""Análise das perguntas do Datathon (Q1 a Q11) sobre a camada prata.

Uso:  python src/analise.py      (requer: python src/pede_prep.py)
Saídas em docs/analise/: tabelas agregadas (.csv), gráficos (.png) e relatorio_numerico.txt.
Nenhuma saída contém dado individual de aluno. Grupo analisado: grupo_fase == 'Regular', indicadores truncados em 10.
Os limiares e rótulos da Q9 foram definidos nos dados de treino (transições até 2024) e avaliados em 2025.
"""
import warnings
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
SILVER = ROOT / "data" / "derived" / "silver_aluno_ano.csv"
RAW = ROOT / "data" / "raw" / "BASE DE DADOS PEDE - DATATHON.xlsx"
OUT = ROOT / "docs" / "analise"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(2026)
IND = ["ian", "ida", "ieg", "iaa", "ips", "ipp", "ipv"]
RANK = {"Quartzo": 1, "Ágata": 2, "Ametista": 3, "Topázio": 4}
LOG = []

# Paleta validada com scripts/validate_palette.js (superfície clara); texto sempre em tinta, nunca na cor da série
C = dict(surface="#fcfcfb", ink="#0b0b0b", ink2="#52514e", muted="#898781", grid="#e1e0d9", axis="#c3c2b7",
         s1="#2a78d6", s2="#eb6834", s3="#1baf7a", neutral="#c3c2b7")
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Segoe UI", "DejaVu Sans"], "axes.facecolor": C["surface"],
                     "figure.facecolor": C["surface"], "savefig.facecolor": C["surface"], "axes.edgecolor": C["axis"],
                     "axes.labelcolor": C["ink2"], "xtick.color": C["muted"], "ytick.color": C["muted"], "text.color": C["ink"],
                     "axes.spines.top": False, "axes.spines.right": False, "font.size": 10})


def log(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def style(ax, grid="y"):
    ax.grid(axis=grid, color=C["grid"], linewidth=0.8)
    ax.set_axisbelow(True)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(C["axis"])
    ax.tick_params(length=0)


def vc(v, nd=2, sign=False):
    """Número com vírgula decimal (pt-BR)."""
    return (f"{v:+.{nd}f}" if sign else f"{v:.{nd}f}").replace(".", ",")


def comma_axis(ax, axis="y", nd=1):
    f = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:.{nd}f}".replace(".", ","))
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(f)


def title(fig, t, sub=None):
    fig.text(0.01, 0.985, t, ha="left", va="top", fontsize=13, fontweight="bold", color=C["ink"])
    if sub:
        fig.text(0.01, 0.925, sub, ha="left", va="top", fontsize=9.5, color=C["ink2"])


def save(fig, name):
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight")
    plt.close(fig)


def rho(a, b):
    d = pd.concat([a, b], axis=1).dropna()
    r, p = stats.spearmanr(d.iloc[:, 0], d.iloc[:, 1])
    return r, p, len(d)


def boot_ci(x, n=2000):
    x = np.asarray(pd.Series(x).dropna())
    b = [rng.choice(x, len(x)).mean() for _ in range(n)]
    return np.percentile(b, [2.5, 97.5])


def auc(y, s):
    y, s = np.asarray(y), np.asarray(s)
    r = stats.rankdata(s)
    n1 = y.sum()
    n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


# --------------------------------------------------------------------------------------------- dados
S = pd.read_csv(SILVER)
for c in IND:
    S[c] = S[c].clip(upper=10)
R = S[S.grupo_fase == "Regular"].copy()
S2 = S.sort_values(["aluno_id", "ano"]).copy()
for c in ["ida", "ieg", "iaa", "ips", "ipp", "ipv", "inde", "defasagem", "fase_num", "fase_ideal_num", "pedra", "grupo_fase", "ian", "idade"]:
    S2[c + "_a"] = S2.groupby("aluno_id")[c].shift(1)
S2["ano_a"] = S2.groupby("aluno_id").ano.shift(1)
P = S2[(S2.ano_a == S2.ano - 1) & (S2.grupo_fase == "Regular") & (S2.grupo_fase_a == "Regular")].copy()
for c in ["ida", "ieg", "ips", "ipv", "inde", "defasagem", "fase_num", "fase_ideal_num"]:
    P["d_" + c] = P[c] - P[c + "_a"]
log("Registros regulares por ano:", R.groupby("ano").size().to_dict(), "| pares consecutivos:", P.groupby("ano").size().to_dict())

# --------------------------------------------------------------------------------------------- Q1
log("\n=== Q1 Defasagem (IAN)")
q1 = R.groupby("ano").agg(n=("aluno_id", "size"), em_fase=("faixa_defasagem", lambda s: int((s == "Em fase").sum())),
                          moderada=("faixa_defasagem", lambda s: int((s == "Moderada").sum())), severa=("faixa_defasagem", lambda s: int((s == "Severa").sum())))
for k in ["em_fase", "moderada", "severa"]:
    q1["pct_" + k] = (q1[k] / q1.n * 100).round(1)
q1.to_csv(OUT / "q1_defasagem_ano.csv")
log(q1.to_string())
bandas = pd.cut(R.idade, [0, 10, 13, 15, 30], labels=["até 10 anos", "11 a 13", "14 e 15", "16 ou mais"])
periodo = R.ano.map(lambda a: "2025 (nova estrutura)" if a == 2025 else "2022 a 2024")
q1b = R.assign(banda=bandas, periodo=periodo, atraso=(R.faixa_defasagem != "Em fase")).groupby(["periodo", "banda"]).atraso.agg(["size", "mean"])
q1b["pct_em_atraso"] = (q1b["mean"] * 100).round(1)
q1b[["size", "pct_em_atraso"]].to_csv(OUT / "q1_atraso_por_idade.csv")
log(q1b[["size", "pct_em_atraso"]].to_string())

# --------------------------------------------------------------------------------------------- Q2
log("\n=== Q2 IDA ao longo do tempo")
rows = []
for a, g in R.groupby("ano"):
    lo, hi = boot_ci(g.ida)
    row = dict(ano=a, n=int(g.ida.notna().sum()), ida_medio=round(g.ida.mean(), 2), ic95_inf=round(lo, 2), ic95_sup=round(hi, 2))
    if a > 2022:
        d = P[P.ano == a].dropna(subset=["ida", "ida_a"])
        dd = d.ida - d.ida_a
        lo2, hi2 = boot_ci(dd)
        row.update(pares=len(d), delta_pareado=round(dd.mean(), 2), delta_ic_inf=round(lo2, 2), delta_ic_sup=round(hi2, 2),
                   wilcoxon_p=stats.wilcoxon(d.ida, d.ida_a).pvalue, pct_melhorou=round((dd > 0).mean() * 100, 1))
    rows.append(row)
q2 = pd.DataFrame(rows)
q2.to_csv(OUT / "q2_ida_ano.csv", index=False)
log(q2.to_string())
t = R.pivot_table(index="fase_equiv_2022_24", columns="ano", values="ida", aggfunc="mean").round(2)
t["d23"], t["d24"], t["d25"] = t[2023] - t[2022], t[2024] - t[2023], t[2025] - t[2024]
t["mesmo_sinal_23_24"] = np.sign(t.d23) == np.sign(t.d24)
t.round(2).to_csv(OUT / "q2_ida_fase.csv")
log("Fases com mesmo sinal de variação em 22->23 e 23->24:", int(t.mesmo_sinal_23_24.sum()), "de", len(t))

# --------------------------------------------------------------------------------------------- Q3
log("\n=== Q3 Engajamento (IEG)")
rows = [dict(ano=a, rho_ieg_ida=round(rho(g.ieg, g.ida)[0], 3), rho_ieg_ipv=round(rho(g.ieg, g.ipv)[0], 3), rho_ieg_inde=round(rho(g.ieg, g.inde)[0], 3)) for a, g in R.groupby("ano")]
q3a = pd.DataFrame(rows)
q3a.to_csv(OUT / "q3_correlacoes.csv", index=False)
log(q3a.to_string(index=False))
R["q_ieg"] = R.groupby("ano").ieg.transform(lambda s: pd.qcut(s.rank(method="first"), 4, labels=["1º (menor)", "2º", "3º", "4º (maior)"]))
q3 = R.groupby("q_ieg").agg(n=("aluno_id", "size"), ieg=("ieg", "mean"), ida=("ida", "mean"), ipv=("ipv", "mean"), inde=("inde", "mean"),
                            pct_topazio=("pedra", lambda s: (s == "Topázio").mean() * 100), pct_quartzo=("pedra", lambda s: (s == "Quartzo").mean() * 100)).round(2)
q3.to_csv(OUT / "q3_quartis_ieg.csv")
log(q3.to_string())
d3 = R.dropna(subset=["ida", "ieg"]).assign(ida_alto=lambda d: d.ida >= 7, ieg_alto=lambda d: d.ieg >= 8.5)
q3c = d3.groupby(["ida_alto", "ieg_alto"]).agg(n=("aluno_id", "size"), inde=("inde", "mean"), pct_topazio=("pedra", lambda s: (s == "Topázio").mean() * 100),
                                              pct_quartzo=("pedra", lambda s: (s == "Quartzo").mean() * 100)).round(1)
q3c.to_csv(OUT / "q3_combinacoes_ida_ieg.csv")
log(q3c.to_string())

fig, ax = plt.subplots(figsize=(7.2, 4.2))
x = np.arange(4)
w = 0.34
for i, (col, lab, color) in enumerate([("pct_topazio", "Topázio", C["s1"]), ("pct_quartzo", "Quartzo", C["s2"])]):
    b = ax.bar(x + (i - 0.5) * (w + 0.04), q3[col].values, w, color=color, label=lab, edgecolor=C["surface"], linewidth=1.5)
    for r, v in zip(b, q3[col].values):
        ax.text(r.get_x() + r.get_width() / 2, v + 1.2, f"{v:.0f}%", ha="center", fontsize=9, color=C["ink"])
ax.set_xticks(x, q3.index)
ax.set_xlabel("Quartil de engajamento (IEG) dentro do ano")
ax.set_ylabel("% dos alunos na pedra")
ax.set_ylim(0, 70)
style(ax)
ax.legend(frameon=False, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.0))
title(fig, "Quanto maior o engajamento, maior a chance de Topázio e menor a de Quartzo", "Grupo regular, 2022 a 2025 (3.872 alunos). Associação, não causalidade.")
fig.subplots_adjust(top=0.80)
save(fig, "fig_q3_ieg_pedra.png")

# --------------------------------------------------------------------------------------------- Q4
log("\n=== Q4 Autoavaliação (IAA)")
rows = []
for a, g in R.groupby("ano"):
    for sem_zero in (False, True):
        h = g[g.iaa > 0] if sem_zero else g
        h = h.dropna(subset=["iaa", "ida"])
        gap = h.iaa - h.ida
        rows.append(dict(ano=a, sem_iaa_zero=sem_zero, n=len(h), rho_iaa_ida=round(rho(h.iaa, h.ida)[0], 3), rho_iaa_ieg=round(rho(h.iaa, h.ieg)[0], 3),
                         gap_medio=round(gap.mean(), 2), pct_subestima=round((gap < -2).mean() * 100, 1), pct_alinhado=round(((gap >= -2) & (gap <= 2)).mean() * 100, 1),
                         pct_superestima=round((gap > 2).mean() * 100, 1), n_iaa_zero=int((g.iaa == 0).sum())))
q4 = pd.DataFrame(rows)
q4.to_csv(OUT / "q4_iaa_ida.csv", index=False)
log(q4.to_string(index=False))
h = R[R.iaa > 0].dropna(subset=["iaa", "ida"])
log("IAA>=8 e IDA<6:", round(((h.iaa >= 8) & (h.ida < 6)).mean() * 100, 1), "% | IAA<6 e IDA>=8:", round(((h.iaa < 6) & (h.ida >= 8)).mean() * 100, 1), "% | n=", len(h))
q4b = h.assign(gap=h.iaa - h.ida).groupby("faixa_defasagem").gap.agg(["mean", "size"]).round(2)
q4b.to_csv(OUT / "q4_gap_por_defasagem.csv")
log("gap por faixa de defasagem:", q4b.to_dict("index"))

f = q4[q4.sem_iaa_zero].set_index("ano")
fig, ax = plt.subplots(figsize=(7.2, 4.4))
bottom = np.zeros(len(f))
for col, lab, color in [("pct_subestima", "Subestima (IAA mais de 2 pontos abaixo do IDA)", C["s1"]), ("pct_alinhado", "Alinhada (diferença de até 2 pontos)", C["neutral"]),
                        ("pct_superestima", "Superestima (IAA mais de 2 pontos acima do IDA)", C["s2"])]:
    b = ax.bar(f.index.astype(str), f[col].values, 0.55, bottom=bottom, color=color, label=lab, edgecolor=C["surface"], linewidth=1.5)
    for r, v, bt in zip(b, f[col].values, bottom):
        if v >= 6:
            ax.text(r.get_x() + r.get_width() / 2, bt + v / 2, f"{v:.0f}%", ha="center", va="center", fontsize=9.5, color=C["ink"])
    bottom += f[col].values
ax.set_ylim(0, 100)
ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter())
ax.set_ylabel("% dos alunos")
style(ax)
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=1, fontsize=9)
title(fig, "A autoavaliação (IAA) fica mais de 2 pontos acima do IDA em 46% a 61% dos alunos","Grupo regular, sem os registros com IAA igual a 0. A correlação IAA x IDA é fraca (0,11 a 0,15).")
fig.subplots_adjust(top=0.80)
save(fig, "fig_q4_iaa_vs_ida.png")

# --------------------------------------------------------------------------------------------- Q5
log("\n=== Q5 Psicossocial (IPS) e mudanças")
rows = []
for a, g in list(P.groupby("ano")) + [("2023-2025", P)]:
    rows.append(dict(periodo=a, pares=len(g), rho_dIPS_dIDA=round(rho(g.d_ips, g.d_ida)[0], 3), rho_dIPS_dIEG=round(rho(g.d_ips, g.d_ieg)[0], 3),
                     rho_IPSanterior_dIDA=round(rho(g.ips_a, g.d_ida)[0], 3), rho_IPSanterior_dIEG=round(rho(g.ips_a, g.d_ieg)[0], 3)))
q5 = pd.DataFrame(rows)
q5.to_csv(OUT / "q5_ips.csv", index=False)
log(q5.to_string(index=False))
ORD_IPS = ["IPS caiu 1 ponto ou mais", "IPS estável", "IPS subiu 1 ponto ou mais"]
P["fx_ips"] = np.select([P.d_ips <= -1, P.d_ips >= 1], [ORD_IPS[0], ORD_IPS[2]], default=ORD_IPS[1])
P.loc[P.d_ips.isna(), "fx_ips"] = np.nan
q5b = P.groupby("fx_ips").agg(pares=("aluno_id", "size"), dIDA=("d_ida", "mean"), dIEG=("d_ieg", "mean")).round(2).reindex(ORD_IPS)
q5b.to_csv(OUT / "q5_ips_faixas.csv")
log(q5b.to_string())
log("IPS valores distintos por ano:", R.groupby("ano").ips.nunique().to_dict())

# --------------------------------------------------------------------------------------------- Q6
log("\n=== Q6 Psicopedagógico (IPP) x defasagem (2023-2025)")
rows = []
for a, g in R[R.ano >= 2023].groupby("ano"):
    kw = stats.kruskal(*[x.ipp.dropna() for _, x in g.groupby("faixa_defasagem")])
    q1_, q3_ = g.ipp.quantile(.25), g.ipp.quantile(.75)
    for fx in ["Em fase", "Moderada", "Severa"]:
        x = g[g.faixa_defasagem == fx].ipp.dropna()
        lo, hi = boot_ci(x) if len(x) > 1 else (np.nan, np.nan)
        rows.append(dict(ano=a, faixa=fx, n=len(x), ipp_medio=round(x.mean(), 2), ic95_inf=round(lo, 2), ic95_sup=round(hi, 2)))
    rows.append(dict(ano=a, faixa="(teste)", n=len(g), ipp_medio=np.nan, ic95_inf=np.nan, ic95_sup=np.nan, kruskal_p=kw.pvalue,
                     rho_ipp_defasagem=round(rho(g.ipp, g.defasagem)[0], 3),
                     em_fase_ipp_baixo=int(((g.faixa_defasagem == "Em fase") & (g.ipp <= q1_)).sum()),
                     defasado_ipp_alto=int(((g.faixa_defasagem != "Em fase") & (g.ipp >= q3_)).sum())))
q6 = pd.DataFrame(rows)
q6.to_csv(OUT / "q6_ipp_defasagem.csv", index=False)
log(q6.to_string(index=False))

fig, axes = plt.subplots(1, 3, figsize=(9.2, 3.9), sharey=True)
for ax, a in zip(axes, [2023, 2024, 2025]):
    d = q6[(q6.ano == a) & (q6.faixa != "(teste)")].reset_index(drop=True)
    ax.errorbar(np.arange(3), d.ipp_medio, yerr=[d.ipp_medio - d.ic95_inf, d.ic95_sup - d.ipp_medio], fmt="o", color=C["s1"], ecolor=C["s1"], elinewidth=1.6,
                capsize=3, markersize=8, markeredgecolor=C["surface"], markeredgewidth=1.5)
    for i, r in d.iterrows():
        ax.text(i, r.ic95_sup + 0.07, vc(r.ipp_medio), ha="center", fontsize=9, color=C["ink"])
    ax.set_xticks(np.arange(3), [f"{r.faixa}\n(n={r.n})" for _, r in d.iterrows()], fontsize=8.5)
    ax.set_title(str(a), fontsize=10.5, color=C["ink2"], loc="left")
    ax.set_xlim(-0.5, 2.5)
    style(ax)
axes[0].set_ylabel("IPP médio (com IC de 95%)")
axes[0].set_ylim(6.0, 8.6)
comma_axis(axes[0], "y", 1)
title(fig, "Alunos em fase têm IPP um pouco mais alto que os defasados, nos três anos", "Grupo regular. Em 2023 e 2024 a faixa Severa tem 14 e 3 alunos: o intervalo é largo.")
fig.subplots_adjust(top=0.76, wspace=0.08)
save(fig, "fig_q6_ipp_defasagem.png")

# --------------------------------------------------------------------------------------------- Q7
log("\n=== Q7 Ponto de virada (IPV)")
rows = []
for a, g in list(R.groupby("ano")) + [("todos", R)]:
    rows.append(dict(ano=a, n=int(g.ipv.notna().sum()), **{c: round(rho(g.ipv, g[c])[0], 3) if g[c].notna().sum() > 30 else np.nan for c in ["ida", "ieg", "iaa", "ips", "ipp", "ian"]}))
q7a = pd.DataFrame(rows)
q7a.to_csv(OUT / "q7_ipv_correlacoes.csv", index=False)
log(q7a.to_string(index=False))
d = R[R.ano >= 2023].dropna(subset=["ipv", "ida", "ieg", "ips", "ipp", "iaa", "ian"])
y = (d.ipv - d.ipv.mean()) / d.ipv.std()


def padroniza(cols):
    X = d[cols]
    return sm.add_constant((X - X.mean()) / X.std())


m1 = sm.OLS(y, padroniza(["ida", "ieg", "ips", "ipp", "iaa", "ian"])).fit(cov_type="HC3")
m2 = sm.OLS(y, padroniza(["ida", "ieg", "ips", "iaa", "ian"])).fit(cov_type="HC3")
q7b = pd.DataFrame({"beta_com_ipp": m1.params, "p_com_ipp": m1.pvalues, "beta_sem_ipp": m2.params, "p_sem_ipp": m2.pvalues}).drop(index="const").round(3)
q7b.loc["R2"] = [round(m1.rsquared, 3), np.nan, round(m2.rsquared, 3), np.nan]
q7b.to_csv(OUT / "q7_ipv_regressao.csv")
log("n=", int(m1.nobs)); log(q7b.to_string())
raw22 = pd.read_excel(RAW, sheet_name="PEDE2022")
sim, nao = raw22[raw22["Atingiu PV"] == "Sim"].IPV, raw22[raw22["Atingiu PV"] == "Não"].IPV
log(f"2022: Atingiu PV = Sim em {len(sim)} alunos; IPV mínimo entre os Sim = {sim.min():.3f}; IPV máximo entre os Não = {nao.max():.3f}; IPV >= 8,5: {int((raw22.IPV >= 8.5).sum())} alunos, todos Sim")

# corte do ponto de virada inferido em 2022 (entre 8,333 e 8,375); aplicado aos outros anos como hipótese
PV = 8.35
Rv = R[R.ipv.notna()].copy()  # só quem tem IPV (quem não tem não pode ser contado como "abaixo do corte")
Rv["pv"] = Rv.ipv >= PV
q7c = Rv.groupby("ano").agg(n=("ipv", "count"), pct_ipv_acima_do_corte=("pv", lambda s: round(s.mean() * 100, 1)))
q7c.to_csv(OUT / "q7_ipv_corte_pv_por_ano.csv")
q7d = Rv.groupby("pv")[["ida", "ieg", "ipp", "ips", "iaa", "ian"]].mean().round(2)
q7d.index = ["IPV abaixo de 8,35", "IPV de 8,35 ou mais"]
q7d.to_csv(OUT / "q7_perfil_acima_do_corte.csv")
log("IPV >= 8,35 por ano (hipótese de corte do ponto de virada):", q7c.pct_ipv_acima_do_corte.to_dict())
log(q7d.to_string())

order = ["ipp", "ida", "ieg", "ian", "ips", "iaa"]
labs = {"ipp": "IPP", "ida": "IDA", "ieg": "IEG", "ian": "IAN", "ips": "IPS", "iaa": "IAA"}
fig, ax = plt.subplots(figsize=(7.2, 4.4))
yy = np.arange(len(order))[::-1]
h_ = 0.32
v1 = [q7b.loc[c, "beta_com_ipp"] for c in order]
v2 = [q7b.loc[c, "beta_sem_ipp"] if c != "ipp" else np.nan for c in order]
b1 = ax.barh(yy + h_ / 2 + 0.02, v1, h_, color=C["s1"], label="Com IPP no modelo (R² 0,63)", edgecolor=C["surface"], linewidth=1.5)
b2 = ax.barh(yy - h_ / 2 - 0.02, v2, h_, color=C["s2"], label="Sem IPP no modelo (R² 0,44)", edgecolor=C["surface"], linewidth=1.5)
for bars, vals in ((b1, v1), (b2, v2)):
    for r, v in zip(bars, vals):
        if not np.isnan(v):
            ax.text(v + (0.012 if v >= 0 else -0.012), r.get_y() + r.get_height() / 2, vc(v), va="center", ha="left" if v >= 0 else "right", fontsize=9, color=C["ink"])
ax.set_yticks(yy, [labs[c] for c in order])
ax.axvline(0, color=C["axis"], linewidth=1)
ax.set_xlabel("Coeficiente padronizado (efeito de 1 desvio-padrão sobre o IPV)")
ax.set_xlim(-0.12, 0.62)
comma_axis(ax, "x", 1)
style(ax, "x")
ax.legend(frameon=False, loc="lower right", fontsize=9)
title(fig, "O IPV acompanha o IPP, o desempenho (IDA) e o engajamento (IEG)", "Grupo regular, 2023 a 2025 (n = 2.992). IPS e IAA têm peso próximo de zero.")
fig.subplots_adjust(top=0.80)
save(fig, "fig_q7_ipv.png")

# --------------------------------------------------------------------------------------------- Q8
log("\n=== Q8 INDE: decomposição do gap Topázio - Quartzo")
W = {"ian": .1, "ida": .2, "ieg": .2, "iaa": .1, "ips": .1, "ipp": .1, "ipv": .2}
d8 = R[R.ano >= 2023].dropna(subset=list(W) + ["inde", "pedra"])
mt, mq = d8[d8.pedra == "Topázio"][list(W)].mean(), d8[d8.pedra == "Quartzo"][list(W)].mean()
contrib = pd.Series({k: W[k] * (mt[k] - mq[k]) for k in W})
q8 = pd.DataFrame({"peso": pd.Series(W), "media_topazio": mt.round(2), "media_quartzo": mq.round(2), "contribuicao_pontos": contrib.round(3), "pct_do_gap": (contrib / contrib.sum() * 100).round(1)})
q8.to_csv(OUT / "q8_decomposicao_inde.csv")
log("gap INDE Topázio - Quartzo =", round(contrib.sum(), 3), "| n Topázio/Quartzo:", int((d8.pedra == "Topázio").sum()), int((d8.pedra == "Quartzo").sum()))
log(q8.to_string())
s8 = q8.sort_values("pct_do_gap")
fig, ax = plt.subplots(figsize=(7.2, 4.0))
b = ax.barh([c.upper() for c in s8.index], s8.pct_do_gap, 0.55, color=C["s1"], edgecolor=C["surface"], linewidth=1.5)
for r, v in zip(b, s8.pct_do_gap):
    ax.text(v + 0.5, r.get_y() + r.get_height() / 2, f"{v:.0f}%", va="center", fontsize=9.5, color=C["ink"])
ax.set_xlim(0, 34)
ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(decimals=0))
ax.set_xlabel("Parcela da diferença de INDE entre Topázio e Quartzo (peso x diferença de média)")
style(ax, "x")
title(fig, "IDA, IEG e IPV explicam dois terços da distância entre Topázio e Quartzo", "Grupo regular, 2023 a 2025. Decomposição aritmética da fórmula do INDE, não efeito causal.")
fig.subplots_adjust(top=0.82)
save(fig, "fig_q8_decomposicao_inde.png")

# --------------------------------------------------------------------------------------------- Q9
log("\n=== Q9 Risco: regra de priorização e viabilidade de modelo")
FEAT = ["ida", "ieg", "ips", "ipv", "ian", "idade", "inde"]
T = P.dropna(subset=[c + "_a" for c in FEAT] + ["pedra", "pedra_a"]).copy()
T["r_t"], T["r_t1"] = T.pedra_a.map(RANK), T.pedra.map(RANK)
T = T[T.r_t > 1].copy()  # só quem ainda não está em Quartzo
T["y"] = (T.r_t1 == 1).astype(int)
for c in FEAT:
    T[c + "_t"] = T[c + "_a"]
tr, te = T[T.ano.isin([2023, 2024])], T[T.ano == 2025]
log("Alvo: aluno que NÃO estava em Quartzo e passa a Quartzo (INDE <= 6) no ano seguinte.")
log("Transições:", T.groupby("ano").agg(n=("y", "size"), eventos=("y", "sum"), taxa=("y", lambda s: round(s.mean() * 100, 1))).to_dict("index"))
log("Treino (t=2022 e 2023): n=", len(tr), "eventos=", int(tr.y.sum()), "| Teste (t=2024): n=", len(te), "eventos=", int(te.y.sum()))

mu, sd = tr[[c + "_t" for c in FEAT]].mean(), tr[[c + "_t" for c in FEAT]].std()
Xtr = sm.add_constant((tr[[c + "_t" for c in FEAT]] - mu) / sd)
fit = sm.Logit(tr.y, Xtr).fit(disp=0)
Xte = sm.add_constant((te[[c + "_t" for c in FEAT]] - mu) / sd, has_constant="add")
p_te = fit.predict(Xte).values
a_model, a_base = auc(te.y, p_te), auc(te.y, -te.inde_t.values)
bs = []
idx = np.arange(len(te))
for _ in range(1000):
    i = rng.choice(idx, len(idx))
    if te.y.values[i].sum() in (0, len(i)):
        continue
    bs.append((auc(te.y.values[i], p_te[i]), auc(te.y.values[i], -te.inde_t.values[i])))
bs = np.array(bs)
q9a = pd.DataFrame({"modelo": ["Regressão logística (7 indicadores)", "Só o INDE do ano anterior"], "auc_teste": [round(a_model, 3), round(a_base, 3)],
                    "ic95_inf": [round(np.percentile(bs[:, 0], 2.5), 3), round(np.percentile(bs[:, 1], 2.5), 3)],
                    "ic95_sup": [round(np.percentile(bs[:, 0], 97.5), 3), round(np.percentile(bs[:, 1], 97.5), 3)]})
q9a.to_csv(OUT / "q9_auc.csv", index=False)
log(q9a.to_string(index=False))
log("diferença de AUC (modelo - só INDE): %.3f, IC95 [%.3f, %.3f]" % (a_model - a_base, *np.percentile(bs[:, 0] - bs[:, 1], [2.5, 97.5])))

# regra transparente: bandeiras declaradas antes; escolhidas no treino por lift >= 1,5 e cobertura >= 8%
cand = {"INDE até 7 (Ágata)": lambda d: d.inde_t <= 7, "IEG abaixo de 7,5": lambda d: d.ieg_t < 7.5, "IDA abaixo de 5,5": lambda d: d.ida_t < 5.5,
        "IPV abaixo de 7": lambda d: d.ipv_t < 7, "IPS abaixo de 6": lambda d: d.ips_t < 6, "Defasagem (IAN abaixo de 10)": lambda d: d.ian_t < 10, "14 anos ou mais": lambda d: d.idade_t >= 14}
base = tr.y.mean()
rows, escolhidas = [], []
for nome, f_ in cand.items():
    m = f_(tr)
    lift = tr[m].y.mean() / base
    rows.append(dict(bandeira=nome, cobertura_treino_pct=round(m.mean() * 100, 1), taxa_evento_com_bandeira=round(tr[m].y.mean() * 100, 1), taxa_sem_bandeira=round(tr[~m].y.mean() * 100, 1), lift=round(lift, 2)))
    if lift >= 1.5 and m.mean() >= 0.08:
        escolhidas.append(nome)
q9b = pd.DataFrame(rows)
q9b["usada_na_regra"] = q9b.bandeira.isin(escolhidas)
q9b.to_csv(OUT / "q9_bandeiras.csv", index=False)
log("taxa-base no treino:", round(base * 100, 1), "%"); log(q9b.to_string(index=False))


def score(d):
    return sum(cand[n](d).astype(int) for n in escolhidas)


k = len(escolhidas)
alta = min(3, k)
def faixa(s):
    return "Alta" if s >= alta else ("Média" if s == alta - 1 else "Baixa")


rows = []
for nome, d_ in (("Treino (2022->23 e 2023->24)", tr), ("Teste (2024->25)", te)):
    d_ = d_.assign(score=score(d_)); d_["faixa"] = d_.score.map(faixa)
    for fx in ["Alta", "Média", "Baixa"]:
        s_ = d_[d_.faixa == fx]
        rows.append(dict(amostra=nome, faixa=fx, n=len(s_), pct_alunos=round(len(s_) / len(d_) * 100, 1), eventos=int(s_.y.sum()), taxa_evento_pct=round(s_.y.mean() * 100, 1) if len(s_) else np.nan,
                         pct_dos_eventos_capturados=round(s_.y.sum() / d_.y.sum() * 100, 1)))
q9c = pd.DataFrame(rows)
q9c.to_csv(OUT / "q9_regra_faixas.csv", index=False)
log("Bandeiras usadas:", escolhidas, "| Alta = score >=", alta); log(q9c.to_string(index=False))
# dimensionamento em 2025 (sem rótulo: previsão para 2026)
c25 = R[(R.ano == 2025) & (R.pedra.map(RANK) > 1)].dropna(subset=["ida", "ieg", "ips", "ipv", "ian", "idade", "inde"]).copy()
for c in FEAT:
    c25[c + "_t"] = c25[c]
c25["faixa"] = score(c25).map(faixa)
q9d = c25.faixa.value_counts().reindex(["Alta", "Média", "Baixa"]).rename("alunos_2025").to_frame()
q9d["pct"] = (q9d.alunos_2025 / q9d.alunos_2025.sum() * 100).round(1)
q9d.to_csv(OUT / "q9_dimensionamento_2025.csv")
log("Dimensionamento em 2025 (regulares fora do Quartzo, n=%d):" % len(c25), q9d.alunos_2025.to_dict())

tt = q9c[q9c.amostra.str.startswith("Teste")].set_index("faixa").loc[["Baixa", "Média", "Alta"]]
fig, ax = plt.subplots(figsize=(7.2, 4.2))
b = ax.bar(tt.index, tt.taxa_evento_pct, 0.5, color=C["s1"], edgecolor=C["surface"], linewidth=1.5)
for r, (_, row) in zip(b, tt.iterrows()):
    ax.text(r.get_x() + r.get_width() / 2, row.taxa_evento_pct + 1.0, f"{row.taxa_evento_pct:.0f}%\n(n={row.n})", ha="center", fontsize=9.5, color=C["ink"])
tb = te.y.mean() * 100
ax.axhline(tb, color=C["muted"], linewidth=1.2, linestyle=(0, (4, 3)))
ax.text(-0.42, tb + 0.9, f"média geral {tb:.0f}%", ha="left", fontsize=9, color=C["ink2"])
ax.set_ylabel("% que passa a Quartzo no ano seguinte")
ax.set_xlabel("Faixa de prioridade pela regra (calculada no ano anterior)")
ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(decimals=0))
ax.set_ylim(0, max(tt.taxa_evento_pct.max() * 1.35, 30))
style(ax)
title(fig, "Nas faixas Média e Alta, cerca de 30% passam a Quartzo; na Baixa, 5%", "Teste fora da amostra: alunos de 2024 acompanhados até 2025 (grupo regular, fora do Quartzo).")
fig.subplots_adjust(top=0.82)
save(fig, "fig_q9_regra_risco.png")

# --------------------------------------------------------------------------------------------- Q10
log("\n=== Q10 Efetividade")
rows = []
for a, g in P.dropna(subset=["pedra", "pedra_a"]).groupby("ano"):
    r_t, r_t1 = g.pedra_a.map(RANK), g.pedra.map(RANK)
    lo, hi = boot_ci(g.inde - g.inde_a)
    rows.append(dict(ano=a, pares=len(g), permanece_pct=round((r_t == r_t1).mean() * 100, 1), sobe_pct=round((r_t1 > r_t).mean() * 100, 1), desce_pct=round((r_t1 < r_t).mean() * 100, 1),
                     quartzo_que_sobe_pct=round((r_t1[r_t == 1] > 1).mean() * 100, 1), topazio_que_permanece_pct=round((r_t1[r_t == 4] == 4).mean() * 100, 1),
                     delta_inde_medio=round((g.inde - g.inde_a).mean(), 3), ic95_inf=round(lo, 3), ic95_sup=round(hi, 3)))
q10 = pd.DataFrame(rows)
q10.to_csv(OUT / "q10_pedras.csv", index=False)
log(q10.to_string(index=False))
t10 = R.pivot_table(index="fase_equiv_2022_24", columns="ano", values="inde", aggfunc="mean").round(2)
t10.to_csv(OUT / "q10_inde_por_fase.csv")
log("INDE médio por fase e ano:"); log(t10.to_string())

# --------------------------------------------------------------------------------------------- Q11
log("\n=== Q11 Insights")
rows = [dict(transicao=f"{a - 1}->{a}", pares=len(g), delta_fase_efetiva=round(g.d_fase_num.mean(), 2), delta_fase_ideal=round(g.d_fase_ideal_num.mean(), 2),
             delta_defasagem=round(g.d_defasagem.mean(), 2), pct_piorou_defasagem=round((g.d_defasagem < 0).mean() * 100, 1)) for a, g in P.groupby("ano")]
q11a = pd.DataFrame(rows)
q11a.to_csv(OUT / "q11_defasagem_2025.csv", index=False)
log(q11a.to_string(index=False))
fig, ax = plt.subplots(figsize=(7.4, 4.3))
x = np.arange(len(q11a))
w = 0.26
for i, (col, lab, color) in enumerate([("delta_fase_efetiva", "Fase efetiva do aluno", C["s1"]), ("delta_fase_ideal", "Fase ideal para a idade", C["s2"]), ("delta_defasagem", "Defasagem (efetiva - ideal)", C["s3"])]):
    b = ax.bar(x + (i - 1) * (w + 0.03), q11a[col], w, color=color, label=lab, edgecolor=C["surface"], linewidth=1.5)
    for r, v in zip(b, q11a[col]):
        ax.text(r.get_x() + r.get_width() / 2, v + (0.07 if v >= 0 else -0.07), vc(v, 2, True), ha="center", va="bottom" if v >= 0 else "top", fontsize=9, color=C["ink"])
ax.axhline(0, color=C["axis"], linewidth=1)
ax.set_xticks(x, [t.replace("->", " → ") for t in q11a.transicao])
ax.set_ylabel("Variação média, em fases, dos mesmos alunos")
ax.set_ylim(-1.0, 3.3)
comma_axis(ax, "y", 1)
style(ax)
ax.legend(frameon=False, loc="upper left", fontsize=9)
title(fig, "Em 2025 a fase ideal subiu mais que a efetiva: não compare a defasagem com a de antes", "Mesmos alunos do grupo regular em anos consecutivos. A numeração das fases mudou em 2025.")
fig.subplots_adjust(top=0.82)
save(fig, "fig_q11_defasagem_2025.png")

q11b = R[(R.idade >= 8) & (R.idade <= 18)].pivot_table(index="idade", columns="ano", values="defasagem", aggfunc="mean").round(2)
q11b.to_csv(OUT / "q11_defasagem_por_idade.csv")
log("defasagem média por idade e ano:"); log(q11b.to_string())

q11c = R.groupby("ano").ieg.agg(valores_distintos="nunique", mediana="median", pct_nota_10=lambda s: (s >= 9.99).mean() * 100).round(2)
q11c.to_csv(OUT / "q11_ieg_granularidade.csv")
log("granularidade do IEG:"); log(q11c.to_string())

rows = []
for a, g in R.groupby("ano"):
    pu, pr = g[g.instituicao_tipo == "Pública"].ida.dropna(), g[g.instituicao_tipo == "Privada"].ida.dropna()
    rows.append(dict(ano=a, n_privada=len(pr), n_publica=len(pu), ida_privada=round(pr.mean(), 2), ida_publica=round(pu.mean(), 2), diferenca=round(pr.mean() - pu.mean(), 2), mannwhitney_p=stats.mannwhitneyu(pr, pu).pvalue))
q11d = pd.DataFrame(rows)
q11d.to_csv(OUT / "q11_instituicao.csv", index=False)
log(q11d.to_string(index=False))
rows = []
for a, g in R.groupby("ano"):
    f_, m_ = g[g.genero == "Feminino"], g[g.genero == "Masculino"]
    rows.append(dict(ano=a, ida_fem=round(f_.ida.mean(), 2), ida_masc=round(m_.ida.mean(), 2), p_ida=stats.mannwhitneyu(f_.ida.dropna(), m_.ida.dropna()).pvalue,
                     ieg_fem=round(f_.ieg.mean(), 2), ieg_masc=round(m_.ieg.mean(), 2), p_ieg=stats.mannwhitneyu(f_.ieg.dropna(), m_.ieg.dropna()).pvalue))
q11e = pd.DataFrame(rows)
q11e.to_csv(OUT / "q11_genero.csv", index=False)
log(q11e.to_string(index=False))

(OUT / "relatorio_numerico.txt").write_text("\n".join(LOG), encoding="utf-8")
print("\nSaídas em", OUT)
