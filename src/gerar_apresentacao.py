"""Gera a apresentação gerencial (PPTX) a partir das tabelas de docs/analise/.

Uso:  python src/gerar_apresentacao.py      (requer: python src/analise.py)
Saída: apresentacao/Passos_Magicos_Datathon_Fase5.pptx
Gráficos nativos (editáveis no PowerPoint); os números dos gráficos vêm dos CSVs da análise.
O PDF é exportado pelo PowerPoint (ver apresentacao/exportar.ps1).
"""
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE, XL_TICK_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "docs" / "analise"
OUT = ROOT / "apresentacao"
OUT.mkdir(exist_ok=True)
EV = ROOT / "evidencias"

NAVY, BLUE, ORANGE, AQUA = RGBColor(0x0F, 0x2A, 0x4A), RGBColor(0x2A, 0x78, 0xD6), RGBColor(0xEB, 0x68, 0x34), RGBColor(0x1B, 0xAF, 0x7A)
INK, INK2, MUTED = RGBColor(0x0B, 0x0B, 0x0B), RGBColor(0x52, 0x51, 0x4E), RGBColor(0x89, 0x87, 0x81)
GRID, NEUTRAL, TINT, WHITE = RGBColor(0xE1, 0xE0, 0xD9), RGBColor(0xC3, 0xC2, 0xB7), RGBColor(0xEE, 0xF3, 0xFA), RGBColor(0xFF, 0xFF, 0xFF)
SOFT = RGBColor(0xCA, 0xDC, 0xFC)
HEAD, BODY = "Cambria", "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
prs.core_properties.title = "Passos Mágicos: o que os dados mostram e onde agir"
prs.core_properties.subject = "Datathon PosTech Fase 5"
prs.core_properties.author = "Caike01"
prs.core_properties.last_modified_by = "Caike01"
prs.core_properties.comments = ""
LAYOUT = prs.slide_layouts[5]  # Title Only
N = {"i": 0}


# ----------------------------------------------------------------------------------------------- helpers
def runs(text, size=16, bold=False, color=INK, font=BODY, italic=False):
    return [(text, dict(size=size, bold=bold, color=color, font=font, italic=italic))]


def add_paras(tf, paras):
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        rr = p["runs"] if isinstance(p, dict) else p
        para.alignment = p.get("align", PP_ALIGN.LEFT) if isinstance(p, dict) else PP_ALIGN.LEFT
        para.space_after = Pt(p.get("after", 0)) if isinstance(p, dict) else Pt(0)
        for text, o in rr:
            r = para.add_run()
            r.text = text
            f = r.font
            f.name, f.size, f.bold, f.italic = o["font"], Pt(o["size"]), o["bold"], o["italic"]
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


def box(slide, x, y, w, h, fill=TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05, name=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    s.line.fill.background()
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    if name:
        s.name = name
    return s


def new_slide(title, source=None, dark=False, notes=""):
    s = prs.slides.add_slide(LAYOUT)
    N["i"] += 1
    if dark:
        s.background.fill.solid()
        s.background.fill.fore_color.rgb = NAVY
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.6), Inches(0.4), Inches(12.1), Inches(1.4)
    tf = t.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.text = ""
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    r = p.add_run()
    r.text = title
    r.font.name, r.font.size, r.font.bold = HEAD, Pt(32), True
    r.font.color.rgb = WHITE if dark else NAVY
    if source:
        tb(s, 0.6, 6.98, 11.2, 0.3, [runs(source, 11, color=MUTED)], name="Fonte")
    tb(s, 12.2, 6.98, 0.55, 0.3, [{"runs": runs(str(N["i"]), 11, color=MUTED), "align": PP_ALIGN.RIGHT}], name="Número do slide")
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def stat(slide, x, y, w, h, number, label, color=BLUE, num_size=38, label_size=14):
    box(slide, x, y, w, h, name="Cartão " + number)
    tb(slide, x + 0.25, y + 0.15, w - 0.5, h - 0.3,
       [{"runs": runs(number, num_size, True, color, HEAD), "after": 2}, runs(label, label_size, color=INK2)], anchor=MSO_ANCHOR.MIDDLE)


def circle_num(slide, x, y, d, text, fill=BLUE, size=16):
    c = box(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    r = tf.paragraphs[0].add_run()
    r.text = text
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = BODY, Pt(size), True, WHITE
    return c


def style_chart(chart, legend=False, labels=True, fmt='0.0', pos=None, gap=60, overlap=None, show_axis=False, vmin=None, vmax=None, label_size=12):
    chart.font.name, chart.font.size = BODY, Pt(12)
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
        dl.font.size, dl.font.color.rgb, dl.font.name = Pt(label_size), INK, BODY
        if pos is not None:
            dl.position = pos
    va, ca = chart.value_axis, chart.category_axis
    va.has_major_gridlines = show_axis
    if show_axis:
        va.major_gridlines.format.line.color.rgb = GRID
        va.major_gridlines.format.line.width = Pt(0.75)
        va.format.line.fill.background()
        va.tick_labels.font.size, va.tick_labels.font.color.rgb = Pt(12), MUTED
    va.visible = show_axis
    if vmin is not None:
        va.minimum_scale = vmin
    if vmax is not None:
        va.maximum_scale = vmax
    ca.has_major_gridlines = False
    ca.format.line.color.rgb = NEUTRAL
    ca.tick_labels.font.size, ca.tick_labels.font.color.rgb = Pt(12), INK2


def color_series(chart, colors, gap_line=True):
    for s, c in zip(chart.plots[0].series, colors):
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = c
        if gap_line:
            s.format.line.color.rgb = WHITE
            s.format.line.width = Pt(1.5)


def bullets(slide, x, y, w, items, size=15, gap=0.62, circle=True, color=BLUE, text_color=INK):
    for i, t in enumerate(items):
        yy = y + i * gap
        if circle:
            circle_num(slide, x, yy, 0.38, str(i + 1), color, 14)
        tb(slide, x + 0.55, yy, w - 0.55, gap - 0.05, [runs(t, size, color=text_color)], anchor=MSO_ANCHOR.TOP)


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
SRC = "Fonte: base PEDE 2022 a 2025, grupo regular; análise em docs/analise_resultados.md"

# ============================================================================================= 1. capa
s = prs.slides.add_slide(LAYOUT)
N["i"] += 1
s.background.fill.solid()
s.background.fill.fore_color.rgb = NAVY
t = s.shapes.title
t.left, t.top, t.width, t.height = Inches(0.8), Inches(2.0), Inches(8.5), Inches(2.6)
t.text_frame.word_wrap = True
t.text_frame.margin_left = t.text_frame.margin_top = t.text_frame.margin_right = t.text_frame.margin_bottom = 0
t.text_frame.vertical_anchor = MSO_ANCHOR.TOP
p = t.text_frame.paragraphs[0]
p.alignment = PP_ALIGN.LEFT
r = p.add_run()
r.text = "O que os dados da Passos Mágicos mostram e onde agir"
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = HEAD, Pt(40), True, WHITE
tb(s, 0.8, 4.4, 8.4, 1.2, [{"runs": runs("Base PEDE 2022 a 2025: desempenho, engajamento, defasagem e risco", 18, color=SOFT), "after": 6},
                           runs("Datathon PosTech, Fase 5 · Databricks AI/BI e Genie · dezembro de 2026", 16, color=SOFT)])
# motivo: quatro círculos ascendentes (os "passos")
for i, (cx, cy, d, col) in enumerate([(8.7, 5.0, 1.1, RGBColor(0x1B, 0x3F, 0x6B)), (9.7, 3.9, 1.5, RGBColor(0x24, 0x54, 0x85)),
                                      (10.9, 2.5, 1.9, BLUE), (12.0, 0.9, 2.3, RGBColor(0x86, 0xB6, 0xEF))]):
    box(s, cx, cy, d, d, fill=col, shape=MSO_SHAPE.OVAL, name=f"Passo {i + 1}")
s.notes_slide.notes_text_frame.text = ("Abertura. A apresentação responde às 11 perguntas do Datathon com a base PEDE de 2022 a 2025 e mostra como a gestão pode usar o dashboard e a Genie. "
                                       "Os quatro círculos ascendentes remetem aos passos que dão nome à associação.")

# ============================================================================================= 2. resumo executivo
s = new_slide("Cinco mensagens para a gestão", SRC, notes=(
    "Resumo executivo. Se houver só um minuto: o IDA caiu em 2024 e 2025 nos mesmos alunos; o engajamento é o sinal mais forte; a defasagem de 2025 não é comparável com a dos anos anteriores "
    "porque a numeração das fases mudou; uma regra simples de quatro sinais já prioriza 260 alunos; e não há como atribuir ao programa mudanças nos alunos com os dados atuais."))
msgs = [("O desempenho acadêmico (IDA) caiu em 2024 e 2025", "−0,45 e −0,58 ponto nos mesmos alunos: duas quedas seguidas, ambas significativas."),
        ("O engajamento é o sinal mais forte de bons resultados", "No quarto mais engajado, 58% dos alunos estão em Topázio e nenhum em Quartzo."),
        ("A defasagem de 2025 não pode ser comparada com a dos anos anteriores", "A numeração das fases mudou: a defasagem severa foi de 0,3% a 7,2% sem prova de piora real."),
        ("Uma regra simples já separa quem precisa de acompanhamento", "157 alunos em prioridade Alta e 103 em Média em 2025; cerca de 30% deles caem para Quartzo."),
        ("Os dados não mostram evolução do aluno dentro do programa", "O INDE dos mesmos alunos fica estável; sem grupo de controle, não dá para atribuir ao programa.")]
for i, (h, d) in enumerate(msgs):
    y = 1.95 + i * 0.97
    circle_num(s, 0.7, y + 0.08, 0.6, str(i + 1), BLUE if i != 2 else ORANGE, 20)
    tb(s, 1.6, y, 11.1, 0.9, [{"runs": runs(h, 20, True, NAVY), "after": 2}, runs(d, 15, color=INK2)], anchor=MSO_ANCHOR.TOP)

# ============================================================================================= 3. base e caminho dos dados
s = new_slide("Quatro anos, 1.974 alunos e uma base harmonizada para análise", "Fonte: base PEDE 2022 a 2025; camada prata e ouro no Databricks (docs/dicionario_metricas.md)", notes=(
    "A base tem 4.092 registros aluno-ano, 1.974 alunos distintos; 3.872 registros são do grupo regular, que é o usado nas médias e comparações. "
    "O RA foi renumerado em 2025, então o vínculo com os anos anteriores foi refeito pelo INDE histórico e validado cruzadamente em 100% dos casos checados. "
    "Casa Mágica, Universitário e Formado ficam fora das médias por fase porque têm metodologia própria ou não têm indicadores."))
for i, (n, l) in enumerate([("4.092", "registros aluno-ano"), ("1.974", "alunos distintos"), ("4", "anos (2022 a 2025)"), ("3.872", "registros do grupo regular")]):
    stat(s, 0.6 + i * 3.06, 1.95, 2.9, 1.45, n, l)
steps = ["Base PEDE\n4 abas do Excel", "Databricks\nprata e ouro, 96 campos descritos", "Dashboard AI/BI\n4 páginas, 3 filtros", "Genie\n6 views, 16 benchmarks", "Decisão\nregra de prioridade e ações"]
for i, t_ in enumerate(steps):
    sh = s.shapes.add_shape(MSO_SHAPE.PENTAGON, Inches(0.6 + i * 2.44), Inches(3.75), Inches(2.4), Inches(1.15))
    sh.fill.solid()
    sh.fill.fore_color.rgb = NAVY if i < 4 else BLUE
    sh.line.fill.background()
    sh.shadow.inherit = False
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left, tf.margin_right, tf.margin_top, tf.margin_bottom = Inches(0.15), Inches(0.3), Inches(0.05), Inches(0.05)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    a, b = t_.split("\n")
    add_paras(tf, [runs(a, 15, True, WHITE), runs(b, 12, color=SOFT)])
tb(s, 0.6, 5.3, 12.1, 0.4, [runs("Cuidados com os dados", 16, True, NAVY)])
bullets(s, 0.6, 5.75, 12.1, ["O RA foi renumerado em 2025; o vínculo foi refeito pelo INDE histórico (validado em 498 de 498 e 329 de 329 casos cruzados).",
                             "As pedras seguem os cortes 6, 7 e 8 observados na base, e não os do documento; são faixas de INDE, não fases."], size=14, gap=0.52)

# ============================================================================================= 4. IDA
s = new_slide("O desempenho (IDA) caiu em 2024 e 2025, e a queda é dos mesmos alunos", SRC + " (Q2)", notes=(
    "O IDA médio foi 6,09, 6,66, 6,38 e 5,94. A alta de 2023 na média, de 0,57 ponto, é quase toda efeito de composição: entre os mesmos alunos a variação foi +0,12, sem significância. "
    "Em 2024 e 2025 os mesmos alunos pioram, com significância, duas transições seguidas. Por fase, só 3 de 8 mantiveram o sinal entre as duas primeiras transições, então a oscilação por fase é em grande parte ruído. "
    "A causa da queda de 2025 não pode ser separada da reestruturação das fases com estes dados."))
cd = CategoryChartData()
cd.categories = [str(a) for a in q2.ano]
cd.add_series("IDA médio", list(q2.ida_medio))
gf = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(0.6), Inches(1.95), Inches(7.0), Inches(3.95), cd)
ch = gf.chart
style_chart(ch, fmt="0.00", pos=XL_LABEL_POSITION.ABOVE, show_axis=True, vmin=5.5, vmax=7.0)
ser = ch.plots[0].series[0]
ser.smooth = False
ser.format.line.color.rgb, ser.format.line.width = BLUE, Pt(3)
ser.marker.style, ser.marker.size = XL_MARKER_STYLE.CIRCLE, 11
ser.marker.format.fill.solid()
ser.marker.format.fill.fore_color.rgb = BLUE
ser.marker.format.line.color.rgb = WHITE
ch.value_axis.major_unit = 0.5
tb(s, 0.6, 6.05, 7.0, 0.75, [runs("IDA médio por ano, de 0 a 10 (eixo a partir de 5,5). A alta de 2023 (+0,57) é efeito de composição: entre os mesmos alunos foi +0,12.", 14, color=INK2)])
for i, (n, l, c) in enumerate([("+0,12", "2023: variação dos mesmos alunos, sem diferença estatística (47% melhoraram)", BLUE),
                               ("−0,45", "2024: queda dos mesmos alunos (42% melhoraram)", ORANGE),
                               ("−0,58", "2025: nova queda (33% melhoraram)", ORANGE)]):
    stat(s, 8.0, 1.95 + i * 1.62, 4.7, 1.45, n, l, c)

# ============================================================================================= 5. IEG
s = new_slide("Quanto maior o engajamento, maior a chance de Topázio e menor a de Quartzo", SRC + " (Q3). Associação, não causalidade", notes=(
    "Dividimos os alunos em quartis de IEG dentro de cada ano. No quartil menos engajado, 38% estão em Quartzo e 0,8% em Topázio; no mais engajado, 0% em Quartzo e 58% em Topázio. "
    "A correlação do IEG com o IDA é de 0,45 a 0,60 por ano. Um indicador alto sozinho não basta: IDA alto e IEG alto juntos levam 65% a Topázio. "
    "Cuidado: o IEG pesa 0,2 no INDE, então parte da relação com a pedra é aritmética, e o IEG de 2024 parece ter sido calculado de outro modo."))
cd = CategoryChartData()
cd.categories = list(q3.q_ieg)
cd.add_series("Topázio", [round(v, 1) for v in q3.pct_topazio])
cd.add_series("Quartzo", [round(v, 1) for v in q3.pct_quartzo])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.95), Inches(7.3), Inches(4.4), cd)
style_chart(gf.chart, legend=True, fmt='0"%"', pos=XL_LABEL_POSITION.OUTSIDE_END, gap=60, overlap=-5)
color_series(gf.chart, [BLUE, ORANGE])
tb(s, 0.6, 6.5, 7.3, 0.3, [runs("% dos alunos em cada pedra, por quartil de engajamento (IEG) dentro do ano", 12, color=MUTED)])
stat(s, 8.3, 1.95, 4.4, 1.55, "65%", "estão em Topázio entre quem tem IDA ≥ 7 e IEG ≥ 8,5 (1.224 alunos)")
stat(s, 8.3, 3.7, 4.4, 1.55, "31%", "estão em Quartzo entre quem tem IDA e IEG baixos (1.306 alunos)", ORANGE)
tb(s, 8.3, 5.5, 4.4, 1.2, [runs("Correlação do IEG com o IDA: 0,45 a 0,60 por ano. Um indicador alto sozinho não basta para chegar ao Topázio.", 14, color=INK2)])

# ============================================================================================= 6. decomposição do INDE
s = new_slide("IDA, IEG e IPV explicam dois terços da distância entre Topázio e Quartzo", SRC + " (Q8), 2023 a 2025", notes=(
    "O INDE é uma soma ponderada, então correlacionar os componentes com ele é em parte aritmético. Por isso decompusemos a diferença de INDE entre Topázio e Quartzo, 3,10 pontos, "
    "na contribuição de cada componente: peso vezes diferença de médias. IDA responde por 28%, IEG por 21% e IPV por 18%. As combinações mais favoráveis juntam desempenho e engajamento altos."))
cd = CategoryChartData()
cd.categories = [c.upper() for c in q8.comp]
cd.add_series("Parcela da diferença", list(q8.pct_do_gap))
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.6), Inches(1.95), Inches(7.4), Inches(4.8), cd)
style_chart(gf.chart, fmt='0"%"', pos=XL_LABEL_POSITION.OUTSIDE_END, gap=45)
gf.chart.category_axis.reverse_order = True
gf.chart.category_axis.tick_labels.font.size = Pt(14)
color_series(gf.chart, [BLUE], gap_line=False)
for i in (3, 4, 5, 6):
    pt = gf.chart.plots[0].series[0].points[i]
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = NEUTRAL
stat(s, 8.4, 1.95, 4.3, 1.55, "3,10", "pontos de INDE separam, em média, Topázio de Quartzo")
stat(s, 8.4, 3.7, 4.3, 1.55, "67%", "dessa distância vêm de IDA, IEG e IPV juntos", ORANGE)
tb(s, 8.4, 5.5, 4.3, 1.3, [runs("Medimos a contribuição de cada componente em vez de correlacioná-los com o INDE, porque o INDE é, por construção, a soma deles.", 14, color=INK2)])

# ============================================================================================= 7. IAA
s = new_slide("A autoavaliação não acompanha o desempenho: fica mais de 2 pontos acima em 46% a 61%", SRC + " (Q4), sem registros com IAA igual a 0", notes=(
    "A correlação entre IAA e IDA é fraca, de 0,11 a 0,15. A autoavaliação fica mais de 2 pontos acima do IDA em 55%, 46%, 52% e 61% dos alunos nos quatro anos, e só 0,4% a 1,3% ficam mais de 2 pontos abaixo. "
    "IAA e IDA vêm de instrumentos diferentes, então a diferença de nível não é, sozinha, superestimação; o que chama atenção é a baixa correlação e o grupo com autoavaliação alta e notas baixas. "
    "Em 2023, 190 alunos têm IAA igual a zero, provável não resposta codificada como zero; sem excluí-los, 2023 pareceria ter 21% de subestimação."))
cd = CategoryChartData()
cd.categories = [str(a) for a in q4.ano]
cd.add_series("Subestima (IAA mais de 2 pontos abaixo do IDA)", list(q4.pct_subestima))
cd.add_series("Alinhada (diferença de até 2 pontos)", list(q4.pct_alinhado))
cd.add_series("Superestima (IAA mais de 2 pontos acima do IDA)", list(q4.pct_superestima))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED_100, Inches(0.6), Inches(1.95), Inches(7.4), Inches(4.85), cd)
style_chart(gf.chart, legend=True, labels=False, gap=55, overlap=100)
color_series(gf.chart, [BLUE, NEUTRAL, ORANGE])
for k in (1, 2):
    dl = gf.chart.plots[0].series[k].data_labels
    dl.show_value, dl.number_format, dl.number_format_is_linked, dl.position = True, '0"%"', False, XL_LABEL_POSITION.CENTER
    dl.font.size, dl.font.color.rgb, dl.font.name = Pt(13), INK, BODY
stat(s, 8.4, 1.95, 4.3, 1.4, "0,11 a 0,15", "correlação entre IAA e IDA, por ano: fraca", BLUE, 32)
stat(s, 8.4, 3.5, 4.3, 1.4, "28,5%", "dizem IAA ≥ 8 com IDA < 6; o inverso é 0,1%", ORANGE)
stat(s, 8.4, 5.05, 4.3, 1.4, "190", "alunos de 2023 com IAA = 0 (20%): provável não resposta", ORANGE)

# ============================================================================================= 8. IPP, IPV, IPS
s = new_slide("As avaliações da equipe contam histórias diferentes: IPP e IPV andam juntas, IPS não", SRC + " (Q5, Q6, Q7)", notes=(
    "IPP: o psicopedagógico é mais alto para alunos em fase em todos os anos, com correlação de 0,17 a 0,28 com a defasagem, e há de 76 a 158 alunos por ano em situações divergentes que merecem análise de caso. "
    "IPV: segue o IPP, o IDA e o IEG, com R2 de 0,63. Em 2022 o ponto de virada equivale a IPV de pelo menos 8,35; aplicado aos outros anos, o corte daria 13%, 35%, 16% e 27%, o que indica calibração instável. "
    "IPS: sem associação com mudanças de desempenho ou engajamento; mudou 1 ponto ou mais em 64% dos alunos, com poucos valores distintos, o que sugere ruído."))
cards = [("IPP", "psicopedagógico", "0,17 a 0,28", "correlação com a defasagem, nos três anos",
          ["IPP médio de quem está em fase: 7,67 a 7,94; em defasagem severa em 2025: 6,83.", "Por ano, 76 a 105 alunos em fase têm IPP baixo e 122 a 158 defasados têm IPP alto."], BLUE),
         ("IPV", "ponto de virada", "R² 0,63", "do IPV explicado por IPP, IDA, IEG, IAN, IPS e IAA",
          ["Em 2022, ponto de virada = IPV a partir de ~8,35 (113 alunos).", "Esse corte daria 13%, 35%, 16% e 27% nos quatro anos: o IPV não tem calibração estável."], BLUE),
         ("IPS", "psicossocial", "≤ 0,15", "correlação com mudanças de IDA e de IEG",
          ["Mudou 1 ponto ou mais em 64% dos alunos, com só 12 a 31 valores distintos: muito ruído.", "Revisão de casos pelos psicólogos informa mais que uma regra estatística."], ORANGE)]
for i, (a, b, num, lab, bl, col) in enumerate(cards):
    x = 0.6 + i * 4.08
    box(s, x, 1.95, 3.85, 4.8, name="Cartão " + a)
    tb(s, x + 0.3, 2.15, 3.3, 0.4, [{"runs": runs(a, 22, True, NAVY, HEAD) + runs("  " + b, 14, color=INK2)}])
    tb(s, x + 0.3, 2.75, 3.3, 0.8, [runs(num, 36, True, col, HEAD)])
    tb(s, x + 0.3, 3.55, 3.3, 0.7, [runs(lab, 14, color=INK2)])
    tb(s, x + 0.3, 4.4, 3.3, 2.2, [{"runs": runs(t_, 14, color=INK), "after": 8} for t_ in bl])

# ============================================================================================= 9. defasagem 2025
s = new_slide("A defasagem severa saltou para 7,2% em 2025, mas a régua mudou", SRC + " (Q1, Q11), mesmos alunos em anos consecutivos", notes=(
    "Para os mesmos alunos, a fase efetiva avançou 0,68 e 0,73 nas duas primeiras transições e 2,22 em 2025; a fase ideal para a idade avançou 0,55, 0,50 e 2,78. "
    "A defasagem média passou de +0,13 e +0,24 para -0,55, e 50,5% dos alunos pioram contra cerca de 18% antes. Dos 66 alunos que chegaram à defasagem severa em 2025 com vínculo, 65 vinham da moderada. "
    "É uma inferência dos dados, não uma confirmação da instituição: a reestruturação de fases de 2025 explica boa parte do salto. Recomendação: recalcular a defasagem histórica com uma tabela única antes de comparar anos."))
cd = CategoryChartData()
cd.categories = [t_.replace("->", " → ") for t_ in q11.transicao]
cd.add_series("Fase efetiva do aluno", list(q11.delta_fase_efetiva))
cd.add_series("Fase ideal para a idade", list(q11.delta_fase_ideal))
cd.add_series("Defasagem (efetiva − ideal)", list(q11.delta_defasagem))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.95), Inches(7.4), Inches(4.5), cd)
style_chart(gf.chart, legend=True, fmt='+0.00;-0.00', pos=XL_LABEL_POSITION.OUTSIDE_END, gap=55, overlap=-5)
color_series(gf.chart, [BLUE, ORANGE, AQUA])
for ser_ in gf.chart.plots[0].series:
    ser_.invert_if_negative = False  # sem isso o PowerPoint pinta de branco a barra negativa
gf.chart.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
tb(s, 0.6, 6.5, 7.4, 0.3, [runs("Variação média, em fases, dos mesmos alunos", 12, color=MUTED)])
stat(s, 8.4, 1.95, 4.3, 1.4, "0,3% → 7,2%", "defasagem severa, 2024 → 2025 (grupo regular)", ORANGE, 30)
stat(s, 8.4, 3.5, 4.3, 1.4, "65 de 66", "que chegaram à severa em 2025 vinham da moderada")
stat(s, 8.4, 5.05, 4.3, 1.4, "50% × 18%", "pioraram de defasagem em 2025 contra os anos anteriores", BLUE, 30)

# ============================================================================================= 10. efetividade
s = new_slide("Os mesmos alunos não evoluem no INDE, e os dados não permitem atribuir isso ao programa", SRC + " (Q10)", notes=(
    "Entre os mesmos alunos, a variação média do INDE foi -0,03 em 2023, -0,04 em 2024 e -0,22 em 2025. Metade permanece na mesma pedra; em 2025 sobem 16% e descem 32%. "
    "Em corte transversal o INDE é maior nas fases finais, mas isso é compatível com seleção: quem permanece é quem tem melhor desempenho, e não há registro de saída. "
    "Os quatro grupos Quartzo, Ágata, Ametista e Topázio são faixas de INDE, não fases do programa, como decidimos no início. A regressão à média também explica parte da alta dos que estavam em Quartzo."))
cd = CategoryChartData()
cd.categories = [str(a) for a in q10.ano]
cd.add_series("Desce de pedra", list(q10.desce_pct))
cd.add_series("Permanece", list(q10.permanece_pct))
cd.add_series("Sobe de pedra", list(q10.sobe_pct))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_STACKED_100, Inches(0.6), Inches(1.95), Inches(6.2), Inches(4.8), cd)
style_chart(gf.chart, legend=True, fmt='0"%"', pos=XL_LABEL_POSITION.CENTER, gap=55, overlap=100)
color_series(gf.chart, [ORANGE, NEUTRAL, BLUE])
stat(s, 7.2, 1.95, 5.5, 1.3, "−0,03 · −0,04 · −0,22", "variação média do INDE dos mesmos alunos (2023, 2024, 2025)", ORANGE, 26)
tb(s, 7.2, 3.5, 5.5, 0.4, [runs("O que impede atribuir mudanças ao programa", 16, True, NAVY)])
bullets(s, 7.2, 4.0, 5.5, ["Não há grupo de controle.", "Não há registro de saída: só vemos quem fica.", "Idade e fase andam juntas.",
                          "A numeração das fases mudou em 2025.", "IPV, IPP e IAA são avaliações subjetivas."], size=14, gap=0.55)

# ============================================================================================= 11. risco
s = new_slide("Uma regra de quatro sinais identifica quem tem mais chance de cair para Quartzo", SRC + " (Q9); teste: alunos de 2024 acompanhados até 2025", notes=(
    "Definição do alvo: aluno que não estava em Quartzo e passa a Quartzo, ou seja INDE até 6, no ano seguinte. A regra conta quatro sinais no ano anterior: INDE até 7, IEG abaixo de 7,5, IDA abaixo de 5,5 e IPV abaixo de 7. "
    "No teste fora da amostra, 2024 para 2025, as faixas Alta e Média, 23% dos alunos, capturam 66% dos que caem, com taxa de 29% a 31% contra 4,6% na Baixa. "
    "Aplicada a 2025, a regra marca 157 alunos em prioridade Alta e 103 em Média. Um modelo de regressão logística com 7 indicadores teve AUC de 0,842 contra 0,836 usando só o INDE: não compensa. "
    "A regra prioriza acompanhamento, não é diagnóstico; os limiares foram definidos nos dados de treino e o teste tem uma única transição."))
cd = CategoryChartData()
cd.categories = [f"{f} (n={int(q9t.loc[f, 'n'])})" for f in q9t.index]
cd.add_series("% que passa a Quartzo", list(q9t.taxa_evento_pct))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.6), Inches(1.95), Inches(6.4), Inches(4.45), cd)
style_chart(gf.chart, fmt='0"%"', pos=XL_LABEL_POSITION.OUTSIDE_END, gap=50, label_size=14)
color_series(gf.chart, [ORANGE], gap_line=False)
p0 = gf.chart.plots[0].series[0].points[0]
p0.format.fill.solid()
p0.format.fill.fore_color.rgb = NEUTRAL
tb(s, 0.6, 6.45, 6.4, 0.45, [runs("% que passa a Quartzo no ano seguinte, por faixa de prioridade (média geral: 10,5%)", 12, color=MUTED)])
box(s, 7.4, 1.95, 5.3, 1.95, name="Regra")
tb(s, 7.7, 2.1, 4.8, 1.7, [{"runs": runs("Os quatro sinais, no ano anterior", 16, True, NAVY), "after": 6},
                           {"runs": runs("INDE até 7  ·  IEG abaixo de 7,5", 15), "after": 3}, {"runs": runs("IDA abaixo de 5,5  ·  IPV abaixo de 7", 15), "after": 8},
                           runs("Alta: 3 ou 4 sinais · Média: 2 · Baixa: 0 ou 1", 14, color=INK2)])
stat(s, 7.4, 4.1, 2.55, 1.6, "157 + 103", "alunos em prioridade Alta e Média em 2025", BLUE, 26, 13)
stat(s, 10.15, 4.1, 2.55, 1.6, "66%", "dos que caem estão em 23% dos alunos", ORANGE, 30, 13)
tb(s, 7.4, 5.95, 5.3, 0.8, [runs("Um modelo com 7 indicadores teve AUC 0,842 contra 0,836 usando só o INDE: não compensa.", 14, color=INK2)])

# ============================================================================================= 12. recomendações
s = new_slide("Sete ações priorizadas por impacto, viabilidade e evidência", SRC + "; priorização em docs/analise_resultados.md", notes=(
    "As três primeiras são as de maior retorno imediato: recalcular a defasagem com tabela única de fases, usar a regra de prioridade para direcionar o acompanhamento e monitorar o engajamento como alerta precoce. "
    "A quarta, padronizar identificador, evasão e ponto de virada, é a que habilita qualquer análise de efeito do programa ou modelo preditivo de verdade."))
rows = [("Ação", "Impacto", "Viabilidade", "Evidência"),
        ("1. Recalcular a defasagem com uma tabela única de fases antes de comparar anos", "Alto", "Alta", "Forte"),
        ("2. Usar a regra de prioridade (Alta e Média) para direcionar o acompanhamento", "Alto", "Alta", "Moderada"),
        ("3. Monitorar o engajamento (IEG) como alerta precoce", "Alto", "Alta", "Forte, associativa"),
        ("4. Padronizar o identificador do aluno e registrar evasão e ponto de virada todo ano", "Alto", "Média", "Forte"),
        ("5. Investigar a queda do IDA nas fases iniciais em 2025", "Médio", "Média", "Moderada"),
        ("6. Revisar o questionário de autoavaliação e a codificação dos zeros", "Médio", "Alta", "Forte"),
        ("7. Estudar a lacuna de IDA entre escola privada e pública (1,7 ponto em 2025)", "Médio", "Média", "Moderada")]
tbl = s.shapes.add_table(len(rows), 4, Inches(0.6), Inches(1.95), Inches(12.1), Inches(4.7)).table
for j, w in enumerate([7.3, 1.4, 1.6, 1.8]):
    tbl.columns[j].width = Inches(w)
for i, row in enumerate(rows):
    tbl.rows[i].height = Inches(0.55)
    for j, text in enumerate(row):
        c = tbl.cell(i, j)
        c.margin_left, c.margin_right, c.margin_top, c.margin_bottom = Inches(0.12), Inches(0.08), Inches(0.04), Inches(0.04)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.fill.solid()
        c.fill.fore_color.rgb = NAVY if i == 0 else (TINT if i % 2 == 0 else WHITE)
        tf = c.text_frame
        tf.word_wrap = True
        r = tf.paragraphs[0].add_run()
        r.text = text
        r.font.name, r.font.size = BODY, Pt(15 if i else 14)
        r.font.bold = (i == 0) or (j == 1 and text == "Alto")
        r.font.color.rgb = WHITE if i == 0 else INK
        if j > 0:
            tf.paragraphs[0].alignment = PP_ALIGN.CENTER

# ============================================================================================= 13. do painel à Genie
s = new_slide("Do indicador à decisão: o gestor parte do painel e aprofunda na Genie", "Fonte: dashboard AI/BI e agente Genie (docs/dashboard.md, genie/resultados_validacao.md)", notes=(
    "Demonstração do fluxo pedido no Datathon. Passo 1: no painel, o KPI de defasagem severa sobe de 0,3% para 7,2% em 2025. Passo 2: na Genie, a pergunta 'Quantos alunos estão com defasagem severa em cada fase em 2025?' "
    "retorna a distribuição por fase, e a resposta foi validada contra um SQL de referência: fase 5 concentra 20 dos 74 casos e as fases 8 a 10 têm zero. "
    "Passo 3: a hipótese, apoiada na análise por aluno, é que a nova numeração das fases explica boa parte do salto; a recomendação é recalcular com tabela única antes de agir."))
steps = [("No painel", "7,2%", "A defasagem severa do grupo regular vai de 0,3% (2024) para 7,2% (2025). Onde ela se concentra?"),
         ("Na Genie", "fase 5", "\"Quantos alunos estão com defasagem severa em cada fase em 2025?\" A fase 5 concentra 20 dos 74 casos; as fases 8 a 10 têm zero. Resposta validada contra SQL."),
         ("Hipótese e ação", "+2,78", "A fase ideal dos mesmos alunos subiu +2,78 e a efetiva +2,22: a nova numeração explica boa parte. Recalcular com tabela única antes de agir.")]
for i, (h, n, d) in enumerate(steps):
    x = 0.6 + i * 4.18
    box(s, x, 1.95, 3.75, 3.75, name="Passo " + h)
    circle_num(s, x + 0.3, 2.2, 0.5, str(i + 1), BLUE if i < 2 else ORANGE, 18)
    tb(s, x + 1.0, 2.25, 2.6, 0.45, [runs(h, 20, True, NAVY, HEAD)], anchor=MSO_ANCHOR.MIDDLE)
    tb(s, x + 0.3, 3.0, 3.2, 0.8, [runs(n, 40, True, BLUE if i < 2 else ORANGE, HEAD)])
    tb(s, x + 0.3, 3.95, 3.2, 1.9, [runs(d, 14, color=INK)])
    if i < 2:
        ar = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + 3.78), Inches(3.7), Inches(0.36), Inches(0.4))
        ar.fill.solid()
        ar.fill.fore_color.rgb = MUTED
        ar.line.fill.background()
        ar.shadow.inherit = False
tb(s, 0.6, 6.0, 12.1, 0.8, [runs("A Genie responde sem SQL a comparações entre anos, análises por fase, diferenças entre grupos e indicadores associados a resultados, e declara o limite quando a pergunta não tem resposta segura (causalidade, evasão, dados pessoais).", 14, color=INK2)])

# ============================================================================================= 14. validação da Genie
s = new_slide("A Genie foi validada com 16 perguntas: de 81% para 100% após três ajustes", "Fonte: aba Benchmarks do agente Genie (genie/resultados_validacao.md); juiz de LLM do Databricks", notes=(
    "Cadastramos 16 benchmarks: 10 com SQL de referência e 6 de limite, que testam se a Genie reconhece o que não pode responder. No primeiro run, 13 de 16 foram aprovados. "
    "As três divergências: a contagem por pedra aplicava indevidamente o filtro do grupo regular; a defasagem por fase em 2025 usava a fase harmonizada em vez da fase do ano; e a pergunta 'o programa melhorou?' concluía causalidade. "
    "Ajustamos as instruções e o segundo run aprovou 16 de 16. Ressalva honesta: o conjunto é pequeno, as instruções foram ajustadas sobre as mesmas perguntas e cada run foi executado uma vez, "
    "então o resultado não garante o mesmo em perguntas novas."))
rows = [("Pergunta", "O que a Genie fez no 1º run", "Ajuste nas instruções"),
        ("Alunos por pedra em 2025", "Filtrou o grupo regular numa contagem simples e perdeu alunos", "Contagens simples incluem todos os grupos"),
        ("Defasagem severa por fase em 2025", "Usou a fase harmonizada: fase 0 saiu 8 em vez de 1", "Fase de um único ano vem da tabela de alunos"),
        ("O programa melhorou o desempenho?", "Concluiu causalidade", "Primeira frase: a base não permite afirmar causalidade")]
tbl = s.shapes.add_table(len(rows), 3, Inches(0.6), Inches(1.95), Inches(7.1), Inches(3.5)).table
for j, w in enumerate([2.0, 2.8, 2.3]):
    tbl.columns[j].width = Inches(w)
for i, row in enumerate(rows):
    tbl.rows[i].height = Inches(0.55 if i == 0 else 0.95)
    for j, text in enumerate(row):
        c = tbl.cell(i, j)
        c.margin_left, c.margin_right, c.margin_top, c.margin_bottom = Inches(0.1), Inches(0.08), Inches(0.04), Inches(0.04)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.fill.solid()
        c.fill.fore_color.rgb = NAVY if i == 0 else (TINT if i % 2 == 0 else WHITE)
        tf = c.text_frame
        tf.word_wrap = True
        r = tf.paragraphs[0].add_run()
        r.text = text
        r.font.name, r.font.size, r.font.bold = BODY, Pt(13 if i else 13), i == 0
        r.font.color.rgb = WHITE if i == 0 else INK
stat(s, 0.6, 5.65, 3.4, 1.15, "13 de 16", "1º run (81%)", ORANGE, 28, 13)
stat(s, 4.3, 5.65, 3.4, 1.15, "16 de 16", "2º run (100%)", BLUE, 28, 13)
from PIL import Image  # noqa: E402

im = Image.open(EV / "genie_benchmark_run2_16de16_100pct.jpg")
# tira a faixa amarela de aviso do site (só na área de conteúdo, x >= 200), mantendo o menu lateral intacto
h_new = im.height - 92
img = Image.new("RGB", (im.width, h_new))
img.paste(im.crop((0, 0, 200, h_new)), (0, 0))
img.paste(im.crop((200, 0, im.width, 48)), (200, 0))
img.paste(im.crop((200, 140, im.width, im.height)), (200, 48))
img.save(OUT / "_captura_genie_run2.png")
s.shapes.add_picture(str(OUT / "_captura_genie_run2.png"), Inches(8.0), Inches(1.95), width=Inches(4.7))
tb(s, 8.0, 6.0, 4.7, 0.9, [runs("Ressalva: conjunto pequeno, ajustado sobre as mesmas perguntas e executado uma vez por rodada. Os 100% não garantem o mesmo resultado em perguntas novas.", 13, color=INK2)])

# ============================================================================================= 15. limitações
s = new_slide("O que os dados não permitem afirmar e onde ler com cautela", SRC + "; docs/dicionario_metricas.md", notes=(
    "Resumo honesto das limitações. Não temos causalidade nem evasão. As avaliações IPV, IPP, IPS e IAA são subjetivas e com calibração que varia. A reestruturação das fases de 2025 afeta defasagem e comparação por fase. "
    "Há problemas de dados que corrigimos ou tratamos: RA renumerado, zeros em IAA, IEG de 2024 com outro método, ano de ingresso inconsistente. Os p-valores foram calculados sem correção para testes múltiplos."))
tb(s, 0.6, 1.95, 5.8, 0.4, [runs("Não dá para afirmar", 20, True, NAVY, HEAD)])
bullets(s, 0.6, 2.5, 5.9, ["Que o programa causou mudanças: não há grupo de controle.", "Quanto da queda do IDA em 2025 vem da reestruturação das fases.",
                          "Evasão: \"Ativo/Inativo\" é sempre \"Cursando\".", "Que a defasagem de 2025 piorou de verdade.",
                          "Que a regra de risco vale em anos futuros: um único teste, 71 eventos."], size=15, gap=0.82)
tb(s, 7.0, 1.95, 5.7, 0.4, [runs("Onde ler com cautela", 20, True, NAVY, HEAD)])
bullets(s, 7.0, 2.5, 5.7, ["IPV, IPP, IPS e IAA são avaliações subjetivas, de calibração instável entre anos.", "IEG de 2024 tem 726 valores distintos contra 54 a 75 nos outros anos.",
                          "O RA foi renumerado em 2025: 747 alunos vinculados pelo INDE histórico.", "190 zeros de IAA em 2023 e \"Ano ingresso\" inconsistente entre abas.",
                          "P-valores sem correção para testes múltiplos."], size=15, gap=0.82, color=ORANGE)

# ============================================================================================= 16. encerramento
s = prs.slides.add_slide(LAYOUT)
N["i"] += 1
s.background.fill.solid()
s.background.fill.fore_color.rgb = NAVY
t = s.shapes.title
t.left, t.top, t.width, t.height = Inches(0.8), Inches(0.9), Inches(11.7), Inches(1.1)
t.text_frame.word_wrap = True
t.text_frame.margin_left = t.text_frame.margin_top = t.text_frame.margin_right = t.text_frame.margin_bottom = 0
p = t.text_frame.paragraphs[0]
p.alignment = PP_ALIGN.LEFT
r = p.add_run()
r.text = "Três decisões para a gestão"
r.font.name, r.font.size, r.font.bold, r.font.color.rgb = HEAD, Pt(40), True, WHITE
decs = [("Fixar uma tabela única de fases e recalcular a defasagem histórica", "Sem isso, a defasagem de 2025 não pode ser comparada com a dos anos anteriores."),
        ("Usar a regra de prioridade em 2026", "157 alunos em prioridade Alta e 103 em Média, com base em 2025, para direcionar o acompanhamento."),
        ("Padronizar o identificador e registrar evasão e ponto de virada", "Todo ano. É o que torna possível medir efeito do programa e treinar um modelo preditivo de verdade.")]
for i, (h, d) in enumerate(decs):
    y = 2.4 + i * 1.45
    circle_num(s, 0.8, y + 0.05, 0.7, str(i + 1), BLUE, 24)
    tb(s, 1.8, y, 10.7, 1.3, [{"runs": runs(h, 24, True, WHITE, HEAD), "after": 4}, runs(d, 16, color=SOFT)])
s.notes_slide.notes_text_frame.text = ("Fechamento: três decisões concretas. A primeira destrava a leitura da defasagem; a segunda coloca a análise em uso já em 2026; a terceira é o investimento em dados que permite, no futuro, responder se o programa faz diferença.")

# ============================================================================================= 17. anexo
s = new_slide("Anexo: decisões técnicas que sustentam a análise", "Fonte: docs/decisoes_tecnicas.md; qualidade dos dados em docs/dq_checks.csv", notes=(
    "Anexo para consulta. Todas as decisões foram validadas com o grupo antes da análise. O relatório de qualidade e os scripts permitem reproduzir cada número."))
rows = [("Decisão", "Motivo"),
        ("Pedras são faixas de INDE, não fases; Q10 analisa pedras e fases Alfa a 10", "No documento PEDE, as fases vão de Alfa a 13"),
        ("Aluno: RA em 2022 a 2024; em 2025, vínculo por INDE histórico", "RA renumerado; vínculo validado em 498/498 e 329/329 casos"),
        ("Pedra: cortes 6, 7 e 8 observados na base", "Os cortes do PDF reproduzem só 66% a 72% das pedras gravadas"),
        ("Valores acima de 10 truncados só na camada ouro; INCLUIR vira nulo", "Bruto preservado e rastreável"),
        ("Médias e comparações só com o grupo regular", "Casa Mágica, Universitário e Formado têm metodologia própria"),
        ("Dados por aluno não vão para o GitHub público", "Menores de idade: só código, SQL, documentação e agregados"),
        ("Fases de 2025 traduzidas pela tabela de equivalência do documento", "Comparação entre 2024 e 2025 exige cautela")]
tbl = s.shapes.add_table(len(rows), 2, Inches(0.6), Inches(1.95), Inches(12.1), Inches(4.6)).table
for j, w in enumerate([6.6, 5.5]):
    tbl.columns[j].width = Inches(w)
for i, row in enumerate(rows):
    tbl.rows[i].height = Inches(0.55)
    for j, text in enumerate(row):
        c = tbl.cell(i, j)
        c.margin_left, c.margin_right, c.margin_top, c.margin_bottom = Inches(0.12), Inches(0.08), Inches(0.04), Inches(0.04)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        c.fill.solid()
        c.fill.fore_color.rgb = NAVY if i == 0 else (TINT if i % 2 == 0 else WHITE)
        c.text_frame.word_wrap = True
        r = c.text_frame.paragraphs[0].add_run()
        r.text = text
        r.font.name, r.font.size, r.font.bold = BODY, Pt(14), i == 0
        r.font.color.rgb = WHITE if i == 0 else INK

out = OUT / "Passos_Magicos_Datathon_Fase5.pptx"
prs.save(out)
print("Salvo:", out, "| slides:", len(prs.slides))
