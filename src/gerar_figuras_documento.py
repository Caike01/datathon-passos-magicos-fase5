"""Gera as figuras do documento completo (docs/figuras_documento/).

fig_00_fluxo_solucao   diagrama do fluxo da solução, com o número de cada etapa
fig_01_prata_perfil    perfil da camada prata: registros por ano e grupo, vínculo de 2025, resultado das verificações
fig_02_testes_ouro     saída do teste da camada ouro (tests/test_gold_sqlite.py), renderizada como captura de terminal
fig_07_slides          miniaturas dos 17 slides de apoio (precisa das imagens exportadas por apresentacao/exportar.ps1 -Imagens <pasta>)
fig_07_relatorio       miniaturas das páginas do documento de entrega (lê relatorio/Datathon_Fase5_Passos_Magicos.pdf; requer pymupdf)

Uso: python src/gerar_figuras_documento.py [--slides <pasta com slide-01.png ...>] [--relatorio]
A figura 01 lê data/derived/silver_aluno_ano.csv (local, não versionado); se o arquivo não existir, ela é pulada.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "docs" / "figuras_documento"
SAIDA.mkdir(parents=True, exist_ok=True)

AZUL, LARANJA, AQUA, VIOLETA = "#2a78d6", "#eb6834", "#1baf7a", "#4a3aa7"
TEXTO, TEXTO2, GRADE = "#0b0b0b", "#52514e", "#e1e0d9"
plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10, "axes.edgecolor": GRADE, "axes.labelcolor": TEXTO2,
                     "xtick.color": TEXTO2, "ytick.color": TEXTO2, "axes.spines.top": False, "axes.spines.right": False})


def fluxo():
    fig, ax = plt.subplots(figsize=(14, 6.4))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 6.7)
    ax.axis("off")

    def caixa(x, y, w, h, titulo, sub, cor, etapa):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc="#ffffff", ec=cor, lw=1.8))
        ax.text(x + w / 2, y + h * 0.64, titulo, ha="center", va="center", fontsize=10.5, fontweight="bold", color=TEXTO)
        ax.text(x + w / 2, y + h * 0.30, sub, ha="center", va="center", fontsize=8.6, color=TEXTO2, linespacing=1.25)
        ax.add_patch(Circle((x + 0.02, y + h), 0.17, fc=cor, ec="white", lw=1.5, zorder=5))
        ax.text(x + 0.02, y + h, str(etapa), ha="center", va="center", fontsize=9, color="white", fontweight="bold", zorder=6)

    def seta(x0, y0, x1, y1):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=14, lw=1.4, color=TEXTO2, shrinkA=0, shrinkB=0))

    w, h = 2.3, 1.15
    caixa(0.2, 2.3, w, h, "Base PEDE", "xlsx 2022 a 2025 e\ndocumento PEDE (pdf)", AZUL, 0)
    caixa(3.1, 2.3, w, h, "Preparação", "src/pede_prep.py\nlimpeza, vínculo, sinalizadores", AZUL, 1)
    caixa(6.0, 2.3, w, h, "Camada prata", "silver_aluno_ano\n4.091 linhas, 1.964 alunos", AZUL, 1)
    caixa(8.9, 2.3, w, h, "Camada ouro (SQL)", "9 views no Databricks\n+ 115 descrições + testes", AQUA, "2-3")
    caixa(11.7, 3.95, 2.1, h, "Dashboard AI/BI", "4 páginas, 3 filtros", LARANJA, "5-6")
    caixa(11.7, 0.4, 2.1, h, "Genie", "16 benchmarks, 16 de 16", LARANJA, 4)
    caixa(6.0, 0.4, w, h, "Análise Python", "Q1 a Q11: tabelas e gráficos", VIOLETA, 6)
    caixa(9.1, 0.4, 1.9, h, "Documento", "de entrega (Fase 3)\ne slides de apoio", VIOLETA, 10)

    # faixa do GitHub e da entrega, com todo o material
    ax.add_patch(FancyBboxPatch((0.2, 5.3), 13.6, 0.8, boxstyle="round,pad=0.02,rounding_size=0.12", fc="#f4f3ef", ec=TEXTO2, lw=1.8, ls="--"))
    ax.text(7.0, 5.82, "GitHub e pasta de entrega", ha="center", va="center", fontsize=10.5, fontweight="bold", color=TEXTO)
    ax.text(7.0, 5.5, "código, SQL, documentação, evidências, apresentação, TXT de links e este documento", ha="center", va="center", fontsize=8.8, color=TEXTO2)
    ax.add_patch(Circle((0.22, 6.1), 0.17, fc=TEXTO2, ec="white", lw=1.5, zorder=5))
    ax.text(0.22, 6.1, "8", ha="center", va="center", fontsize=9, color="white", fontweight="bold", zorder=6)

    seta(2.5, 2.88, 3.1, 2.88)
    seta(5.4, 2.88, 6.0, 2.88)
    seta(8.3, 2.88, 8.9, 2.88)
    seta(10.9, 3.45, 12.2, 3.95)
    seta(10.9, 2.3, 12.2, 1.55)
    seta(7.15, 2.3, 7.15, 1.55)
    seta(8.3, 0.98, 9.1, 0.98)
    ax.text(7.0, 6.5, "Fluxo da solução (os números são as etapas da seção 4)", fontsize=11.5, fontweight="bold", color=TEXTO, ha="center")
    fig.savefig(SAIDA / "fig_00_fluxo_solucao.png", dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def prata():
    csv = RAIZ / "data" / "derived" / "silver_aluno_ano.csv"
    dq = RAIZ / "docs" / "dq_checks.csv"
    if not csv.exists():
        print("silver_aluno_ano.csv não encontrado; figura 01 pulada")
        return
    d = pd.read_csv(csv)
    c = pd.read_csv(dq)
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2), gridspec_kw={"width_ratios": [1.1, 1.2, 0.9]})

    ax = axs[0]
    t = d.groupby(["ano", "grupo_fase"]).size().unstack(fill_value=0)
    ordem = [("Regular", AZUL), ("Universitário", AQUA), ("Casa Mágica", LARANJA), ("Formado", VIOLETA)]
    base = pd.Series(0, index=t.index)
    for nome, cor in ordem:
        ax.bar(t.index.astype(str), t[nome], bottom=base, color=cor, label=nome, width=0.62, edgecolor="white", linewidth=1.2)
        base = base + t[nome]
    for i, v in enumerate(base):
        ax.text(i, v + 15, f"{v:,}".replace(",", "."), ha="center", fontsize=9, color=TEXTO)
    ax.set_title("Registros aluno-ano por ano e grupo", loc="left", fontsize=10.5, color=TEXTO, fontweight="bold")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_ylim(0, base.max() * 1.18)
    ax.yaxis.grid(True, color=GRADE)
    ax.set_axisbelow(True)

    ax = axs[1]
    v = d[d.ano == 2025]["vinculo_tipo"].value_counts()
    rot = {"inde_2024": "Ligado pelo INDE 2024", "novo_sem_historico": "Novo (sem histórico)", "ambiguo": "Ambíguo (tratado como novo)",
           "inde_2023": "Ligado pelo INDE 2023", "novo_sem_match": "Sem correspondência"}
    v = v.sort_values()
    ax.barh([rot.get(i, i) for i in v.index], v.values, color=AZUL, height=0.6)
    for i, x in enumerate(v.values):
        ax.text(x + 8, i, str(x), va="center", fontsize=9, color=TEXTO)
    ax.set_title("Como os alunos de 2025 foram ligados ao histórico", loc="left", fontsize=10.5, color=TEXTO, fontweight="bold")
    ax.set_xlim(0, v.max() * 1.15)
    ax.xaxis.grid(True, color=GRADE)
    ax.set_axisbelow(True)

    ax = axs[2]
    s = c["status"].value_counts()
    nomes = [("OK", "OK (passou)", AQUA), ("INFO", "INFO (informativo)", AZUL), ("ATENÇÃO", "ATENÇÃO (tratado)", LARANJA)]
    ax.barh([n[1] for n in nomes][::-1], [int(s.get(n[0], 0)) for n in nomes][::-1], color=[n[2] for n in nomes][::-1], height=0.6)
    for i, n in enumerate(nomes[::-1]):
        ax.text(int(s.get(n[0], 0)) + 0.6, i, str(int(s.get(n[0], 0))), va="center", fontsize=9, color=TEXTO)
    ax.set_title(f"Verificações de qualidade ({len(c)})", loc="left", fontsize=10.5, color=TEXTO, fontweight="bold")
    ax.set_xlim(0, s.max() * 1.2)
    ax.xaxis.grid(True, color=GRADE)
    ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(SAIDA / "fig_01_prata_perfil.png", dpi=170, facecolor="white")
    plt.close(fig)


def captura_terminal(titulo, linhas, destino):
    fonte = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 17)
    alt = 26
    larg = max(int(fonte.getlength(l)) for l in linhas + [titulo]) + 48
    img = Image.new("RGB", (max(larg, 900), alt * (len(linhas) + 3) + 24), "#0c0c0c")
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, img.width, 34], fill="#2b2b2b")
    dr.text((14, 7), titulo, font=fonte, fill="#d8d8d8")
    y = 48
    for l in linhas:
        cor = "#cccccc"
        if l.startswith("PASS"):
            dr.text((14, y), "PASS", font=fonte, fill="#16c60c")
            dr.text((14 + fonte.getlength("PASS"), y), l[4:], font=fonte, fill=cor)
        else:
            if l.startswith("RESULTADO"):
                cor = "#16c60c"
            dr.text((14, y), l, font=fonte, fill=cor)
        y += alt
    img.save(destino)


def testes():
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, str(RAIZ / "tests" / "test_gold_sqlite.py")], capture_output=True, env=env, cwd=RAIZ)
    linhas = r.stdout.decode("utf-8", "replace").replace("\r", "").split("\n")
    linhas = [l.rstrip() for l in linhas if l.strip()]
    captura_terminal("> python tests/test_gold_sqlite.py", linhas, SAIDA / "fig_02_testes_ouro.png")


def slides(pasta):
    arqs = sorted(Path(pasta).glob("slide-*.png"))
    if not arqs:
        print("imagens dos slides não encontradas; figura 07 pulada")
        return
    w = 560
    ims = [Image.open(a).convert("RGB") for a in arqs]
    ims = [i.resize((w, int(i.height * w / i.width)), Image.LANCZOS) for i in ims]
    cols, gap = 3, 12
    linhas = (len(ims) + cols - 1) // cols
    h = ims[0].height
    folha = Image.new("RGB", (cols * w + (cols + 1) * gap, linhas * h + (linhas + 1) * gap), "#e9e8e4")
    for k, im in enumerate(ims):
        folha.paste(im, (gap + (k % cols) * (w + gap), gap + (k // cols) * (h + gap)))
    folha.save(SAIDA / "fig_07_slides.png")


def relatorio_paginas():
    import pymupdf  # opcional: só necessário para esta figura

    pdf = RAIZ / "relatorio" / "Datathon_Fase5_Passos_Magicos.pdf"
    if not pdf.exists():
        print("PDF do relatório não encontrado; figura 07 do relatório pulada")
        return
    doc = pymupdf.open(pdf)
    ims = []
    for pg in doc:
        pm = pg.get_pixmap(dpi=50)
        ims.append(Image.frombytes("RGB", (pm.width, pm.height), pm.samples))
    w, h = ims[0].size
    cols, gap = 7, 10
    linhas = (len(ims) + cols - 1) // cols
    folha = Image.new("RGB", (cols * w + (cols + 1) * gap, linhas * h + (linhas + 1) * gap), "#e9e8e4")
    for k, im in enumerate(ims):
        folha.paste(im, (gap + (k % cols) * (w + gap), gap + (k // cols) * (h + gap)))
    folha.save(SAIDA / "fig_07_relatorio.png")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--slides", default="")
    ap.add_argument("--relatorio", action="store_true")
    a = ap.parse_args()
    fluxo()
    prata()
    testes()
    if a.slides:
        slides(a.slides)
    if a.relatorio:
        relatorio_paginas()
    print("figuras em", SAIDA)
