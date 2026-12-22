"""Gera os gráficos do relatório gerencial (relatorio/figuras/) a partir das tabelas de docs/analise/.

Uso: python src/gerar_figuras_relatorio.py   (requer: python src/analise.py)
Padrão: fundo branco, fonte Calibri, azul e vermelho validados para daltonismo, cinzas como contexto, rótulos diretos.
"""
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import FuncFormatter
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "docs" / "analise"
EV = ROOT / "evidencias"
OUT = ROOT / "relatorio" / "figuras"
OUT.mkdir(parents=True, exist_ok=True)

BLUE, RED, TEAL = "#2B6CB0", "#C2462B", "#0E9384"
GRAY, LIGHT, INK, INK2, MUTED, GRID = "#AEB6BF", "#DDE2E7", "#1F2933", "#52606D", "#7B8794", "#E4E7EB"
plt.rcParams.update({
    "font.family": "Calibri", "font.size": 10, "axes.edgecolor": GRAY, "axes.labelcolor": INK2, "text.color": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8,
    "xtick.major.width": 0.8, "ytick.major.width": 0.8, "legend.frameon": False, "legend.fontsize": 9.5,
})


def pt(v, nd=1):
    """Número com vírgula decimal, sinal de menos tipográfico e arredondamento meio para cima."""
    q = Decimal(str(round(float(v), 6))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    s = f"{q:.{nd}f}".replace(".", ",")
    return s.replace("-", "−")


def virgula(ax, eixo="y", nd=2):
    fmt = FuncFormatter(lambda v, _: pt(v, nd))
    (ax.yaxis if eixo == "y" else ax.xaxis).set_major_formatter(fmt)


def save(fig, nome):
    fig.savefig(OUT / nome, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def ttl(ax, texto):
    ax.set_title(texto, loc="left", fontsize=10.5, fontweight="bold", color=INK, pad=8)


def fig_defasagem():
    d = pd.read_csv(A / "q1_defasagem_ano.csv")
    fig, ax = plt.subplots(figsize=(6.4, 3.3))
    x = np.arange(len(d))
    ax.bar(x, d.pct_em_fase, 0.55, color=BLUE, label="Em fase", edgecolor="white", linewidth=1.2)
    ax.bar(x, d.pct_moderada, 0.55, bottom=d.pct_em_fase, color=LIGHT, label="Moderada", edgecolor="white", linewidth=1.2)
    ax.bar(x, d.pct_severa, 0.55, bottom=d.pct_em_fase + d.pct_moderada, color=RED, label="Severa", edgecolor="white", linewidth=1.2)
    for i, r in d.iterrows():
        ax.text(i, r.pct_em_fase / 2, f"{pt(r.pct_em_fase)}%", ha="center", va="center", color="white", fontsize=10, fontweight="bold")
        ax.text(i, r.pct_em_fase + r.pct_moderada / 2, f"{pt(r.pct_moderada)}%", ha="center", va="center", color=INK, fontsize=10)
        ax.text(i, 103, f"severa {pt(r.pct_severa)}%", ha="center", va="bottom", color=RED, fontsize=9.5, fontweight="bold")
    ax.axvline(2.5, color=MUTED, lw=0.9, ls=(0, (4, 3)))
    ax.text(2.55, 118, "nova estrutura de fases", fontsize=9, color=MUTED, ha="left", va="bottom")
    ax.set_xticks(x)
    ax.set_xticklabels(d.ano.astype(str))
    ax.set_ylim(0, 122)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3)
    ttl(ax, "Alunos por nível de defasagem (% do grupo regular)")
    save(fig, "f01_defasagem_ano.png")


def fig_ida():
    d = pd.read_csv(A / "q2_ida_ano.csv")
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.4, 3.0), gridspec_kw={"width_ratios": [1.15, 1]})
    x = np.arange(len(d))
    a.errorbar(x, d.ida_medio, yerr=[d.ida_medio - d.ic95_inf, d.ic95_sup - d.ida_medio], color=BLUE, lw=2, marker="o", ms=6, capsize=3, ecolor=GRAY)
    for i, r in d.iterrows():
        a.text(i, r.ic95_sup + 0.07, pt(r.ida_medio, 2), ha="center", va="bottom", fontsize=9.5, color=INK)
    a.set_xticks(x)
    a.set_xticklabels(d.ano.astype(str))
    a.set_ylim(5.5, 7.15)
    virgula(a, "y", 2)
    a.yaxis.grid(True, color=GRID, lw=0.7)
    a.set_axisbelow(True)
    ttl(a, "IDA médio por ano")
    dd = d.dropna(subset=["delta_pareado"])
    cores = [GRAY if p > 0.05 else RED for p in dd.wilcoxon_p]
    xb = np.arange(len(dd))
    b.bar(xb, dd.delta_pareado, 0.5, color=cores, yerr=[dd.delta_pareado - dd.delta_ic_inf, dd.delta_ic_sup - dd.delta_pareado], error_kw=dict(ecolor=INK2, lw=1, capsize=3))
    for i, r in enumerate(dd.itertuples()):
        sinal = "+" if r.delta_pareado > 0 else "−"
        y = r.delta_ic_sup + 0.03 if r.delta_pareado > 0 else r.delta_ic_inf - 0.03
        b.text(i, y, f"{sinal}{pt(abs(r.delta_pareado), 2)}", ha="center", va="bottom" if r.delta_pareado > 0 else "top", fontsize=9.5, color=INK, fontweight="bold")
    b.axhline(0, color=INK2, lw=0.8)
    b.set_xticks(xb)
    b.set_xticklabels(dd.ano.astype(int).astype(str))
    b.set_ylim(-0.85, 0.45)
    b.set_yticks([])
    b.spines["left"].set_visible(False)
    ttl(b, "Variação dos mesmos alunos")
    fig.tight_layout(w_pad=2)
    save(fig, "f02_ida.png")


def fig_ieg():
    d = pd.read_csv(A / "q3_quartis_ieg.csv")
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    x = np.arange(len(d))
    w = 0.36
    b1 = ax.bar(x - w / 2, d.pct_topazio, w, color=BLUE, label="Topázio")
    b2 = ax.bar(x + w / 2, d.pct_quartzo, w, color=RED, label="Quartzo")
    for bars in (b1, b2):
        for r in bars:
            ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 1.2, f"{pt(r.get_height(), 0)}%", ha="center", fontsize=9.5)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{q}\nIEG médio {pt(v)}" for q, v in zip(d.q_ieg, d.ieg)], fontsize=9.5)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_ylim(0, 68)
    ax.legend(loc="upper left")
    ttl(ax, "Alunos em Topázio e em Quartzo, por quartil de engajamento (%)")
    save(fig, "f03_ieg_pedras.png")


def fig_iaa():
    d = pd.read_csv(A / "q4_iaa_ida.csv")
    d = d[d.sem_iaa_zero]
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    x = np.arange(len(d))
    ax.bar(x, d.pct_subestima, 0.55, color=BLUE, label="IAA mais de 2 pontos abaixo do IDA", edgecolor="white", linewidth=1.2)
    ax.bar(x, d.pct_alinhado, 0.55, bottom=d.pct_subestima, color=LIGHT, label="Diferença de até 2 pontos", edgecolor="white", linewidth=1.2)
    ax.bar(x, d.pct_superestima, 0.55, bottom=d.pct_subestima + d.pct_alinhado, color=RED, label="IAA mais de 2 pontos acima do IDA", edgecolor="white", linewidth=1.2)
    for i, r in enumerate(d.itertuples()):
        ax.text(i, r.pct_subestima + r.pct_alinhado / 2, f"{pt(r.pct_alinhado, 0)}%", ha="center", va="center", fontsize=10)
        ax.text(i, r.pct_subestima + r.pct_alinhado + r.pct_superestima / 2, f"{pt(r.pct_superestima, 0)}%", ha="center", va="center", color="white", fontsize=10, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(d.ano.astype(str))
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_ylim(0, 100)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=1)
    ttl(ax, "Autoavaliação (IAA) comparada ao desempenho (IDA), por ano (% dos alunos)")
    save(fig, "f04_iaa_ida.png")


def fig_ipp():
    d = pd.read_csv(A / "q6_ipp_defasagem.csv")
    d = d[d.faixa != "(teste)"]
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    niveis = [("Em fase", BLUE), ("Moderada", GRAY), ("Severa", RED)]
    anos = [2023, 2024, 2025]
    y0 = {a: i for i, a in enumerate(anos[::-1])}
    for k, (nivel, cor) in enumerate(niveis):
        for a in anos:
            r = d[(d.ano == a) & (d.faixa == nivel)].iloc[0]
            y = y0[a] + (1 - k) * 0.22
            ax.plot([r.ic95_inf, r.ic95_sup], [y, y], color=cor, lw=2, solid_capstyle="round")
            ax.plot(r.ipp_medio, y, "o", color=cor, ms=7, zorder=3)
            txt = pt(r.ipp_medio, 2) + (f"  (n={int(r.n)})" if r.n < 30 else "")
            ax.text(r.ic95_sup + 0.04, y, txt, va="center", fontsize=9.2, color=INK)
        ax.plot([], [], "o", color=cor, label=nivel)
    ax.set_yticks(list(y0.values()))
    ax.set_yticklabels([str(a) for a in y0])
    ax.set_xlim(6.0, 8.5)
    virgula(ax, "x", 1)
    ax.xaxis.grid(True, color=GRID, lw=0.7)
    ax.set_axisbelow(True)
    ax.set_xlabel("IPP médio (barra: intervalo de confiança de 95%)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3)
    ttl(ax, "IPP médio por nível de defasagem")
    save(fig, "f05_ipp_defasagem.png")


def fig_ipv():
    r = pd.read_csv(A / "q7_ipv_regressao.csv", index_col=0)
    c = pd.read_csv(A / "q7_ipv_corte_pv_por_ano.csv")
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.4, 3.0), gridspec_kw={"width_ratios": [1.2, 1]})
    comp = ["ipp", "ida", "ieg", "ian", "ips", "iaa"]
    vals = [r.loc[k, "beta_com_ipp"] for k in comp]
    y = np.arange(len(comp))[::-1]
    a.barh(y, vals, 0.55, color=[BLUE if v > 0.1 else GRAY for v in vals])
    for yi, v in zip(y, vals):
        a.text(v + (0.012 if v >= 0 else -0.012), yi, pt(v, 2), va="center", ha="left" if v >= 0 else "right", fontsize=9.5)
    a.set_yticks(y)
    a.set_yticklabels([k.upper() for k in comp])
    a.axvline(0, color=INK2, lw=0.8)
    a.set_xlim(-0.15, 0.62)
    a.set_xticks([])
    a.spines["bottom"].set_visible(False)
    ttl(a, "Peso de cada indicador no IPV")
    a.text(0.62, y[-1] - 0.9, f"R² = {pt(r.loc['R2', 'beta_com_ipp'], 2)}", fontsize=9.5, color=INK2, ha="right")
    x = np.arange(len(c))
    b.bar(x, c.pct_ipv_acima_do_corte, 0.55, color=BLUE)
    for i, v in enumerate(c.pct_ipv_acima_do_corte):
        b.text(i, v + 1, f"{pt(v)}%", ha="center", fontsize=9.5)
    b.set_xticks(x)
    b.set_xticklabels(c.ano.astype(str))
    b.set_yticks([])
    b.spines["left"].set_visible(False)
    b.set_ylim(0, 44)
    ttl(b, "Alunos com IPV ≥ 8,35 (%)")
    fig.tight_layout(w_pad=2)
    save(fig, "f06_ipv.png")


def fig_inde():
    d = pd.read_csv(A / "q8_decomposicao_inde.csv").rename(columns={"Unnamed: 0": "comp"}).sort_values("pct_do_gap")
    fig, ax = plt.subplots(figsize=(6.4, 3.1))
    cores = [BLUE if c in ("ida", "ieg", "ipv") else GRAY for c in d.comp]
    ax.barh([c.upper() for c in d.comp], d.pct_do_gap, 0.6, color=cores)
    for i, v in enumerate(d.pct_do_gap):
        ax.text(v + 0.5, i, f"{pt(v)}%", va="center", fontsize=9.5)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.set_xlim(0, 33)
    ttl(ax, "Parcela da diferença de INDE entre Topázio e Quartzo explicada por cada indicador")
    save(fig, "f07_decomposicao_inde.png")


def fig_risco():
    d = pd.read_csv(A / "q9_regra_faixas.csv")
    fig, ax = plt.subplots(figsize=(6.4, 3.1))
    faixas = ["Baixa", "Média", "Alta"]
    x = np.arange(3)
    w = 0.36
    tr = d[d.amostra.str.startswith("Treino")].set_index("faixa").loc[faixas]
    te = d[d.amostra.str.startswith("Teste")].set_index("faixa").loc[faixas]
    b1 = ax.bar(x - w / 2, tr.taxa_evento_pct, w, color=GRAY, label="Treino (2022 a 2024)")
    b2 = ax.bar(x + w / 2, te.taxa_evento_pct, w, color=BLUE, label="Teste (2024 para 2025)")
    for bars in (b1, b2):
        for r in bars:
            ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 0.7, f"{pt(r.get_height())}%", ha="center", fontsize=9.5)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{f}\n(teste: {int(te.loc[f, 'n'])} alunos)" for f in faixas], fontsize=9.5)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_ylim(0, 38)
    ax.legend(loc="upper left")
    ttl(ax, "Alunos que passam a Quartzo no ano seguinte, por faixa de prioridade (%)")
    save(fig, "f08_regra_risco.png")


def fig_pedras():
    d = pd.read_csv(A / "q10_pedras.csv")
    fig, ax = plt.subplots(figsize=(6.4, 3.1))
    x = np.arange(len(d))
    ax.bar(x, d.desce_pct, 0.5, color=RED, label="Desce de pedra", edgecolor="white", linewidth=1.2)
    ax.bar(x, d.permanece_pct, 0.5, bottom=d.desce_pct, color=LIGHT, label="Permanece", edgecolor="white", linewidth=1.2)
    ax.bar(x, d.sobe_pct, 0.5, bottom=d.desce_pct + d.permanece_pct, color=BLUE, label="Sobe de pedra", edgecolor="white", linewidth=1.2)
    for i, r in enumerate(d.itertuples()):
        ax.text(i, r.desce_pct / 2, f"{pt(r.desce_pct, 0)}%", ha="center", va="center", color="white", fontsize=10, fontweight="bold")
        ax.text(i, r.desce_pct + r.permanece_pct / 2, f"{pt(r.permanece_pct, 0)}%", ha="center", va="center", fontsize=10)
        ax.text(i, r.desce_pct + r.permanece_pct + r.sobe_pct / 2, f"{pt(r.sobe_pct, 0)}%", ha="center", va="center", color="white", fontsize=10, fontweight="bold")
        ax.text(i, 103, f"INDE {'+' if r.delta_inde_medio > 0 else '−'}{pt(abs(r.delta_inde_medio), 2)}", ha="center", va="bottom", fontsize=9.5, color=INK2)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{a} (n={n})" for a, n in zip(d.ano, d.pares)])
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_ylim(0, 112)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3)
    ttl(ax, "Movimento entre pedras dos mesmos alunos (% dos alunos) e variação média do INDE")
    save(fig, "f09_pedras_movimento.png")


def fig_defasagem2025():
    d = pd.read_csv(A / "q11_defasagem_2025.csv")
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    x = np.arange(len(d))
    w = 0.26
    series = [("delta_fase_efetiva", "Fase efetiva do aluno", BLUE), ("delta_fase_ideal", "Fase ideal para a idade", RED), ("delta_defasagem", "Defasagem (efetiva menos ideal)", TEAL)]
    for k, (col, nome, cor) in enumerate(series):
        bars = ax.bar(x + (k - 1) * w, d[col], w, color=cor, label=nome)
        for r in bars:
            v = r.get_height()
            ax.text(r.get_x() + r.get_width() / 2, v + (0.06 if v >= 0 else -0.06), ("+" if v > 0 else "−") + pt(abs(v), 2), ha="center", va="bottom" if v >= 0 else "top", fontsize=9)
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels([t.replace("->", " para ") for t in d.transicao])
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_ylim(-0.95, 3.3)
    ax.legend(loc="upper left")
    ttl(ax, "Variação média, em fases, dos mesmos alunos")
    save(fig, "f10_defasagem_2025.png")


def fig_instituicao():
    d = pd.read_csv(A / "q11_instituicao.csv")
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    x = np.arange(len(d))
    w = 0.34
    b1 = ax.bar(x - w / 2, d.ida_privada, w, color=BLUE, label="Escola privada")
    b2 = ax.bar(x + w / 2, d.ida_publica, w, color=GRAY, label="Escola pública")
    for bars in (b1, b2):
        for r in bars:
            ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 0.08, pt(r.get_height(), 2), ha="center", fontsize=9.5)
    for i, r in enumerate(d.itertuples()):
        ns = " (n.s.)" if r.mannwhitney_p > 0.05 else ""
        ax.text(i, 8.3, f"+{pt(r.diferenca, 2)}{ns}", ha="center", fontsize=9.5, color=INK2, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(d.ano.astype(str))
    ax.set_ylim(4.5, 8.8)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2)
    ttl(ax, "IDA médio por tipo de escola (diferença no alto; n.s.: não significativa)")
    save(fig, "f11_instituicao.png")


def fig_arquitetura():
    """Arquitetura da solução: camadas bronze, prata e ouro no Databricks e o consumo pelo dashboard, Genie e análise."""
    from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    ax.set_xlim(0, 14.8)
    ax.set_ylim(0, 7.8)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.05, 0.35), 5.35, 6.95, boxstyle="round,pad=0.02,rounding_size=0.15", fc="#FAF7F2", ec=GRAY, lw=1, ls=(0, (4, 3))))
    ax.text(0.25, 6.95, "Ambiente local (Python) e GitHub", fontsize=8.6, color=INK2, va="center")
    ax.add_patch(FancyBboxPatch((5.75, 0.35), 9.0, 6.95, boxstyle="round,pad=0.02,rounding_size=0.15", fc="#F4F6F8", ec=GRAY, lw=1, ls=(0, (4, 3))))
    ax.text(5.95, 6.95, "Databricks Free Edition (Unity Catalog: workspace.passos_magicos)", fontsize=8.6, color=INK2, va="center")

    def caixa(x, y, w, h, titulo, sub, cor):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc="white", ec=cor, lw=1.6))
        ax.text(x + w / 2, y + h * 0.66, titulo, ha="center", va="center", fontsize=9.2, fontweight="bold", color=INK)
        ax.text(x + w / 2, y + h * 0.3, sub, ha="center", va="center", fontsize=7.6, color=INK2, linespacing=1.2)

    def seta(x0, y0, x1, y1):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=11, lw=1.1, color=INK2))

    caixa(0.3, 3.2, 2.3, 1.5, "Bronze", "base PEDE (xlsx)\n4 abas originais", "#8C6D46")
    caixa(2.9, 3.2, 2.3, 1.5, "pede_prep.py", "tratamento, vínculo\ne qualidade", GRAY)
    caixa(2.9, 0.9, 2.3, 1.5, "Análise Python", "11 perguntas,\ngráficos e testes", GRAY)
    caixa(6.05, 3.2, 2.4, 1.5, "Prata", "silver_aluno_ano\n4.091 linhas", BLUE)
    caixa(8.85, 3.2, 2.4, 1.5, "Ouro", "9 views SQL\n115 descrições", TEAL)
    caixa(11.75, 5.2, 2.8, 1.3, "AI/BI Dashboard", "4 páginas, 3 filtros", RED)
    caixa(11.75, 3.3, 2.8, 1.3, "Genie", "8 tabelas, 16 testes", RED)
    caixa(11.75, 1.4, 2.8, 1.3, "SQL Editor", "validação e testes", RED)
    seta(2.6, 3.95, 2.9, 3.95)
    seta(5.2, 3.95, 6.05, 3.95)
    seta(8.45, 3.95, 8.85, 3.95)
    seta(11.25, 4.3, 11.75, 5.6)
    seta(11.25, 3.95, 11.75, 3.95)
    seta(11.25, 3.6, 11.75, 2.2)
    seta(4.05, 3.2, 4.05, 2.4)
    save(fig, "f00_arquitetura.png")


def tira_faixa_amarela(origem, destino):
    """Remove a faixa amarela de aviso do console nas capturas de tela (linhas predominantemente amarelas)."""
    im = Image.open(origem).convert("RGB")
    arr = np.asarray(im).astype(int)
    amarelo = (arr[:, :, 0] > 200) & (arr[:, :, 1] > 150) & (arr[:, :, 2] < 130)
    linhas = amarelo.mean(axis=1) > 0.35
    if not linhas.any():
        im.save(destino)
        return
    ys = np.where(linhas)[0]
    top, bot = max(ys.min() - 1, 0), min(ys.max() + 2, arr.shape[0])
    novo = np.vstack([arr[:top], arr[bot:]]).astype("uint8")
    Image.fromarray(novo).save(destino)


if __name__ == "__main__":
    for f in (fig_arquitetura, fig_defasagem, fig_ida, fig_ieg, fig_iaa, fig_ipp, fig_ipv, fig_inde, fig_risco, fig_pedras, fig_defasagem2025, fig_instituicao):
        f()
    tira_faixa_amarela(EV / "dashboard_publicado.jpg", OUT / "t01_dashboard_publicado.png")
    tira_faixa_amarela(EV / "genie_benchmark_run4_16de16_100pct.jpg", OUT / "t02_genie_benchmark_run4.png")
    tira_faixa_amarela(EV / "databricks_validacao_prata_v2.jpg", OUT / "t03_validacao_prata_databricks.png")
    tira_faixa_amarela(EV / "databricks_catalogo_tabelas_views.jpg", OUT / "t04_catalogo_databricks.png")
    print("figuras em", OUT)
