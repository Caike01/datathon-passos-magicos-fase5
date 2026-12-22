"""Gera a apresentação gerencial (PPTX) a partir das tabelas de docs/analise/.

Uso:  python src/gerar_apresentacao.py      (requer: python src/analise.py)
Saída: apresentacao/Passos_Magicos_Datathon_Fase5.pptx
Gráficos nativos (editáveis no PowerPoint); os números dos gráficos vêm dos CSVs da análise.
O PDF é exportado pelo PowerPoint (ver apresentacao/exportar.ps1).

Padrão visual institucional: fundo branco, uma só família de fonte, paleta contida (azul, vermelho de alerta e cinzas),
tabelas com linhas finas, sem cartões, círculos ou ornamentos. Para incluir os nomes na capa, preencha INTEGRANTES.
"""
from pathlib import Path

import pandas as pd
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION
from pptx.enum.shapes import MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "docs" / "analise"
OUT = ROOT / "apresentacao"
OUT.mkdir(exist_ok=True)
EV = ROOT / "evidencias"

INTEGRANTES = []  # nomes do grupo; se vazio, a capa não mostra a linha de integrantes

# paleta (azul e vermelho validados para daltonismo e contraste; cinzas só como contexto)
BLUE, RED, TEAL = RGBColor(0x2B, 0x6C, 0xB0), RGBColor(0xC2, 0x46, 0x2B), RGBColor(0x0E, 0x93, 0x84)
TITLE, INK, INK2, MUTED = RGBColor(0x1B, 0x2A, 0x3B), RGBColor(0x1F, 0x29, 0x33), RGBColor(0x52, 0x60, 0x6D), RGBColor(0x7B, 0x87, 0x94)
RULE, GRAY, LIGHT, WHITE = RGBColor(0xCB, 0xD2, 0xD9), RGBColor(0xAE, 0xB6, 0xBF), RGBColor(0xDD, 0xE2, 0xE7), RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Calibri"
MARGIN, WIDTH = 0.7, 11.93  # margem esquerda e largura útil (polegadas)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
prs.core_properties.title = "Passos Mágicos: o que os dados mostram e onde agir"
prs.core_properties.subject = "Datathon PosTech Fase 5"
prs.core_properties.author = "Caike01"
prs.core_properties.last_modified_by = "Caike01"
prs.core_properties.comments = ""
LAYOUT = prs.slide_layouts[5]  # Title Only
N = {"i": 0}
BRAND = "Associação Passos Mágicos  |  Datathon PosTech, Fase 5"


# ----------------------------------------------------------------------------------------------- helpers
def runs(text, size=14, bold=False, color=INK, italic=False):
    return [(text, dict(size=size, bold=bold, color=color, italic=italic))]


def add_paras(tf, paras):
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        d = p if isinstance(p, dict) else {"runs": p}
        para.alignment = d.get("align", PP_ALIGN.LEFT)
        para.space_after = Pt(d.get("after", 0))
        if d.get("line"):
            para.line_spacing = d["line"]
        if d.get("bullet"):
            pPr = para._p.get_or_add_pPr()
            pPr.set("marL", str(int(Inches(0.2))))
            pPr.set("indent", str(-int(Inches(0.2))))
            bu = etree.SubElement(pPr, qn("a:buChar"))
            bu.set("char", "•")
        for text, o in d["runs"]:
            r = para.add_run()
            r.text = text
            f = r.font
            f.name, f.size, f.bold, f.italic = FONT, Pt(o["size"]), o["bold"], o["italic"]
            f.color.rgb = o["color"]


def tb(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP, name=None):
    s = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    add_paras(tf, paras)
    if name:
        s.name = name
    return s


def hline(slide, x, y, w, color=RULE, width=0.75, name="Linha"):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(y), Inches(x + w), Inches(y))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    etree.SubElement(c._element.spPr, qn("a:effectLst"))  # sem sombra
    c.name = name
    return c


def vline(slide, x, y, h, color=RULE, width=0.75):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x), Inches(y), Inches(x), Inches(y + h))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    etree.SubElement(c._element.spPr, qn("a:effectLst"))  # sem sombra
    c.name = "Linha vertical"
    return c


def bullet_paras(items, size=14, color=INK, after=6):
    return [{"runs": runs(t, size, color=color), "after": after, "bullet": True} for t in items]


def new_slide(kicker, title, source=None, notes=""):
    s = prs.slides.add_slide(LAYOUT)
    N["i"] += 1
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(MARGIN), Inches(0.72), Inches(WIDTH), Inches(0.85)
    tf = t.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.text = ""
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = title
    r.font.name, r.font.size, r.font.bold = FONT, Pt(25), True
    r.font.color.rgb = TITLE
    tb(s, MARGIN, 0.38, 8, 0.25, [runs(kicker.upper(), 10.5, True, BLUE)], name="Seção")
    hline(s, MARGIN, 1.66, WIDTH, RULE, 1.0, "Linha do título")
    if source:
        tb(s, MARGIN, 6.68, WIDTH - 0.6, 0.25, [runs(source, 10, color=MUTED)], name="Fonte")
    hline(s, MARGIN, 7.0, WIDTH, RULE, 0.5, "Linha do rodapé")
    tb(s, MARGIN, 7.08, 8, 0.22, [runs(BRAND, 9.5, color=MUTED)], name="Rodapé")
    tb(s, 12.0, 7.08, 0.63, 0.22, [{"runs": runs(str(N["i"]), 9.5, color=MUTED), "align": PP_ALIGN.RIGHT}], name="Número do slide")
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def figure(slide, x, y, w, number, label, color=BLUE, num_size=30, label_size=13, label_h=0.8):
    """Número em destaque com legenda, separado por uma linha fina (sem cartão)."""
    hline(slide, x, y, w, RULE, 0.75)
    tb(slide, x, y + 0.1, w, 0.6, [runs(number, num_size, True, color)])
    tb(slide, x, y + 0.1 + num_size * 1.28 / 72, w, label_h, [runs(label, label_size, color=INK2)])


def chart_title(slide, x, y, w, text, sub=None):
    paras = [{"runs": runs(text, 13, True, INK), "after": 1}]
    if sub:
        paras.append(runs(sub, 11.5, color=MUTED))
    tb(slide, x, y, w, 0.5, paras)


def style_chart(chart, legend=False, labels=True, fmt="0.0", pos=None, gap=60, overlap=None, show_axis=False, vmin=None, vmax=None, label_size=12):
    chart.font.name, chart.font.size = FONT, Pt(12)
    chart.font.color.rgb = INK2
    chart.has_title = False
    chart.has_legend = legend
    if legend:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        chart.legend.font.size = Pt(12)
        chart.legend.font.color.rgb = INK2
    plot = chart.plots[0]
    if hasattr(plot, "gap_width"):
        plot.gap_width = gap
    if overlap is not None:
        plot.overlap = overlap
    if labels:
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.number_format, dl.number_format_is_linked = fmt, False
        dl.font.size, dl.font.color.rgb, dl.font.name = Pt(label_size), INK, FONT
        if pos is not None:
            dl.position = pos
    va, ca = chart.value_axis, chart.category_axis
    va.has_major_gridlines = show_axis
    if show_axis:
        va.major_gridlines.format.line.color.rgb = LIGHT
        va.major_gridlines.format.line.width = Pt(0.5)
        va.format.line.fill.background()
        va.tick_labels.font.size, va.tick_labels.font.color.rgb = Pt(11.5), MUTED
    va.visible = show_axis
    if vmin is not None:
        va.minimum_scale = vmin
    if vmax is not None:
        va.maximum_scale = vmax
    ca.has_major_gridlines = False
    ca.format.line.color.rgb = GRAY
    ca.tick_labels.font.size, ca.tick_labels.font.color.rgb = Pt(12), INK2


def color_series(chart, colors, gap_line=True):
    for s, c in zip(chart.plots[0].series, colors):
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = c
        if gap_line:
            s.format.line.color.rgb = WHITE
            s.format.line.width = Pt(1.25)


def clean_table(slide, rows, x, y, widths, row_h, size=13, head_size=12.5, center_from=None, bold_cells=(), head_h=None):
    """Tabela institucional: sem preenchimento, cabeçalho com filete escuro, linhas finas entre as linhas."""
    gf = slide.shapes.add_table(len(rows), len(widths), Inches(x), Inches(y), Inches(sum(widths)), Inches(row_h * len(rows)))
    tbl = gf.table
    sid = tbl._tbl.tblPr.find(qn("a:tableStyleId"))
    if sid is not None:
        sid.text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"  # sem estilo e sem grade
    for j, w in enumerate(widths):
        tbl.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches((head_h or row_h) if i == 0 else row_h)
        for j, text in enumerate(row):
            c = tbl.cell(i, j)
            c.margin_left, c.margin_right, c.margin_top, c.margin_bottom = Inches(0.06 if j == 0 else 0.1), Inches(0.08), Inches(0.05), Inches(0.05)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.background()
            tf = c.text_frame
            tf.word_wrap = True
            r = tf.paragraphs[0].add_run()
            r.text = text
            r.font.name = FONT
            r.font.size = Pt(head_size if i == 0 else size)
            r.font.bold = i == 0 or (i, j) in bold_cells
            r.font.color.rgb = TITLE if i == 0 else INK
            if center_from is not None and j >= center_from:
                tf.paragraphs[0].alignment = PP_ALIGN.CENTER
            ln = etree.Element(qn("a:lnB"))
            last = i == len(rows) - 1
            ln.set("w", str(int(Pt(1.5 if i == 0 else (1.0 if last else 0.5)))))
            sf = etree.SubElement(ln, qn("a:solidFill"))
            clr = etree.SubElement(sf, qn("a:srgbClr"))
            clr.set("val", "1B2A3B" if (i == 0 or last) else "CBD2D9")
            c._tc.get_or_add_tcPr().insert(0, ln)
    return tbl


# ----------------------------------------------------------------------------------------------- dados
q2 = pd.read_csv(A / "q2_ida_ano.csv")
q3 = pd.read_csv(A / "q3_quartis_ieg.csv")
q4 = pd.read_csv(A / "q4_iaa_ida.csv")
q4 = q4[q4.sem_iaa_zero]
q8 = pd.read_csv(A / "q8_decomposicao_inde.csv").rename(columns={"Unnamed: 0": "comp"}).sort_values("pct_do_gap", ascending=False)
q9 = pd.read_csv(A / "q9_regra_faixas.csv")
q9t = q9[q9.amostra.str.startswith("Teste")].set_index("faixa").loc[["Baixa", "Média", "Alta"]]
q10 = pd.read_csv(A / "q10_pedras.csv")
q11 = pd.read_csv(A / "q11_defasagem_2025.csv")
SRC = "Fonte: base PEDE 2022 a 2025, grupo regular. Elaboração própria"

# ============================================================================================= 1. capa
s = prs.slides.add_slide(LAYOUT)
N["i"] += 1
tb(s, 0.9, 0.8, 8, 0.3, [runs("ASSOCIAÇÃO PASSOS MÁGICOS", 12, True, BLUE)], name="Instituição")
t = s.shapes.title
t.left, t.top, t.width, t.height = Inches(0.9), Inches(2.3), Inches(10.6), Inches(1.9)
t.text_frame.word_wrap = True
t.text_frame.margin_left = t.text_frame.margin_top = t.text_frame.margin_right = t.text_frame.margin_bottom = 0
t.text_frame.vertical_anchor = MSO_ANCHOR.TOP
p = t.text_frame.paragraphs[0]
p.alignment = PP_ALIGN.LEFT
r = p.add_run()
r.text = "O que os dados mostram e onde agir"
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(42), True, TITLE
tb(s, 0.9, 3.35, 10.6, 0.9, [runs("Análise da base PEDE de 2022 a 2025: desempenho, engajamento, defasagem e risco", 20, color=INK2)])
hline(s, 0.9, 4.55, 11.5, RULE, 1.0)
meta = [{"runs": runs("Datathon PosTech, Fase 5", 15, True, INK), "after": 3}, {"runs": runs("Dezembro de 2026", 14, color=INK2), "after": 10}]
if INTEGRANTES:
    meta.append(runs("Integrantes: " + ", ".join(INTEGRANTES), 14, color=INK2))
tb(s, 0.9, 4.85, 11.5, 1.5, meta)
s.notes_slide.notes_text_frame.text = ("Abertura. A apresentação responde às 11 perguntas do Datathon com a base PEDE de 2022 a 2025 e mostra como a gestão pode usar o dashboard e a Genie.")

# ============================================================================================= 2. conclusões
s = new_slide("Resumo", "Principais conclusões", SRC, notes=(
    "Resumo executivo. Se houver só um minuto: o IDA caiu em 2024 e 2025 nos mesmos alunos; o engajamento é o sinal mais forte; a defasagem de 2025 não é comparável com a dos anos anteriores "
    "porque a numeração das fases mudou; uma regra simples de quatro sinais já prioriza 260 alunos; e não há como atribuir ao programa mudanças nos alunos com os dados atuais."))
msgs = [("O desempenho acadêmico (IDA) caiu em 2024 e 2025", "Queda de 0,45 e 0,59 ponto nos mesmos alunos: duas quedas seguidas, ambas estatisticamente significativas."),
        ("O engajamento (IEG) é o indicador mais associado a bons resultados", "No quarto mais engajado, 58% dos alunos estão em Topázio e nenhum em Quartzo."),
        ("A defasagem de 2025 não é comparável com a dos anos anteriores", "A numeração das fases mudou; a defasagem severa foi de 0,3% para 7,2% sem evidência de piora real."),
        ("Uma regra simples identifica quem precisa de acompanhamento", "157 alunos em prioridade alta e 103 em média em 2025; cerca de 30% deles passam a Quartzo."),
        ("Os dados não mostram evolução do aluno dentro do programa", "O INDE dos mesmos alunos fica estável; sem grupo de controle, não é possível atribuir resultados ao programa.")]
for i, (h, d) in enumerate(msgs):
    y = 1.9 + i * 0.93
    tb(s, MARGIN, y + 0.02, 0.5, 0.5, [runs(str(i + 1), 22, True, BLUE)])
    tb(s, 1.35, y, WIDTH - 0.65, 0.8, [{"runs": runs(h, 18, True, TITLE), "after": 2}, runs(d, 14, color=INK2)])
    if i < len(msgs) - 1:
        hline(s, MARGIN, y + 0.84, WIDTH, RULE, 0.5)

# ============================================================================================= 3. base e preparação
s = new_slide("Contexto", "Base de dados e preparação", "Fonte: base PEDE 2022 a 2025; camadas prata e ouro no Databricks. Elaboração própria", notes=(
    "A base tem 4.091 registros aluno-ano, 1.964 alunos distintos; 3.871 registros são do grupo regular, que é o usado nas médias e comparações. "
    "O RA foi renumerado em 2025, então o vínculo com os anos anteriores foi refeito pelo INDE histórico e validado cruzadamente em 100% dos casos checados. "
    "Casa Mágica, Universitário e Formado ficam fora das médias por fase porque têm metodologia própria ou não têm indicadores."))
for i, (n, l) in enumerate([("4.091", "registros aluno-ano"), ("1.964", "alunos distintos"), ("4", "anos (2022 a 2025)"), ("3.871", "registros do grupo regular")]):
    figure(s, MARGIN + i * 3.03, 1.95, 2.8, n, l, label_h=0.4)
tb(s, MARGIN, 3.45, 8, 0.3, [runs("Fluxo dos dados", 14, True, INK)])
steps = [("Base PEDE", "Quatro abas do Excel, uma por ano, e o documento oficial de indicadores."),
         ("Databricks", "Camada prata (uma linha por aluno e ano) e camada ouro (9 views), com 115 campos descritos."),
         ("Dashboard", "Quatro páginas e três filtros: gênero, ano e tipo de instituição."),
         ("Genie", "Consultas em linguagem natural sobre 8 views, validadas em 16 perguntas."),
         ("Decisão", "Regra de prioridade e recomendações para a gestão.")]
for i, (a, b) in enumerate(steps):
    x = MARGIN + i * 2.42
    hline(s, x, 3.85, 2.25, TITLE, 1.25)
    tb(s, x, 3.95, 2.25, 1.5, [{"runs": runs(f"{i + 1}. {a}", 14.5, True, TITLE), "after": 3}, runs(b, 12.5, color=INK2)])
tb(s, MARGIN, 5.45, 8, 0.3, [runs("Cuidados com os dados", 14, True, INK)])
tb(s, MARGIN, 5.8, WIDTH, 0.85, bullet_paras([
    "O RA foi renumerado em 2025. O vínculo com os anos anteriores foi refeito pelo INDE histórico e conferido em 498 de 498 e 329 de 329 casos cruzados.",
    "As pedras seguem os cortes 6, 7 e 8 observados na base, e não os do documento. São faixas de INDE, não fases do programa."], 12.5, after=3))

# ============================================================================================= 4. IDA
s = new_slide("Resultados da análise", "Desempenho acadêmico (IDA): queda em 2024 e 2025 entre os mesmos alunos", SRC + " (pergunta 2)", notes=(
    "O IDA médio foi 6,09, 6,66, 6,38 e 5,94. A alta de 2023 na média, de 0,57 ponto, é quase toda efeito de composição: entre os mesmos alunos a variação foi +0,12, sem significância. "
    "Em 2024 e 2025 os mesmos alunos pioram, com significância, duas transições seguidas. Por fase, só 3 de 8 mantiveram o sinal entre as duas primeiras transições, então a oscilação por fase é em grande parte ruído. "
    "A causa da queda de 2025 não pode ser separada da reestruturação das fases com estes dados."))
chart_title(s, MARGIN, 1.9, 7.3, "IDA médio por ano", "Escala de 0 a 10; eixo iniciado em 5,5")
cd = CategoryChartData()
cd.categories = [str(a) for a in q2.ano]
cd.add_series("IDA médio", list(q2.ida_medio))
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(MARGIN), Inches(2.5), Inches(7.3), Inches(3.4), cd)
ch = gf.chart
style_chart(ch, fmt="0.00", pos=XL_LABEL_POSITION.ABOVE, show_axis=True, vmin=5.5, vmax=7.0)
ser = ch.plots[0].series[0]
ser.smooth = False
ser.format.line.color.rgb, ser.format.line.width = BLUE, Pt(2.5)
ser.marker.style, ser.marker.size = XL_MARKER_STYLE.CIRCLE, 9
ser.marker.format.fill.solid()
ser.marker.format.fill.fore_color.rgb = BLUE
ser.marker.format.line.color.rgb = WHITE
ch.value_axis.major_unit = 0.5
tb(s, MARGIN, 5.98, 7.3, 0.5, [runs("A alta de 2023 na média (+0,57) é efeito de composição da base; entre os mesmos alunos a variação foi de +0,12.", 12.5, color=INK2)])
tb(s, 8.5, 1.9, 4.1, 0.3, [runs("Variação do IDA dos mesmos alunos", 13, True, INK)])
for i, (n, l, c) in enumerate([("+0,12", "2023: sem diferença estatística (47% melhoraram)", BLUE),
                               ("−0,45", "2024: queda significativa (42% melhoraram)", RED),
                               ("−0,59", "2025: nova queda significativa (33% melhoraram)", RED)]):
    figure(s, 8.5, 2.3 + i * 1.4, 4.1, n, l, c, label_h=0.5)

# ============================================================================================= 5. IEG
s = new_slide("Resultados da análise", "Engajamento (IEG): quanto maior, mais Topázio e menos Quartzo", SRC + " (pergunta 3). Associação, não causalidade", notes=(
    "Dividimos os alunos em quartis de IEG dentro de cada ano. No quartil menos engajado, 38% estão em Quartzo e 0,8% em Topázio; no mais engajado, 0% em Quartzo e 58% em Topázio. "
    "A correlação do IEG com o IDA é de 0,45 a 0,60 por ano. Um indicador alto sozinho não basta: IDA alto e IEG alto juntos levam 65% a Topázio. "
    "Cuidado: o IEG pesa 0,2 no INDE, então parte da relação com a pedra é aritmética, e o IEG de 2024 parece ter sido calculado de outro modo."))
chart_title(s, MARGIN, 1.9, 7.4, "Alunos em cada pedra, por quartil de engajamento (%)", "Quartis de IEG calculados dentro de cada ano")
cd = CategoryChartData()
cd.categories = list(q3.q_ieg)
cd.add_series("Topázio", [round(v, 1) for v in q3.pct_topazio])
cd.add_series("Quartzo", [round(v, 1) for v in q3.pct_quartzo])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(MARGIN), Inches(2.55), Inches(7.4), Inches(4.0), cd)
style_chart(gf.chart, legend=True, fmt='0"%"', pos=XL_LABEL_POSITION.OUTSIDE_END, gap=60, overlap=-5)
color_series(gf.chart, [BLUE, RED])
figure(s, 8.6, 1.95, 4.0, "65%", "estão em Topázio entre quem tem IDA ≥ 7 e IEG ≥ 8,5 (1.223 alunos)", BLUE, label_h=0.6)
figure(s, 8.6, 3.5, 4.0, "31%", "estão em Quartzo entre quem tem IDA e IEG baixos (1.306 alunos)", RED, label_h=0.6)
tb(s, 8.6, 5.15, 4.0, 1.3, [runs("A correlação do IEG com o IDA é de 0,45 a 0,60 por ano. Um indicador alto isolado não basta para chegar ao Topázio.", 13, color=INK2)])

# ============================================================================================= 6. decomposição do INDE
s = new_slide("Resultados da análise", "Composição da diferença de INDE entre Topázio e Quartzo", SRC + " (pergunta 8), 2023 a 2025", notes=(
    "O INDE é uma soma ponderada, então correlacionar os componentes com ele é em parte aritmético. Por isso decompusemos a diferença de INDE entre Topázio e Quartzo, 3,10 pontos, "
    "na contribuição de cada componente: peso vezes diferença de médias. IDA responde por 28%, IEG por 21% e IPV por 18%. As combinações mais favoráveis juntam desempenho e engajamento altos."))
chart_title(s, MARGIN, 1.9, 7.4, "Parcela da diferença de INDE explicada por cada componente (%)")
cd = CategoryChartData()
cd.categories = [c.upper() for c in q8.comp]
cd.add_series("Parcela da diferença", list(q8.pct_do_gap))
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(MARGIN), Inches(2.3), Inches(7.4), Inches(4.3), cd)
style_chart(gf.chart, fmt='0"%"', pos=XL_LABEL_POSITION.OUTSIDE_END, gap=45)
gf.chart.category_axis.reverse_order = True
gf.chart.category_axis.tick_labels.font.size = Pt(13)
color_series(gf.chart, [BLUE], gap_line=False)
for i in (3, 4, 5, 6):
    pt = gf.chart.plots[0].series[0].points[i]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = GRAY
figure(s, 8.6, 1.95, 4.0, "3,10", "pontos de INDE separam, em média, Topázio de Quartzo", BLUE, label_h=0.6)
figure(s, 8.6, 3.5, 4.0, "67%", "dessa diferença vêm de IDA, IEG e IPV somados", BLUE, label_h=0.6)
tb(s, 8.6, 5.15, 4.0, 1.4, [runs("Como o INDE é a soma ponderada dos componentes, a análise mede a contribuição de cada um (peso vezes diferença de médias) em vez de correlacioná-los com o índice.", 13, color=INK2)])

# ============================================================================================= 7. IAA
s = new_slide("Resultados da análise", "Autoavaliação (IAA): fraca relação com o IDA e tendência a superestimar", SRC + " (pergunta 4), sem registros com IAA igual a 0", notes=(
    "A correlação entre IAA e IDA é fraca, de 0,11 a 0,15. A autoavaliação fica mais de 2 pontos acima do IDA em 55%, 46%, 52% e 61% dos alunos nos quatro anos, e só 0,4% a 1,3% ficam mais de 2 pontos abaixo. "
    "IAA e IDA vêm de instrumentos diferentes, então a diferença de nível não é, sozinha, superestimação; o que chama atenção é a baixa correlação e o grupo com autoavaliação alta e notas baixas. "
    "Em 2023, 190 alunos têm IAA igual a zero, provável não resposta codificada como zero; sem excluí-los, 2023 pareceria ter 21% de subestimação."))
chart_title(s, MARGIN, 1.9, 7.4, "IAA em relação ao IDA, por ano (% dos alunos)")
cd = CategoryChartData()
cd.categories = [str(a) for a in q4.ano]
cd.add_series("Subestima (IAA mais de 2 pontos abaixo do IDA)", list(q4.pct_subestima))
cd.add_series("Alinhada (diferença de até 2 pontos)", list(q4.pct_alinhado))
cd.add_series("Superestima (IAA mais de 2 pontos acima do IDA)", list(q4.pct_superestima))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED_100, Inches(MARGIN), Inches(2.3), Inches(7.4), Inches(4.3), cd)
style_chart(gf.chart, legend=True, labels=False, gap=55, overlap=100)
color_series(gf.chart, [BLUE, LIGHT, RED])
for k in (1, 2):
    dl = gf.chart.plots[0].series[k].data_labels
    dl.show_value, dl.number_format, dl.number_format_is_linked, dl.position = True, '0"%"', False, XL_LABEL_POSITION.CENTER
    dl.font.size, dl.font.color.rgb, dl.font.name = Pt(12.5), (INK if k == 1 else WHITE), FONT
figure(s, 8.6, 1.95, 4.0, "0,11 a 0,15", "correlação entre IAA e IDA, por ano: fraca", BLUE, 28, label_h=0.5)
figure(s, 8.6, 3.35, 4.0, "28,5%", "declaram IAA ≥ 8 com IDA < 6; o inverso ocorre em 0,1%", RED, label_h=0.6)
figure(s, 8.6, 4.8, 4.0, "190", "alunos de 2023 com IAA = 0 (20%), provável não resposta", RED, label_h=0.6)

# ============================================================================================= 8. IPP, IPV, IPS
s = new_slide("Resultados da análise", "Avaliações da equipe: IPP e IPV se movem juntas; IPS não", SRC + " (perguntas 5, 6 e 7)", notes=(
    "IPP: o psicopedagógico é mais alto para alunos em fase em todos os anos, com correlação de 0,17 a 0,28 com a defasagem, e há de 76 a 158 alunos por ano em situações divergentes que merecem análise de caso. "
    "IPV: segue o IPP, o IDA e o IEG, com R2 de 0,63. Em 2022 o ponto de virada equivale a IPV de pelo menos 8,35; aplicado aos outros anos, o corte daria 13%, 35%, 16% e 27%, o que indica calibração instável. "
    "IPS: sem associação com mudanças de desempenho ou engajamento; mudou 1 ponto ou mais em 64% dos alunos, com poucos valores distintos, o que sugere ruído."))
cols = [("IPP", "psicopedagógico", "0,17 a 0,28", "correlação com a defasagem, nos três anos", BLUE,
         ["IPP médio de quem está em fase: 7,67 a 7,94; em defasagem severa em 2025: 6,83.",
          "Por ano, 76 a 105 alunos em fase têm IPP baixo e 122 a 158 alunos defasados têm IPP alto."]),
        ("IPV", "ponto de virada", "R² de 0,63", "do IPV explicado por IPP, IDA, IEG, IAN, IPS e IAA", BLUE,
         ["Em 2022, o ponto de virada equivale a IPV a partir de cerca de 8,35 (113 alunos).",
          "Esse corte daria 13%, 35%, 16% e 27% nos quatro anos: o IPV não tem calibração estável."]),
        ("IPS", "psicossocial", "até 0,15", "correlação com mudanças de IDA e de IEG", RED,
         ["Mudou 1 ponto ou mais em 64% dos alunos, com apenas 12 a 31 valores distintos: muito ruído.",
          "A revisão de casos pelos psicólogos informa mais que uma regra estatística."])]
for i, (a, b, num, lab, col, bl) in enumerate(cols):
    x = MARGIN + i * 4.05
    if i:
        vline(s, x - 0.22, 1.95, 4.55)
    tb(s, x, 1.95, 3.6, 0.4, [{"runs": runs(a, 20, True, TITLE) + runs("   " + b, 13, color=MUTED)}])
    tb(s, x, 2.5, 3.6, 0.6, [runs(num, 30, True, col)])
    tb(s, x, 3.2, 3.6, 0.6, [runs(lab, 13, color=INK2)])
    hline(s, x, 3.95, 3.5, RULE, 0.5)
    tb(s, x, 4.1, 3.55, 2.4, bullet_paras(bl, 13, after=8))

# ============================================================================================= 9. defasagem 2025
s = new_slide("Resultados da análise", "Defasagem em 2025: a mudança nas fases limita a comparação histórica", SRC + " (perguntas 1 e 11), mesmos alunos em anos consecutivos", notes=(
    "Para os mesmos alunos, a fase efetiva avançou 0,68 e 0,73 nas duas primeiras transições e 2,21 em 2025; a fase ideal para a idade avançou 0,55, 0,50 e 2,78. "
    "A defasagem média passou de +0,13 e +0,24 para -0,55, e 50,5% dos alunos pioram contra cerca de 18% antes. Dos 66 alunos que chegaram à defasagem severa em 2025 com vínculo, 65 vinham da moderada. "
    "É uma inferência dos dados, não uma confirmação da instituição: a reestruturação de fases de 2025 explica boa parte do salto. Recomendação: recalcular a defasagem histórica com uma tabela única antes de comparar anos."))
chart_title(s, MARGIN, 1.9, 7.4, "Variação média, em fases, dos mesmos alunos")
cd = CategoryChartData()
cd.categories = [t_.replace("->", " → ") for t_ in q11.transicao]
cd.add_series("Fase efetiva do aluno", list(q11.delta_fase_efetiva))
cd.add_series("Fase ideal para a idade", list(q11.delta_fase_ideal))
cd.add_series("Defasagem (efetiva − ideal)", list(q11.delta_defasagem))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(MARGIN), Inches(2.3), Inches(7.4), Inches(4.3), cd)
style_chart(gf.chart, legend=True, fmt="+0.00;-0.00", pos=XL_LABEL_POSITION.OUTSIDE_END, gap=55, overlap=-5)
color_series(gf.chart, [BLUE, RED, TEAL])
for ser_ in gf.chart.plots[0].series:
    ser_.invert_if_negative = False  # sem isso o PowerPoint pinta de branco a barra negativa
gf.chart.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
figure(s, 8.6, 1.95, 4.0, "0,3% → 7,2%", "defasagem severa de 2024 para 2025 (grupo regular)", RED, 28, label_h=0.5)
figure(s, 8.6, 3.35, 4.0, "65 de 66", "alunos que chegaram à severa em 2025 vinham da moderada", BLUE, 28, label_h=0.6)
figure(s, 8.6, 4.8, 4.0, "50% × 18%", "pioraram de defasagem em 2025, contra os anos anteriores", BLUE, 28, label_h=0.6)

# ============================================================================================= 10. efetividade
s = new_slide("Resultados da análise", "Efetividade do programa: o INDE dos mesmos alunos fica estável", SRC + " (pergunta 10)", notes=(
    "Entre os mesmos alunos, a variação média do INDE foi -0,03 em 2023, -0,04 em 2024 e -0,22 em 2025. Metade permanece na mesma pedra; em 2025 sobem 16% e descem 32%. "
    "Em corte transversal o INDE é maior nas fases finais, mas isso é compatível com seleção: quem permanece é quem tem melhor desempenho, e não há registro de saída. "
    "Os quatro grupos Quartzo, Ágata, Ametista e Topázio são faixas de INDE, não fases do programa, como decidimos no início. A regressão à média também explica parte da alta dos que estavam em Quartzo."))
chart_title(s, MARGIN, 1.9, 6.2, "Movimento entre pedras, por ano (% dos alunos)")
cd = CategoryChartData()
cd.categories = [str(a) for a in q10.ano]
cd.add_series("Desce de pedra", list(q10.desce_pct))
cd.add_series("Permanece", list(q10.permanece_pct))
cd.add_series("Sobe de pedra", list(q10.sobe_pct))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED_100, Inches(MARGIN), Inches(2.3), Inches(6.2), Inches(4.3), cd)
style_chart(gf.chart, legend=True, fmt='0"%"', pos=XL_LABEL_POSITION.CENTER, gap=55, overlap=100)
color_series(gf.chart, [RED, LIGHT, BLUE])
for k, col in ((0, WHITE), (1, INK), (2, WHITE)):
    gf.chart.plots[0].series[k].data_labels.font.color.rgb = col
    gf.chart.plots[0].series[k].data_labels.font.size = Pt(12.5)
    gf.chart.plots[0].series[k].data_labels.show_value = True
    gf.chart.plots[0].series[k].data_labels.number_format = '0"%"'
    gf.chart.plots[0].series[k].data_labels.number_format_is_linked = False
    gf.chart.plots[0].series[k].data_labels.position = XL_LABEL_POSITION.CENTER
figure(s, 7.5, 1.95, 5.1, "−0,03   −0,04   −0,22", "variação média do INDE dos mesmos alunos em 2023, 2024 e 2025", RED, 26, label_h=0.5)
tb(s, 7.5, 3.65, 5.1, 0.3, [runs("O que impede atribuir mudanças ao programa", 14, True, INK)])
tb(s, 7.5, 4.05, 5.1, 2.5, bullet_paras(["Não há grupo de controle.", "Não há registro de saída: só vemos quem permanece.", "Idade e fase variam juntas.",
                                           "A numeração das fases mudou em 2025.", "IPV, IPP e IAA são avaliações subjetivas."], 13.5, after=5))

# ============================================================================================= 11. risco
s = new_slide("Resultados da análise", "Regra de prioridade para acompanhar quem pode passar a Quartzo", SRC + " (pergunta 9). Teste: alunos de 2024 acompanhados até 2025", notes=(
    "Definição do alvo: aluno que não estava em Quartzo e passa a Quartzo, ou seja INDE até 6, no ano seguinte. A regra conta quatro sinais no ano anterior: INDE até 7, IEG abaixo de 7,5, IDA abaixo de 5,5 e IPV abaixo de 7. "
    "No teste fora da amostra, 2024 para 2025, as faixas Alta e Média, 23% dos alunos, capturam 66% dos que caem, com taxa de 29% a 31% contra 4,6% na Baixa. "
    "Aplicada a 2025, a regra marca 157 alunos em prioridade Alta e 103 em Média. Um modelo de regressão logística com 7 indicadores teve AUC de 0,843 contra 0,837 usando só o INDE: não compensa. "
    "A regra prioriza acompanhamento, não é diagnóstico; os limiares foram definidos nos dados de treino e o teste tem uma única transição."))
chart_title(s, MARGIN, 1.9, 6.5, "Alunos que passam a Quartzo no ano seguinte, por faixa (%)", "Média geral: 10,4%. n = alunos de cada faixa")
cd = CategoryChartData()
cd.categories = [f"{f} (n={int(q9t.loc[f, 'n'])})" for f in q9t.index]
cd.add_series("% que passa a Quartzo", list(q9t.taxa_evento_pct))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(MARGIN), Inches(2.55), Inches(6.5), Inches(4.0), cd)
style_chart(gf.chart, fmt='0"%"', pos=XL_LABEL_POSITION.OUTSIDE_END, gap=50, label_size=14)
color_series(gf.chart, [RED], gap_line=False)
p0 = gf.chart.plots[0].series[0].points[0]
p0.format.fill.solid()
p0.format.fill.fore_color.rgb = GRAY
tb(s, 7.6, 1.9, 5.0, 0.3, [runs("Os quatro sinais, medidos no ano anterior", 14, True, INK)])
tb(s, 7.6, 2.3, 5.0, 1.3, bullet_paras(["INDE até 7", "IEG abaixo de 7,5", "IDA abaixo de 5,5", "IPV abaixo de 7"], 13.5, after=2))
tb(s, 7.6, 3.55, 5.0, 0.5, [runs("Prioridade alta: 3 ou 4 sinais. Média: 2. Baixa: 0 ou 1.", 13, color=INK2)])
figure(s, 7.6, 4.2, 2.4, "157 + 103", "alunos em prioridade alta e média em 2025", BLUE, 24, 12.5, 0.8)
figure(s, 10.2, 4.2, 2.4, "66%", "dos que passam a Quartzo estão nessas faixas (23% dos alunos)", RED, 24, 12.5, 0.8)
tb(s, 7.6, 5.75, 5.0, 0.8, [runs("Um modelo com 7 indicadores teve AUC de 0,843, contra 0,837 usando só o INDE. Não compensa.", 13, color=INK2)])

# ============================================================================================= 12. recomendações
s = new_slide("Recomendações", "Ações priorizadas por impacto, viabilidade e evidência", "Fonte: elaboração própria a partir da análise das 11 perguntas do Datathon", notes=(
    "As três primeiras são as de maior retorno imediato: recalcular a defasagem com tabela única de fases, usar a regra de prioridade para direcionar o acompanhamento e monitorar o engajamento como alerta precoce. "
    "A quarta, padronizar identificador, evasão e ponto de virada, é a que habilita qualquer análise de efeito do programa ou modelo preditivo de verdade."))
rows = [("Ação", "Impacto", "Viabilidade", "Evidência"),
        ("1. Recalcular a defasagem com uma tabela única de fases antes de comparar anos", "Alto", "Alta", "Forte"),
        ("2. Usar a regra de prioridade (alta e média) para direcionar o acompanhamento", "Alto", "Alta", "Moderada"),
        ("3. Monitorar o engajamento (IEG) como alerta precoce", "Alto", "Alta", "Forte, associativa"),
        ("4. Padronizar o identificador do aluno e registrar evasão e ponto de virada todo ano", "Alto", "Média", "Forte"),
        ("5. Investigar a queda do IDA nas fases iniciais em 2025", "Médio", "Média", "Moderada"),
        ("6. Revisar o questionário de autoavaliação e a codificação dos zeros", "Médio", "Alta", "Forte"),
        ("7. Estudar a diferença de IDA entre escola privada e pública (1,7 ponto em 2025)", "Médio", "Média", "Moderada")]
clean_table(s, rows, MARGIN, 1.95, [7.4, 1.3, 1.5, 1.73], 0.58, size=14, head_size=13, center_from=1)

# ============================================================================================= 13. do painel à Genie
s = new_slide("Dashboard e Genie", "Do dashboard à Genie: exemplo de investigação", "Fonte: dashboard AI/BI e agente Genie do projeto", notes=(
    "Demonstração do fluxo pedido no Datathon. Passo 1: no painel, o KPI de defasagem severa sobe de 0,3% para 7,2% em 2025. Passo 2: na Genie, a pergunta 'Quantos alunos estão com defasagem severa em cada fase em 2025?' "
    "retorna a distribuição por fase, e a resposta foi validada contra um SQL de referência: fase 5 concentra 20 dos 74 casos e as fases 8 a 10 têm zero. "
    "Passo 3: a hipótese, apoiada na análise por aluno, é que a nova numeração das fases explica boa parte do salto; a recomendação é recalcular com tabela única antes de agir."))
steps = [("1. No dashboard", "7,2%", BLUE, "A defasagem severa do grupo regular passa de 0,3% (2024) para 7,2% (2025). Em quais fases ela se concentra?"),
         ("2. Na Genie", "fase 5", BLUE, "Pergunta: \"Quantos alunos estão com defasagem severa em cada fase em 2025?\" A fase 5 concentra 20 dos 74 casos; as fases 8 a 10 não têm nenhum. Resposta validada contra SQL de referência."),
         ("3. Hipótese e ação", "+2,78", RED, "A fase ideal dos mesmos alunos avançou +2,78 e a fase efetiva +2,21: a nova numeração explica boa parte do salto. Recalcular com uma tabela única antes de agir.")]
for i, (h, n, col, d) in enumerate(steps):
    x = MARGIN + i * 4.05
    if i:
        vline(s, x - 0.22, 1.95, 3.7)
    tb(s, x, 1.95, 3.6, 0.35, [runs(h, 16, True, TITLE)])
    tb(s, x, 2.5, 3.6, 0.7, [runs(n, 34, True, col)])
    hline(s, x, 3.35, 3.5, RULE, 0.5)
    tb(s, x, 3.5, 3.55, 2.1, [runs(d, 13.5, color=INK)])
tb(s, MARGIN, 5.8, WIDTH, 0.8, [runs("A Genie responde sem SQL a comparações entre anos, análises por fase, diferenças entre grupos e indicadores associados a resultados. Quando a pergunta não tem resposta segura (causalidade, evasão, dados pessoais), ela declara o limite.", 13, color=INK2)])

# ============================================================================================= 14. validação da Genie
s = new_slide("Dashboard e Genie", "Validação da Genie: 16 perguntas, de 81% para 100% após ajustes", "Fonte: aba Benchmarks do agente Genie; avaliação por modelo de linguagem do Databricks. Elaboração própria", notes=(
    "Cadastramos 16 benchmarks: 10 com SQL de referência e 6 de limite, que testam se a Genie reconhece o que não pode responder. No primeiro run, 13 de 16 foram aprovados. "
    "As três divergências: a contagem por pedra aplicava indevidamente o filtro do grupo regular; a defasagem por fase em 2025 usava a fase harmonizada em vez da fase do ano; e a pergunta 'o programa melhorou?' concluía causalidade. "
    "Ajustamos as instruções e o segundo run aprovou 16 de 16. Ressalva: o conjunto é pequeno, as instruções foram ajustadas sobre as mesmas perguntas e cada run foi executado uma vez, "
    "então o resultado não garante o mesmo em perguntas novas."))
rows = [("Pergunta", "Resultado no 1º teste", "Ajuste nas instruções"),
        ("Alunos por pedra em 2025", "Filtrou o grupo regular numa contagem simples e perdeu alunos", "Contagens simples incluem todos os grupos"),
        ("Defasagem severa por fase em 2025", "Usou a fase harmonizada: fase 0 saiu 8 em vez de 1", "Fase de um único ano vem da tabela de alunos"),
        ("O programa melhorou o desempenho?", "Concluiu causalidade", "Primeira frase deve dizer que a base não permite afirmar causalidade")]
clean_table(s, rows, MARGIN, 1.95, [2.1, 2.7, 2.4], 0.9, size=12.5, head_size=12.5, head_h=0.5)
figure(s, MARGIN, 5.4, 3.4, "13 de 16", "primeiro teste (81%)", RED, 26, 12.5, 0.4)
figure(s, MARGIN + 3.8, 5.4, 3.4, "16 de 16", "segundo teste (100%)", BLUE, 26, 12.5, 0.4)
im = Image.open(EV / "genie_benchmark_run2_16de16_100pct.jpg")
# tira a faixa amarela de aviso do site (só na área de conteúdo, x >= 200), mantendo o menu lateral intacto
h_new = im.height - 92
img = Image.new("RGB", (im.width, h_new))
img.paste(im.crop((0, 0, 200, h_new)), (0, 0))
img.paste(im.crop((200, 0, im.width, 48)), (200, 0))
img.paste(im.crop((200, 140, im.width, im.height)), (200, 48))
img.save(OUT / "_captura_genie_run2.png")
pic = s.shapes.add_picture(str(OUT / "_captura_genie_run2.png"), Inches(8.3), Inches(1.95), width=Inches(4.3))
pic.line.color.rgb = RULE
pic.line.width = Pt(0.75)
tb(s, 8.3, 5.3, 4.3, 0.3, [runs("Tela do segundo teste no Databricks", 11, color=MUTED)])
tb(s, 8.3, 5.65, 4.3, 0.95, [runs("Ressalva: o conjunto é pequeno, foi ajustado sobre as mesmas perguntas e cada teste rodou uma vez. Os 100% não garantem o mesmo resultado em perguntas novas.", 12, color=INK2)])

# ============================================================================================= 15. limitações
s = new_slide("Limitações", "O que os dados não permitem afirmar e onde ler com cautela", "Fonte: elaboração própria; dicionário de métricas e relatório de qualidade dos dados do projeto", notes=(
    "Limitações. Não temos causalidade nem evasão. As avaliações IPV, IPP, IPS e IAA são subjetivas e com calibração que varia. A reestruturação das fases de 2025 afeta defasagem e comparação por fase. "
    "Há problemas de dados que corrigimos ou tratamos: RA renumerado, zeros em IAA, IEG de 2024 com outro método, ano de ingresso inconsistente. Os p-valores foram calculados sem correção para testes múltiplos."))
tb(s, MARGIN, 1.95, 5.6, 0.4, [runs("Os dados não permitem afirmar", 17, True, TITLE)])
hline(s, MARGIN, 2.4, 5.6, TITLE, 1.25)
tb(s, MARGIN, 2.55, 5.6, 4.0, bullet_paras(["Que o programa causou as mudanças observadas: não há grupo de controle.",
                                            "Quanto da queda do IDA em 2025 vem da reestruturação das fases.",
                                            "Evasão: o campo Ativo/Inativo é sempre \"Cursando\".",
                                            "Que a defasagem de 2025 piorou de fato.",
                                            "Que a regra de risco vale em anos futuros: há um único teste, com 71 eventos."], 14, after=10))
vline(s, 6.75, 1.95, 4.5)
tb(s, 7.1, 1.95, 5.5, 0.4, [runs("Onde ler com cautela", 17, True, TITLE)])
hline(s, 7.1, 2.4, 5.5, TITLE, 1.25)
tb(s, 7.1, 2.55, 5.5, 4.0, bullet_paras(["IPV, IPP, IPS e IAA são avaliações subjetivas, com calibração instável entre anos.",
                                         "O IEG de 2024 tem 726 valores distintos, contra 54 a 75 nos outros anos.",
                                         "O RA foi renumerado em 2025: 758 alunos foram vinculados ao histórico (INDE, gênero e nascimento).",
                                         "Há 190 zeros de IAA em 2023 e o campo \"Ano ingresso\" é inconsistente entre abas.",
                                         "Os p-valores não têm correção para testes múltiplos."], 14, after=10))

# ============================================================================================= 16. decisões
s = new_slide("Recomendações", "Decisões propostas à gestão", "Fonte: elaboração própria a partir da análise", notes=(
    "Três decisões concretas. A primeira destrava a leitura da defasagem; a segunda coloca a análise em uso já em 2026; a terceira é o investimento em dados que permite, no futuro, responder se o programa faz diferença."))
decs = [("Fixar uma tabela única de fases e recalcular a defasagem histórica", "Sem isso, a defasagem de 2025 não pode ser comparada com a dos anos anteriores."),
        ("Usar a regra de prioridade em 2026", "157 alunos em prioridade alta e 103 em média, com base nos dados de 2025, para direcionar o acompanhamento."),
        ("Padronizar o identificador do aluno e registrar evasão e ponto de virada", "Todo ano. Isso permite medir o efeito do programa e treinar um modelo preditivo com rótulos reais.")]
for i, (h, d) in enumerate(decs):
    y = 2.0 + i * 1.5
    tb(s, MARGIN, y + 0.02, 0.6, 0.6, [runs(str(i + 1), 28, True, BLUE)])
    tb(s, 1.5, y, WIDTH - 0.8, 1.2, [{"runs": runs(h, 21, True, TITLE), "after": 4}, runs(d, 15, color=INK2)])
    if i < len(decs) - 1:
        hline(s, MARGIN, y + 1.28, WIDTH, RULE, 0.5)

# ============================================================================================= 17. anexo
s = new_slide("Anexo", "Decisões técnicas que sustentam a análise", "Fonte: documentação técnica do projeto (decisões e relatório de qualidade dos dados)", notes=(
    "Anexo para consulta. Todas as decisões foram validadas com o grupo antes da análise. O relatório de qualidade e os scripts permitem reproduzir cada número."))
rows = [("Decisão", "Motivo"),
        ("Pedras são faixas de INDE, não fases; a pergunta 10 analisa pedras e fases Alfa a 10", "No documento PEDE, as fases vão de Alfa a 13"),
        ("Aluno: RA em 2022 a 2024; em 2025, vínculo por INDE histórico", "RA renumerado; vínculo validado em 498/498 e 329/329 casos"),
        ("Pedra: cortes 6, 7 e 8 observados na base", "Os cortes do documento reproduzem só 66% a 72% das pedras gravadas"),
        ("Valores acima de 10 truncados só na camada ouro; \"INCLUIR\" vira nulo", "Dado bruto preservado e rastreável"),
        ("Médias e comparações só com o grupo regular", "Casa Mágica, Universitário e Formado têm metodologia própria"),
        ("Dados por aluno não vão para o GitHub público", "Menores de idade: só código, SQL, documentação e agregados"),
        ("Fases de 2025 traduzidas pela tabela de equivalência do documento", "A comparação entre 2024 e 2025 exige cautela")]
clean_table(s, rows, MARGIN, 1.95, [6.9, 5.03], 0.55, size=13.5, head_size=13)

out = OUT / "Passos_Magicos_Datathon_Fase5.pptx"
prs.save(out)
print("Salvo:", out, "| slides:", len(prs.slides))
