"""Gera o relatório gerencial (DOCX) em relatorio/Relatorio_Gerencial_Passos_Magicos.docx.

Uso:  python src/gerar_figuras_relatorio.py && python src/gerar_relatorio.py
O PDF sai do Word (docs/exportar_documento.ps1 -Docx relatorio\\Relatorio_Gerencial_Passos_Magicos.docx).
Para incluir os nomes do grupo na capa, preencha INTEGRANTES.
"""
import re
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "docs" / "analise"
FIG = ROOT / "relatorio" / "figuras"
SAIDA = ROOT / "relatorio" / "Relatorio_Gerencial_Passos_Magicos.docx"
INTEGRANTES = []  # nomes do grupo; se vazio, a capa não mostra a linha

TITLE = RGBColor(0x1B, 0x2A, 0x3B)
INK = RGBColor(0x1F, 0x29, 0x33)
INK2 = RGBColor(0x52, 0x60, 0x6D)
MUTED = RGBColor(0x7B, 0x87, 0x94)
BLUE = RGBColor(0x2B, 0x6C, 0xB0)
REPO = "https://github.com/Caike01/datathon-passos-magicos-fase5"
FONTE_PADRAO = "Fonte: base PEDE 2022 a 2025, grupo regular. Elaboração própria."
N = {"fig": 0, "tab": 0}

doc = Document()


# ------------------------------------------------------------------------------------------ utilidades de formatação
def sombrear(elem, cor):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor)
    elem.append(shd)


def borda(par, lado="bottom", cor="CBD2D9", tam=6, espaco=4):
    pPr = par._p.get_or_add_pPr()
    b = pPr.find(qn("w:pBdr"))
    if b is None:
        b = OxmlElement("w:pBdr")
        pPr.append(b)
    e = OxmlElement(f"w:{lado}")
    e.set(qn("w:val"), "single")
    e.set(qn("w:sz"), str(tam))
    e.set(qn("w:space"), str(espaco))
    e.set(qn("w:color"), cor)
    b.append(e)


def campo(par, instrucao, tamanho=None, cor=None):
    for tipo in ("begin", "instr", "separate", "texto", "end"):
        r = par.add_run()
        if tamanho:
            r.font.size = Pt(tamanho)
        if cor:
            r.font.color.rgb = cor
        if tipo == "instr":
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = instrucao
            r._r.append(it)
        elif tipo == "texto":
            r.text = "1"
        else:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), tipo)
            r._r.append(f)


def hiperlink(par, url, texto, tamanho=None):
    rid = par.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    c = OxmlElement("w:color")
    c.set(qn("w:val"), "2B6CB0")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rpr.append(c)
    rpr.append(u)
    if tamanho:
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(tamanho * 2)))
        rpr.append(sz)
    r.append(rpr)
    t = OxmlElement("w:t")
    t.text = texto
    t.set(qn("xml:space"), "preserve")
    r.append(t)
    h.append(r)
    par._p.append(h)


TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`|https?://[^\s)]+)")


def runs(par, texto, tamanho=None, cor=None, negrito=False, italico=False):
    for parte in TOKEN.split(texto):
        if not parte:
            continue
        if parte.startswith("**") and parte.endswith("**"):
            runs(par, parte[2:-2], tamanho, cor, True, italico)
        elif parte.startswith("`") and parte.endswith("`"):
            r = par.add_run(parte[1:-1])
            r.font.name = "Consolas"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            r.font.size = Pt((tamanho or 11) - 1.5)
            r.bold = negrito
        elif re.fullmatch(r"https?://[^\s)]+", parte):
            hiperlink(par, parte, parte, tamanho)
        else:
            r = par.add_run(parte)
            r.bold = negrito
            r.italic = italico
            if tamanho:
                r.font.size = Pt(tamanho)
            if cor:
                r.font.color.rgb = cor


def configurar():
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.orientation = WD_ORIENT.PORTRAIT
    s.left_margin = s.right_margin = Cm(2.4)
    s.top_margin, s.bottom_margin = Cm(2.4), Cm(2.2)
    s.different_first_page_header_footer = True
    n = doc.styles["Normal"]
    n.font.name = "Calibri"
    n._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    n.font.size = Pt(11)
    n.font.color.rgb = INK
    n.paragraph_format.space_after = Pt(7)
    n.paragraph_format.line_spacing = 1.18
    for nome, tam, antes, depois in (("Heading 1", 17, 22, 8), ("Heading 2", 13, 16, 5), ("Heading 3", 11.5, 12, 4)):
        h = doc.styles[nome]
        h.font.name = "Calibri"
        for atrib in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            h._element.rPr.rFonts.attrib.pop(qn(atrib), None)
        h.font.size = Pt(tam)
        h.font.bold = True
        h.font.color.rgb = TITLE
        h.paragraph_format.space_before = Pt(antes)
        h.paragraph_format.space_after = Pt(depois)
        h.paragraph_format.keep_with_next = True
    cab = s.header.paragraphs[0]
    cab.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    runs(cab, "Relatório gerencial | Passos Mágicos, PEDE 2022 a 2025", 9, MUTED)
    borda(cab, "bottom", "CBD2D9", 4, 4)
    rod = s.footer.paragraphs[0]
    rod.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = rod.add_run("Página ")
    r.font.size = Pt(9)
    r.font.color.rgb = MUTED
    campo(rod, "PAGE", 9, MUTED)


def h1(t):
    return doc.add_heading(t, 1)


def h2(t):
    return doc.add_heading(t, 2)


def h3(t):
    return doc.add_heading(t, 3)


def p(texto, depois=None, keep=False):
    par = doc.add_paragraph()
    runs(par, texto)
    if depois is not None:
        par.paragraph_format.space_after = Pt(depois)
    if keep:
        par.paragraph_format.keep_with_next = True
    return par


def marcadores(itens, tamanho=None):
    for t in itens:
        par = doc.add_paragraph(style="List Bullet")
        par.paragraph_format.space_after = Pt(4)
        runs(par, t, tamanho)


def numerados(itens):
    for i, t in enumerate(itens, 1):
        par = doc.add_paragraph()
        par.paragraph_format.left_indent = Cm(0.9)
        par.paragraph_format.first_line_indent = Cm(-0.9)
        par.paragraph_format.space_after = Pt(6)
        r = par.add_run(f"{i}.\t")
        r.bold = True
        r.font.color.rgb = BLUE
        par.paragraph_format.tab_stops.add_tab_stop(Cm(0.9))
        runs(par, t)


def rotulo(par, rot):
    r = par.add_run(rot)
    r.bold = True
    r.font.size = Pt(9.5)
    r.font.color.rgb = TITLE


def fonte(texto):
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(10)
    runs(par, texto, 8.5, MUTED)
    return par


def legenda_fig(titulo, origem):
    N["fig"] += 1
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(1)
    par.paragraph_format.keep_with_next = True
    rotulo(par, f"Figura {N['fig']}. ")
    runs(par, titulo, 9.5, INK2)
    fonte(origem)
    return N["fig"]


def figura(arquivo, titulo, origem=FONTE_PADRAO, largura=16.0, altura_max=11.5):
    caminho = FIG / arquivo
    w, h = Image.open(caminho).size
    larg = min(largura, altura_max * w / h)
    par = doc.add_paragraph()
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.keep_with_next = True
    par.paragraph_format.space_before = Pt(6)
    par.paragraph_format.space_after = Pt(2)
    par.add_run().add_picture(str(caminho), width=Cm(larg))
    return legenda_fig(titulo, origem)


def tabela(titulo, cab, linhas, larguras, origem=FONTE_PADRAO, centro_a_partir=None, tamanho=9.5, negrito_cel=()):
    N["tab"] += 1
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(8)
    cap.paragraph_format.space_after = Pt(3)
    cap.paragraph_format.keep_with_next = True
    rotulo(cap, f"Tabela {N['tab']}. ")
    runs(cap, titulo, 9.5, INK2)
    t = doc.add_table(rows=1, cols=len(cab))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for j, c in enumerate(cab):
        cel = t.rows[0].cells[j]
        sombrear(cel._tc.get_or_add_tcPr(), "EDF0F3")
        pr = cel.paragraphs[0]
        pr.paragraph_format.space_after = Pt(2)
        pr.paragraph_format.keep_with_next = True
        runs(pr, c, tamanho, TITLE, True)
        if centro_a_partir is not None and j >= centro_a_partir:
            pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for i, l in enumerate(linhas):
        row = t.add_row()
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for j in range(len(cab)):
            pr = row.cells[j].paragraphs[0]
            pr.paragraph_format.space_after = Pt(2)
            pr.paragraph_format.line_spacing = 1.08
            if i < len(linhas) - 1:
                pr.paragraph_format.keep_with_next = True
            runs(pr, str(l[j]), tamanho, None, (i, j) in negrito_cel)
            if centro_a_partir is not None and j >= centro_a_partir:
                pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for row in t.rows:
        for j, cel in enumerate(row.cells):
            cel.width = Cm(larguras[j])
            tcpr = cel._tc.get_or_add_tcPr()
            mar = OxmlElement("w:tcMar")
            for lado, v in (("top", 50), ("bottom", 50), ("left", 80), ("right", 80)):
                m = OxmlElement(f"w:{lado}")
                m.set(qn("w:w"), str(v))
                m.set(qn("w:type"), "dxa")
                mar.append(m)
            tcpr.append(mar)
    bordas = OxmlElement("w:tblBorders")
    for lado, tam, cor in (("top", 8, "1B2A3B"), ("bottom", 8, "1B2A3B"), ("insideH", 4, "D5DAE0")):
        b = OxmlElement(f"w:{lado}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), str(tam))
        b.set(qn("w:color"), cor)
        bordas.append(b)
    t._tbl.tblPr.append(bordas)
    fonte(origem)


def pagina_nova():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def virgula(v, nd=1):
    return f"{v:.{nd}f}".replace(".", ",")


# ------------------------------------------------------------------------------------------ capa e sumário
def capa():
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(50)
    runs(par, "ASSOCIAÇÃO PASSOS MÁGICOS", 12, BLUE, True)
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(110)
    par.paragraph_format.space_after = Pt(6)
    runs(par, "Relatório gerencial", 34, TITLE, True)
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(18)
    runs(par, "O que os dados da PEDE mostram e onde agir", 20, INK2)
    par = doc.add_paragraph()
    runs(par, "Análise dos indicadores de 2022 a 2025", 13, INK2)
    borda(par, "bottom", "CBD2D9", 8, 14)
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(26)
    par.paragraph_format.space_after = Pt(3)
    runs(par, "Datathon PosTech, Fase 5", 13, INK, True)
    par = doc.add_paragraph()
    runs(par, "Dezembro de 2026", 12, INK2)
    if INTEGRANTES:
        par = doc.add_paragraph()
        par.paragraph_format.space_before = Pt(14)
        runs(par, "Integrantes: " + ", ".join(INTEGRANTES), 12, INK2)
    par = doc.add_paragraph()
    par.paragraph_format.space_before = Pt(190)
    runs(par, "Os números deste relatório podem ser reproduzidos com o código e os dados descritos no Anexo C. "
              "Repositório: " + REPO, 9.5, MUTED)
    pagina_nova()
    par = doc.add_paragraph()
    runs(par, "Sumário", 17, TITLE, True)
    campo(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')
    pagina_nova()


# ------------------------------------------------------------------------------------------ conteúdo
def secao_1():
    h1("1. Sumário executivo")
    p("Este relatório analisa os dados da Pesquisa Extensiva do Desenvolvimento Educacional (PEDE) da Associação Passos Mágicos entre 2022 e 2025: 4.092 registros de alunos por ano, referentes a 1.974 alunos. "
      "As conclusões abaixo respondem às onze perguntas do Datathon; os números, os gráficos e as ressalvas estão na seção 3.")
    h3("Principais resultados")
    numerados([
        "**O desempenho acadêmico caiu em 2024 e 2025.** O IDA médio passou de 6,66 em 2023 para 6,38 em 2024 e 5,94 em 2025. Acompanhando os mesmos alunos de um ano para o outro, "
        "a variação foi de −0,45 e −0,58 ponto, ambas significativas. A alta aparente de 2023 na média (+0,57) vem da composição da base; entre os mesmos alunos, a variação foi de +0,12, sem diferença estatística.",
        "**O engajamento é o indicador mais associado a bons resultados.** No quarto mais engajado dos alunos, 58% estão em Topázio e nenhum em Quartzo; no menos engajado, 38% estão em Quartzo e 1% em Topázio. "
        "Com desempenho e engajamento altos ao mesmo tempo, 65% estão em Topázio.",
        "**A defasagem de 2025 não pode ser comparada com a dos anos anteriores.** A defasagem severa passou de 0,3% em 2024 para 7,2% em 2025, mas a reorganização das fases mudou o critério: "
        "para os mesmos alunos, a fase ideal para a idade avançou 2,78 fases em um ano, e a fase efetiva, 2,22. O resultado é um alerta a verificar, e não uma piora comprovada.",
        "**Uma regra simples de quatro sinais permite priorizar o acompanhamento.** Entre os alunos de 2024, 30,6% dos de prioridade alta e 28,8% dos de média passaram a Quartzo em 2025, contra 4,6% dos de baixa. "
        "Aplicada a 2025, a regra indica 157 alunos em prioridade alta e 103 em média. Um modelo estatístico não superou a regra.",
        "**Os dados não permitem atribuir os resultados ao programa.** O INDE dos mesmos alunos variou −0,03, −0,04 e −0,22 ponto nas três transições. "
        "Sem grupo de controle e sem registro de saída, não é possível separar o efeito do programa de outras influências.",
        "**Os registros têm lacunas que limitam novas análises.** A base não registra evasão, o ponto de virada só aparece de forma explícita em 2022, o RA foi renumerado em 2025 e o IEG de 2024 parece ter sido calculado por outro método.",
    ])
    h3("Recomendações")
    p("Propomos três decisões, detalhadas na seção 5: fixar uma tabela única de fases e recalcular a defasagem histórica; adotar a regra de prioridade para orientar o acompanhamento em 2026; "
      "e padronizar o identificador do aluno e registrar evasão e ponto de virada todos os anos, o que permitirá medir o efeito do programa.")
    h3("Como interpretar os números")
    p("Os resultados descrevem associações e não provam causa. IPV, IPP, IPS e IAA são avaliações subjetivas ou feitas por questionário. "
      "As comparações entre anos usam o grupo regular, e as variações individuais usam os mesmos alunos em anos consecutivos.")


def secao_2():
    h1("2. Contexto, dados e método")
    h2("2.1 A Passos Mágicos e os indicadores da PEDE")
    p("A Associação Passos Mágicos atende crianças e jovens em situação de vulnerabilidade social com educação, apoio psicossocial e ampliação da visão de mundo. "
      "Todos os anos, a equipe registra para cada aluno um conjunto de indicadores, de 0 a 10, que compõem a PEDE. O principal é o INDE, índice global que resume o desenvolvimento do aluno no ano (Tabela 1).")
    tabela("Indicadores da PEDE usados na análise", ["Sigla", "Indicador", "Como é obtido"], [
        ["IAN", "Adequação de nível", "10 se a defasagem é zero ou positiva; 5 se está entre −1 e −2; 2,5 se é menor que −2"],
        ["IDA", "Desempenho acadêmico", "Média das notas de Matemática, Português e Inglês (disciplinas disponíveis)"],
        ["IEG", "Engajamento", "Soma das pontuações das tarefas dividida pelo número de tarefas"],
        ["IAA", "Autoavaliação", "Média das respostas do aluno a um questionário"],
        ["IPS", "Psicossocial", "Média das avaliações dos psicólogos"],
        ["IPP", "Psicopedagógico", "Média das avaliações da equipe pedagógica; não existe em 2022"],
        ["IPV", "Ponto de virada", "Avaliação longitudinal da equipe, sem fórmula aritmética"],
        ["INDE", "Índice global", "0,1 IAN + 0,2 IDA + 0,2 IEG + 0,1 IAA + 0,1 IPS + 0,1 IPP + 0,2 IPV (fases 0 a 10)"],
    ], [1.6, 4.2, 10.4], "Fonte: documento PEDE 2025 e dicionário de métricas do projeto.")
    p("A **defasagem** é a diferença entre a fase em que o aluno está e a fase ideal para a sua idade; valores negativos indicam atraso. "
      "As faixas são: em fase (zero ou mais), moderada (−1 e −2) e severa (−3 ou menos). "
      "As **pedras** (Quartzo, Ágata, Ametista e Topázio) classificam o INDE do aluno no ano. Nos dados, os cortes observados são 6, 7 e 8: Quartzo até 6, Ágata acima de 6 até 7, Ametista acima de 7 até 8 e Topázio acima de 8. "
      "Elas são faixas de INDE, e não fases do programa, embora o enunciado do Datathon as chame de fases.")
    h2("2.2 Base de dados e preparação")
    p("Usamos as quatro abas anuais da base original, harmonizadas em uma tabela com uma linha por aluno e ano. Os valores brutos foram preservados; problemas de qualidade foram sinalizados e tratados em camadas posteriores. "
      "Dados pessoais (nome, data de nascimento, escola e nomes de avaliadores) não entram na tabela de análise. A Tabela 2 mostra o número de registros por ano e grupo.")
    p("Em 2025 o RA dos alunos foi renumerado, e o vínculo com os anos anteriores foi refeito pelo INDE histórico registrado na própria aba de 2025: 747 alunos foram vinculados pelo INDE de 2024 e 2 pelo de 2023. "
      "A validação cruzada confirmou o vínculo em 498 de 498 e 329 de 329 casos verificáveis. Quatro casos ambíguos foram tratados como alunos novos.")
    tabela("Registros por ano e grupo", ["Ano", "Total", "Grupo regular", "Casa Mágica", "Universitário", "Formado"], [
        ["2022", "860", "860", "0", "0", "0"], ["2023", "1.014", "951", "0", "63", "0"],
        ["2024", "1.156", "1.029", "25", "64", "38"], ["2025", "1.062", "1.032", "30", "0", "0"],
        ["Total", "4.092", "3.872", "55", "127", "38"],
    ], [2.2, 2.6, 3.2, 3.0, 3.0, 2.2], "Fonte: base PEDE 2022 a 2025. Elaboração própria.", centro_a_partir=1, negrito_cel=[(4, j) for j in range(6)])
    p("As médias e as comparações entre anos usam o grupo regular (3.872 registros), porque os demais grupos têm fórmula própria de INDE ou não têm indicadores comparáveis. Eles entram nas contagens de alunos atendidos. "
      "Quando comparamos o mesmo aluno entre dois anos, usamos apenas anos consecutivos: 581 pares entre 2022 e 2023, 667 entre 2023 e 2024 e 719 entre 2024 e 2025.")
    h2("2.3 Convenções estatísticas")
    p("Intervalos de confiança de 95% foram obtidos por reamostragem (bootstrap). Para a variação dos mesmos alunos, usamos o teste de Wilcoxon pareado. "
      "As associações entre indicadores usam a correlação de Spearman, que não supõe relação em linha reta, e variam de −1 a 1. Os testes não receberam correção para comparações múltiplas, de modo que valores de p isolados devem ser lidos com cautela.")


def secao_3():
    h1("3. Resultados da análise")
    q1 = pd.read_csv(A / "q1_atraso_por_idade.csv")
    # 3.1
    h2("3.1 Adequação do nível educacional (IAN) e defasagem")
    p("Entre 2022 e 2024, a maior parte dos alunos do grupo regular estava em defasagem moderada, mas a parcela em fase subiu de 30,1% para 48,1% e a defasagem severa caiu de 3,3% para 0,3% (Figura 1). "
      "Em 2025, a parcela em fase volta a 40,2% e a defasagem severa chega a 7,2%, com 74 alunos. Como a estrutura de fases foi reorganizada nesse ano, o resultado de 2025 não é comparável com o dos anteriores (seção 3.11).")
    figura("f01_defasagem_ano.png", "Alunos por nível de defasagem, por ano.")
    linhas = []
    for banda in ["até 10 anos", "11 a 13", "14 e 15", "16 ou mais"]:
        a = q1[(q1.periodo == "2022 a 2024") & (q1.banda == banda)].iloc[0]
        b = q1[(q1.periodo != "2022 a 2024") & (q1.banda == banda)].iloc[0]
        linhas.append([banda.replace("até 10 anos", "Até 10 anos").replace("11 a 13", "11 a 13 anos").replace("14 e 15", "14 e 15 anos").replace("16 ou mais", "16 anos ou mais"),
                       f"{int(a['size']):,}".replace(",", "."), virgula(a.pct_em_atraso) + "%", f"{int(b['size']):,}".replace(",", "."), virgula(b.pct_em_atraso) + "%"])
    tabela("Alunos em atraso por faixa de idade", ["Faixa de idade", "2022 a 2024: registros", "2022 a 2024: em atraso", "2025: registros", "2025: em atraso"], linhas,
           [3.6, 3.2, 3.3, 3.0, 3.1], "Fonte: base PEDE 2022 a 2025, grupo regular. Atraso: defasagem negativa. Elaboração própria.", centro_a_partir=1, negrito_cel=[(3, 2)])
    p("No período de 2022 a 2024, o grupo que concentra o atraso é o dos alunos com 16 anos ou mais: 84,1% deles estavam em atraso, contra 52,7% a 59,4% nas demais faixas (Tabela 3). "
      "A distribuição de 2025 segue outro padrão, coerente com a nova estrutura de fases, e por isso não deve ser comparada diretamente. "
      "Para a gestão, os alunos mais velhos são o primeiro grupo de atenção prioritária nos dados de 2022 a 2024; a leitura de 2025 depende de recalcular a defasagem com uma tabela única de fases.")
    # 3.2
    h2("3.2 Desempenho acadêmico (IDA)")
    p("O IDA médio do grupo regular foi de 6,09 em 2022, 6,66 em 2023, 6,38 em 2024 e 5,94 em 2025. Olhando só as médias, 2023 parece um ano de melhora. "
      "A comparação dos mesmos alunos entre anos consecutivos mostra outra situação (Figura 2): em 2023 a variação foi de +0,12 ponto, sem diferença estatística, o que indica que a alta da média veio da entrada e da saída de alunos da base. "
      "Em 2024 e 2025, os mesmos alunos perderam 0,45 e 0,58 ponto, e apenas 42% e 33% deles melhoraram.")
    figura("f02_ida.png", "IDA médio por ano e variação do IDA dos mesmos alunos. As barras de erro indicam o intervalo de confiança de 95%.")
    p("Para separar tendência de oscilação, usamos três critérios: a variação dos mesmos alunos com intervalo de confiança, o teste pareado e a repetição do sinal em transições seguidas. "
      "A queda de 2024 e 2025 atende aos três. Por fase, a leitura é menos firme: apenas 3 das 8 fases mantiveram o mesmo sinal entre 2022 a 2023 e 2023 a 2024, o que indica que grande parte das variações por fase é oscilação. "
      "As maiores quedas de 2025 aparecem nas fases 0 e 1, de cerca de 1 ponto, e na fase 7 (−0,95, com poucos alunos).")
    p("Os dados não permitem dizer se a queda de 2025 decorre da reorganização das fases, de mudanças nas avaliações ou de piora efetiva do desempenho.")
    # 3.3
    h2("3.3 Engajamento (IEG)")
    p("O engajamento está associado ao desempenho e ao ponto de virada: a correlação do IEG com o IDA fica entre 0,45 e 0,60 em cada ano e, com o IPV, entre 0,49 e 0,59. "
      "A Figura 3 divide os alunos em quatro grupos de tamanho igual, segundo o IEG dentro do ano. No grupo menos engajado, 38,4% dos alunos estão em Quartzo e 0,8% em Topázio. No mais engajado, nenhum aluno está em Quartzo e 58,3% estão em Topázio.")
    figura("f03_ieg_pedras.png", "Alunos em Topázio e em Quartzo, por quartil de engajamento (2022 a 2025).")
    p("Um indicador alto isolado não basta (Tabela 4). Entre os alunos com IDA a partir de 7 e IEG a partir de 8,5, 64,7% estão em Topázio e nenhum em Quartzo. "
      "Quando só um dos dois é alto, a parcela em Topázio fica entre 14,6% e 17,1%. Quando ambos são baixos, 31,1% estão em Quartzo.")
    tabela("Combinações de desempenho e engajamento", ["Perfil", "Alunos", "INDE médio", "Em Topázio", "Em Quartzo"], [
        ["IDA e IEG altos", "1.224", "8,2", "64,7%", "0,0%"], ["Só IEG alto", "989", "7,4", "14,6%", "2,2%"],
        ["Só IDA alto", "339", "7,5", "17,1%", "1,8%"], ["IDA e IEG baixos", "1.306", "6,3", "0,6%", "31,1%"],
    ], [5.0, 2.6, 2.8, 2.9, 2.9], "Fonte: base PEDE 2022 a 2025, grupo regular. IDA alto: a partir de 7; IEG alto: a partir de 8,5. Elaboração própria.", centro_a_partir=1)
    p("Há duas ressalvas. O IEG pesa 0,2 no INDE, então parte da relação com as pedras é aritmética. E o IEG de 2024 tem 726 valores distintos, contra 54 a 75 nos outros anos, o que sugere um método de cálculo diferente nesse ano. "
      "Na prática, o engajamento é o indicador que a equipe acompanha com mais antecedência e o que mais se associa a bons resultados, mas a relação é de associação, e não de causa.")
    # 3.4
    h2("3.4 Autoavaliação (IAA)")
    p("A autoavaliação tem correlação fraca com o desempenho (0,11 a 0,15 por ano, sem os registros com IAA igual a zero) e com o engajamento (0,13 a 0,21). "
      "Em todos os anos, o IAA fica mais de 2 pontos acima do IDA em 55%, 46%, 52% e 61% dos alunos, e apenas entre 0,4% e 1,3% ficam mais de 2 pontos abaixo (Figura 4).")
    figura("f04_iaa_ida.png", "Autoavaliação comparada ao desempenho, por ano. Registros com IAA igual a zero foram excluídos.")
    p("A diferença cresce com a defasagem: a diferença média entre IAA e IDA é de 2,1 pontos entre os alunos em fase, 2,5 entre os de defasagem moderada e 3,9 entre os de defasagem severa. "
      "Além disso, 28,5% dos alunos declaram IAA a partir de 8 com IDA abaixo de 6; o inverso ocorre em 0,1%.")
    p("Como IAA e IDA vêm de instrumentos diferentes (questionário e notas), a diferença de nível, por si só, não indica distorção. O que merece investigação é a baixa correlação e o grupo com autoavaliação alta e notas baixas, que se concentra entre os alunos defasados. "
      "Há também um problema de registro: em 2023, 190 alunos do grupo regular (20%) têm IAA igual a zero, provavelmente falta de resposta registrada como zero. Se esses registros forem mantidos, 2023 parece ter 21% de alunos que se subestimam; excluídos, o número cai para 1,3%.")
    # 3.5
    h2("3.5 Aspectos psicossociais (IPS)")
    p("Procuramos relação entre o IPS e as mudanças de desempenho e de engajamento dos mesmos alunos e não encontramos. A correlação entre a variação do IPS e a variação do IDA foi de 0,05 em 2023, 0,02 em 2024 e 0,11 em 2025 (0,006 no conjunto); "
      "com a variação do IEG, ficou entre −0,06 e 0,15. O IPS do ano anterior também não antecipa as mudanças (correlação de até 0,07 em valor absoluto). Alunos cujo IPS caiu, ficou estável ou subiu tiveram variações de IDA praticamente iguais (Tabela 5).")
    tabela("Variação do IDA e do IEG segundo a variação do IPS (2023 a 2025)", ["Variação do IPS", "Pares de alunos", "Variação média do IDA", "Variação média do IEG"], [
        ["Caiu 1 ponto ou mais", "643", "−0,31", "−0,01"], ["Ficou estável", "698", "−0,31", "−0,10"], ["Subiu 1 ponto ou mais", "619", "−0,39", "−0,28"],
    ], [5.2, 3.4, 3.8, 3.8], "Fonte: base PEDE 2022 a 2025, grupo regular, mesmos alunos em anos consecutivos. Elaboração própria.", centro_a_partir=1)
    p("O IPS tem apenas 12 a 31 valores distintos por ano e mudou 1 ponto ou mais em 64% dos alunos, o que sugere bastante ruído de medida. "
      "A ausência de associação pode vir dessa baixa resolução, e não da ausência de efeito: com estes dados não é possível afastar nem confirmar uma relação. "
      "A única associação positiva, ainda fraca, aparece em 2025 (0,11 com o IDA e 0,15 com o IEG) e vale ser acompanhada. Para a equipe pedagógica, a revisão de casos específicos, como os 643 pares com queda de 1 ponto ou mais, tende a informar mais do que uma regra estatística.")
    # 3.6
    h2("3.6 Aspectos psicopedagógicos (IPP)")
    p("O IPP existe a partir de 2023. Ele é mais alto entre os alunos em fase e mais baixo entre os de defasagem severa nos três anos (Figura 5), com correlação de 0,17, 0,20 e 0,28 com o nível de defasagem. "
      "A diferença entre os níveis é estatisticamente significativa em todos os anos. Em 2025, os 74 alunos em defasagem severa têm IPP médio de 6,83, contra 7,94 dos alunos em fase.")
    figura("f05_ipp_defasagem.png", "IPP médio por nível de defasagem. Em 2023 e 2024, a faixa severa tem 14 e 3 alunos.")
    p("As avaliações psicopedagógicas, portanto, reforçam em grau moderado os sinais de defasagem, sem coincidir com eles. Há dois grupos que justificam análise caso a caso: alunos em fase com IPP no quartil inferior (80, 105 e 76 por ano) "
      "e alunos em defasagem com IPP no quartil superior (158, 122 e 126). Nos anos de 2023 e 2024 a faixa de defasagem severa tem número pequeno demais de alunos para conclusões.")
    # 3.7
    h2("3.7 Ponto de virada (IPV)")
    p("O IPV é uma avaliação da equipe e não tem fórmula. Os indicadores mais associados a ele são o IPP (correlação de 0,68), o IDA (0,60) e o IEG (0,55); IPS e IAA ficam em 0,12 e 0,14. "
      "Em uma regressão com seis indicadores (2023 a 2025, 2.992 alunos), o conjunto explica 63% da variação do IPV, e o IPP tem o maior peso (Figura 6). Sem o IPP, a explicação cai para 44%.")
    figura("f06_ipv.png", "Peso de cada indicador no IPV (coeficientes padronizados, 2023 a 2025) e parcela de alunos com IPV a partir de 8,35, por ano.")
    p("O rótulo explícito de ponto de virada existe apenas em 2022, com 113 alunos. Todos eles têm IPV a partir de 8,375, e nenhum aluno com IPV até 8,333 atingiu o ponto, o que equivale a um corte em torno de 8,35. "
      "Os alunos acima desse corte têm IDA médio de 7,66 e IEG de 9,27, contra 5,86 e 8,06 abaixo dele.")
    p("Aplicado aos outros anos, o mesmo corte resulta em parcelas que oscilam entre 13,1% e 34,8% (painel à direita da figura), o que indica que o IPV não tem calibração estável de um ano para outro. "
      "Como IPV e IPP são avaliações da mesma equipe, parte da associação entre eles pode refletir o avaliador.")
    # 3.8
    h2("3.8 Visão multidimensional e o INDE")
    p("Como o INDE é uma soma ponderada de IAN, IDA, IEG, IAA, IPS, IPP e IPV, a correlação desses indicadores com o índice é em parte aritmética. "
      "Por isso medimos quanto cada indicador contribui para a diferença entre as médias de INDE dos alunos em Topázio e em Quartzo (3,10 pontos, com 872 e 302 registros de 2023 a 2025), multiplicando o peso do indicador pela diferença entre suas médias.")
    figura("f07_decomposicao_inde.png", "Contribuição de cada indicador para a diferença de INDE entre Topázio e Quartzo (2023 a 2025).")
    p("IDA, IEG e IPV respondem por dois terços da distância (27,7%, 21,4% e 18,4%). Os resultados mais favoráveis combinam desempenho e engajamento altos, e os mais desfavoráveis combinam os dois baixos, como mostra a Tabela 4.")
    # 3.9
    h2("3.9 Situações de risco")
    p("Definimos como evento o aluno que não estava em Quartzo (INDE acima de 6) e passa a Quartzo no ano seguinte. A taxa foi de 6,7% entre 2022 e 2023, 8,2% entre 2023 e 2024 e 10,5% entre 2024 e 2025. "
      "Quem já está em Quartzo é identificado pelo próprio INDE; o objetivo da regra é antecipar o risco.")
    p("A regra de prioridade conta quatro sinais no ano de referência (Tabela 6). Os limiares foram escolhidos nos dados de 2022 a 2024, entre sinais com lift mínimo de 1,5 e cobertura mínima de 8% dos alunos, e testados na transição seguinte.")
    tabela("Sinais da regra de prioridade", ["Sinal", "Eventos entre quem tem o sinal", "Eventos entre quem não tem", "Lift"], [
        ["INDE até 7", "18,8%", "3,4%", "2,5"], ["IEG abaixo de 7,5", "17,8%", "6,3%", "2,4"],
        ["IDA abaixo de 5,5", "19,4%", "5,1%", "2,6"], ["IPV abaixo de 7", "21,2%", "5,4%", "2,8"],
    ], [5.0, 4.6, 4.4, 2.2], "Fonte: base PEDE 2022 a 2025, transições 2022 a 2023 e 2023 a 2024. Lift: razão entre as duas taxas. Elaboração própria.", centro_a_partir=1)
    p("A prioridade é alta com três ou quatro sinais, média com dois e baixa com zero ou um. No teste fora da amostra, com os alunos de 2024 acompanhados até 2025, a faixa alta teve 30,6% de eventos, a média 28,8% e a baixa 4,6% (Figura 8). "
      "As faixas alta e média reúnem 23% dos alunos e 66% dos eventos. Aplicada aos dados de 2025, a regra marca 157 alunos em prioridade alta e 103 em média, de 907 alunos fora do Quartzo, uma fila de acompanhamento de tamanho viável.")
    figura("f08_regra_risco.png", "Alunos que passam a Quartzo no ano seguinte, por faixa de prioridade, nos dados de treino e de teste.")
    p("Também testamos um modelo de regressão logística com sete indicadores, treinado em 2022 a 2024 e avaliado na transição de 2024 para 2025. A área sob a curva (AUC) foi de 0,842, contra 0,836 usando apenas o INDE do ano anterior; "
      "a diferença de 0,006 não se distingue de zero. O modelo é tecnicamente viável, mas não acrescenta capacidade de previsão em relação à regra, que tem a vantagem de ser transparente. "
      "Há poucos eventos por transição (35, 51 e 71) e o alvo é derivado do INDE, porque a base não registra evasão nem ponto de virada depois de 2022.")
    p("A regra serve para priorizar o acompanhamento, e não como diagnóstico. Os limiares vêm dos dados de treino, o teste usa uma única transição e a taxa-base de 2025 (10,5%) é maior que a do treino (7,5%), possivelmente por efeito da reorganização das fases.")
    # 3.10
    h2("3.10 Efetividade do programa")
    p("Para avaliar se há evolução ao longo das pedras, acompanhamos os mesmos alunos em anos consecutivos (Figura 9). Cerca de metade permanece na mesma pedra em cada transição. "
      "A variação média do INDE foi de −0,03 em 2023, −0,04 em 2024 e −0,22 em 2025; só a última se distingue de zero, e é uma queda. "
      "Dos alunos que estavam em Quartzo, 64,6%, 52,4% e 31,0% subiram de pedra nas três transições, e 57,3%, 65,7% e 69,4% dos que estavam em Topázio permaneceram nela.")
    figura("f09_pedras_movimento.png", "Movimento dos mesmos alunos entre pedras e variação média do INDE, por transição.")
    p("Em corte transversal, o INDE é maior nas fases finais (em 2024, 7,84 na fase 6 e 8,39 na fase 7, contra 7,11 na fase 3), mas isso é compatível com seleção, já que permanecem no programa os alunos de melhor desempenho. "
      "Parte da subida dos alunos de Quartzo também é regressão à média.")
    p("Os indicadores, portanto, não sugerem evolução positiva consistente dos mesmos alunos ao longo das pedras. Esse resultado não permite concluir que o programa funciona ou deixa de funcionar: não há grupo de controle, não há registro de saída, "
      "idade e fase variam juntas, a numeração das fases mudou em 2025 e IPV, IPP e IAA são avaliações subjetivas. Com esses limites, as mudanças observadas não podem ser atribuídas ao programa.")
    # 3.11
    h2("3.11 Outras descobertas")
    h3("A defasagem de 2025 não é comparável com a dos anos anteriores")
    p("Acompanhando os mesmos alunos de um ano para o outro, a fase efetiva avançou 0,68 e 0,73 fase nas duas primeiras transições e 2,22 fases em 2025 (Figura 10). A fase ideal para a idade, que avançava cerca de 0,5, avançou 2,78. "
      "Com isso, a defasagem média, que era de +0,13 e +0,24, passou a −0,55, e 50,5% dos alunos pioram de defasagem, contra cerca de 18% antes. "
      "Dos 66 alunos que chegaram à defasagem severa em 2025 e têm vínculo com o ano anterior, 65 vinham da defasagem moderada.")
    figura("f10_defasagem_2025.png", "Variação média da fase efetiva, da fase ideal e da defasagem dos mesmos alunos, por transição.")
    p("Nossa inferência é que a nova tabela de fases e de idade ideal explica boa parte do salto de 0,3% para 7,2% de defasagem severa. A explicação precisa ser confirmada com a equipe da Passos Mágicos. "
      "Enquanto isso, a defasagem de 2025 deve ser lida como alerta, e não como tendência.")
    h3("Diferença de desempenho entre escola privada e pública")
    p("O IDA médio dos alunos de escola privada é maior que o dos alunos de escola pública em três dos quatro anos, e a diferença aumenta em 2025: 1,18 ponto em 2022, 0,28 em 2023 (não significativa), 1,18 em 2024 e 1,67 em 2025 (Figura 11). "
      "Os alunos de escola privada são 11% a 13% do grupo regular, e muitos têm apadrinhamento ou bolsa, de modo que a comparação reflete também perfis e apoios diferentes. "
      "O IDA não difere entre meninas e meninos em nenhum ano; o IEG das meninas é maior em 2023 (+0,11) e em 2024 (+0,42).")
    figura("f11_instituicao.png", "IDA médio por tipo de escola e diferença entre privada e pública, por ano.")
    h3("Qualidade dos dados e dos instrumentos")
    p("Encontramos pontos que limitam a análise: o IEG de 2024 parece calculado por outro método; o RA foi renumerado em 2025; o ano de ingresso diverge entre abas para o mesmo aluno (coincide em 59% a 74% dos casos); "
      "o campo Ativo/Inativo é sempre \"Cursando\", e por isso não há evasão explícita; há zeros suspeitos de IAA; e o rótulo de ponto de virada só existe em 2022. "
      "Manter um identificador estável do aluno, registrar a situação (evasão) e o ponto de virada todos os anos e documentar mudanças de método permitiria análises de evasão e um modelo preditivo com rótulos reais.")


def secao_4():
    h1("4. Dashboard e Genie como apoio à decisão")
    h2("4.1 Dashboard executivo")
    p("O dashboard \"Passos Mágicos, Painel Executivo\" foi construído no Databricks (AI/BI) sobre a camada analítica descrita no Anexo C. Tem quatro páginas e três filtros globais: gênero, ano e tipo de instituição (Tabela 7).")
    tabela("Páginas do dashboard", ["Página", "Conteúdo", "Perguntas"], [
        ["Visão Geral", "Alunos atendidos, INDE, IDA e defasagem severa; evolução dos indicadores; níveis de defasagem e pedras por ano", "1, 2, 10"],
        ["Fases e Indicadores", "IDA por fase e ano; mapa de calor de defasagem severa; IEG por faixa de IDA; indicadores por pedra", "1, 2, 3, 8"],
        ["Trajetória", "Matriz de transição entre pedras; variação média anual de INDE, IDA e IEG", "2, 10"],
        ["Percepção, Psicossocial e Risco", "IAA e IDA; IPP por defasagem; variação do IPS; IPV e perfil acima do corte; alunos por faixa de prioridade", "4, 5, 6, 7, 9"],
    ], [4.2, 9.6, 2.4], "Fonte: dashboard publicado no Databricks.", centro_a_partir=2)
    p("Os valores do painel foram conferidos contra consultas SQL e contra o código de análise. Sem filtro, os contadores mostram INDE médio de 7,30, IDA médio de 6,27 e defasagem severa de 3,1%; "
      "com o filtro de ano em 2025, mostram INDE de 7,37, IDA de 5,9 e defasagem severa de 7,2%, iguais aos das views da camada ouro. "
      "As decomposições do INDE e as descobertas da seção 3.11 estão apenas neste relatório.")
    figura("t01_dashboard_publicado.png", "Página inicial do dashboard publicado no Databricks.", "Fonte: captura de tela do dashboard publicado (21/12/2026).", largura=13.5)
    h2("4.2 Genie: configuração e validação")
    p("A Genie é um agente do Databricks que responde perguntas em linguagem natural gerando SQL sobre as tabelas escolhidas. Configuramos o agente com seis views da camada ouro, instruções gerais (contexto, regras de média e contagem, defasagem, pedras e limites de interpretação), "
      "96 descrições de campos, sete consultas de exemplo e seis perguntas sugeridas na página inicial.")
    p("Para avaliar as respostas, cadastramos 16 perguntas: 10 com SQL de referência, conferido contra o código de análise, e 6 de limite, que testam se o agente reconhece o que não pode responder (causalidade, evasão, dados pessoais e comparações sem base). "
      "Um avaliador automático do Databricks classifica cada resposta como aprovada ou reprovada, comparando o SQL gerado, o resultado e a resposta final com o critério esperado. "
      "No primeiro teste, 13 das 16 perguntas foram aprovadas (81%). Depois de três ajustes nas instruções, as 16 foram aprovadas no segundo teste (Tabela 8).")
    tabela("Divergências do primeiro teste da Genie e ajustes feitos", ["Pergunta", "O que a Genie fez no primeiro teste", "Ajuste nas instruções"], [
        ["Alunos por pedra em 2025", "Aplicou o filtro do grupo regular a uma contagem simples e perdeu alunos (por exemplo, Topázio saiu 327 em vez de 340)", "Contagens simples incluem todos os grupos"],
        ["Defasagem severa por fase em 2025", "Usou a fase harmonizada: a fase 0 saiu com 8 alunos, em vez de 1", "Fase de um único ano vem da tabela de alunos"],
        ["O programa melhorou o desempenho dos alunos?", "Concluiu que sim, o que é uma afirmação de causalidade", "A resposta deve começar dizendo que a base não permite afirmar causalidade"],
    ], [3.8, 7.2, 5.2], "Fonte: aba Benchmarks do agente Genie. Primeiro teste: 21/12/2026, 11:23; segundo: 11:29.")
    p("A validação tem limites. O conjunto é pequeno, as instruções foram ajustadas olhando justamente as perguntas que falharam, cada teste foi executado uma vez e o avaliador também é um modelo de linguagem. "
      "O resultado de 100% não garante o mesmo desempenho em perguntas novas, e recomendamos repetir o teste com perguntas diferentes antes do uso com gestores.")
    h2("4.3 Da pergunta do painel à hipótese")
    p("O fluxo de uso previsto parte de um indicador do painel e aprofunda a investigação na Genie. O indicador de defasagem severa do painel sobe de 0,3% para 7,2% em 2025. "
      "Perguntamos à Genie \"Quantos alunos estão com defasagem severa em cada fase em 2025?\". A resposta, validada contra o SQL de referência, mostra 74 alunos, com 20 na fase 5 e nenhum nas fases 8 a 10. "
      "A análise por aluno (seção 3.11) leva à hipótese de que a nova numeração das fases explica boa parte do aumento, e a recomendação é recalcular a defasagem com uma tabela única antes de agir.")
    figura("t02_genie_benchmark_run2.png", "Resultado do segundo teste de validação da Genie: 16 de 16 respostas aprovadas.",
           "Fonte: captura de tela da aba Benchmarks (21/12/2026). O agente foi renomeado depois do teste.", largura=11.5, altura_max=9.5)


def secao_5():
    h1("5. Recomendações")
    p("As ações abaixo foram priorizadas por impacto potencial, viabilidade e força da evidência.")
    tabela("Ações priorizadas", ["Ação", "Impacto", "Viabilidade", "Evidência"], [
        ["1. Recalcular a defasagem com uma tabela única de fases antes de comparar anos", "Alto", "Alta", "Forte"],
        ["2. Usar a regra de prioridade (alta e média) para direcionar o acompanhamento", "Alto", "Alta", "Moderada"],
        ["3. Monitorar o engajamento (IEG) como alerta precoce", "Alto", "Alta", "Forte, associativa"],
        ["4. Padronizar o identificador do aluno e registrar evasão e ponto de virada todos os anos", "Alto", "Média", "Forte"],
        ["5. Investigar a queda do IDA nas fases iniciais em 2025", "Médio", "Média", "Moderada"],
        ["6. Revisar o questionário de autoavaliação e a codificação dos zeros", "Médio", "Alta", "Forte"],
        ["7. Estudar a diferença de IDA entre escola privada e pública (1,7 ponto em 2025)", "Médio", "Média", "Moderada"],
    ], [9.4, 2.0, 2.4, 2.6], "Fonte: elaboração própria a partir da análise das onze perguntas.", centro_a_partir=1)
    h3("Decisões propostas à gestão")
    numerados([
        "**Fixar uma tabela única de fases e recalcular a defasagem histórica.** Sem isso, a defasagem de 2025 não pode ser comparada com a dos anos anteriores, e qualquer ação baseada nela corre o risco de responder a uma mudança de critério.",
        "**Usar a regra de prioridade em 2026.** Os 157 alunos em prioridade alta e os 103 em média, identificados com os dados de 2025, formam uma fila de acompanhamento que a equipe pode revisar caso a caso. "
        "A regra deve ser reavaliada a cada ano com os novos resultados.",
        "**Padronizar o identificador do aluno e registrar evasão e ponto de virada todos os anos.** Essa mudança no registro é o que permitirá medir o efeito do programa e treinar um modelo preditivo com rótulos reais.",
    ])


def secao_6():
    h1("6. Limitações")
    marcadores([
        "Há quatro anos de dados, de 581 a 719 alunos por transição, sem grupo de controle e sem registro de saída: a base só mostra quem permanece.",
        "IPV, IPP, IPS e IAA são avaliações, com avaliadores e calibração que mudam entre anos.",
        "A estrutura de fases mudou em 2025, o que afeta a fase e a defasagem; o vínculo dos alunos de 2025 é inferido pelo INDE histórico.",
        "As associações apresentadas não provam causa, e os testes estatísticos não foram corrigidos para comparações múltiplas.",
        "O modelo preditivo não foi adotado porque não superou o INDE sozinho e há poucos eventos por transição.",
        "A validação da Genie usa 16 perguntas e um avaliador automático, e deve ser repetida com perguntas novas.",
        "O dashboard e a Genie ficam em um workspace do Databricks com acesso restrito; as capturas de tela deste relatório e do repositório registram o seu estado.",
    ])


def anexos():
    h1("Anexo A. Decisões técnicas")
    tabela("Decisões técnicas e motivos", ["#", "Decisão", "Motivo"], [
        ["D1", "Tratar as pedras como faixas de INDE e analisar também a evolução por fase (Alfa a 10)", "No documento PEDE, as fases vão de Alfa a 13 e as pedras classificam o INDE; o enunciado chama as pedras de fases"],
        ["D2", "Chave do aluno: RA em 2022 a 2024; em 2025, vínculo pelo INDE histórico", "O RA foi renumerado em 2025; o vínculo por INDE foi validado em 498 de 498 e 329 de 329 casos"],
        ["D3", "Usar a pedra gravada na base e os cortes observados 6, 7 e 8", "Os cortes do documento reproduzem a pedra gravada em apenas 66% a 72% das linhas; 6, 7 e 8 não têm sobreposição em nenhum ano"],
        ["D4", "\"INCLUIR\" vira nulo; valores acima de 10 são truncados só na camada ouro; zeros suspeitos ficam sinalizados", "Preserva o dado bruto e o torna rastreável"],
        ["D5", "Casa Mágica, Universitário e Formado ficam fora das comparações por fase, mas entram nas contagens", "Fórmula própria do INDE e ausência de indicadores"],
        ["D6", "Dados brutos e tabelas por aluno não vão para o repositório público", "Menores de idade; a base tem data de nascimento, escola e nomes de avaliadores"],
        ["D7", "Usar a tabela de equivalência de fases do documento PEDE para comparar 2024 e 2025, com 2025 destacado", "Permite a comparação com ressalva; a análise mostrou depois que a defasagem de 2025 não é comparável"],
    ], [1.0, 7.4, 7.8], "Fonte: documentação técnica do projeto (docs/decisoes_tecnicas.md).", tamanho=9)
    h1("Anexo B. Qualidade e tratamento dos dados")
    tabela("Ocorrências de qualidade e tratamento aplicado", ["Ocorrência", "Registros", "Tratamento"], [
        ["Texto \"INCLUIR\" em INDE e pedra (2024)", "38", "Convertido em nulo e sinalizado"],
        ["Indicadores acima de 10 (IAA em 2024; IPV em 2023)", "122 e 26", "Mantidos na camada prata; truncados em 10 na camada ouro"],
        ["Zeros em IAA (2023) e em IEG (2024)", "190 e 109", "Mantidos e sinalizados; podem ser falta de resposta"],
        ["Registros sem nenhum indicador (2023, todos do grupo Universitário)", "63", "Mantidos e sinalizados"],
        ["Defasagem de −5 ou menos (2022 e 2025)", "2", "Sinalizados como possível erro de cadastro"],
        ["Pedra gravada diferente dos cortes 6, 7 e 8", "21", "Mantida a pedra gravada; diferença de arredondamento"],
        ["RA renumerado em 2025", "1.062", "Vínculo pelo INDE histórico"],
    ], [8.2, 2.4, 5.6], "Fonte: relatório de qualidade dos dados do projeto (docs/dq_checks.csv).", centro_a_partir=1, tamanho=9)
    p("Foram executadas 57 verificações automáticas: 33 passaram, 14 são informativas e 10 são pontos de atenção, todos tratados como descrito acima.")
    h1("Anexo C. Reprodutibilidade e localização dos arquivos")
    p("Todo o código, as consultas SQL, as tabelas de resultados e a documentação estão no repositório " + REPO + ". Os dados originais e a tabela por aluno não são versionados.")
    tabela("Onde encontrar cada item", ["Item", "Localização"], [
        ["Preparação dos dados (base bruta para tabela de análise)", "`src/pede_prep.py`"],
        ["Camada ouro (7 views) e descrições dos campos", "`sql/03_gold.sql` e `sql/04_comentarios.sql`"],
        ["Análise das onze perguntas e tabelas de resultados", "`src/analise.py` e pasta `docs/analise/`"],
        ["Resultados interpretados e decisões técnicas", "`docs/analise_resultados.md` e `docs/decisoes_tecnicas.md`"],
        ["Genie: instruções, exemplos, benchmarks e resultados", "Pasta `genie/`"],
        ["Dashboard: desenho e datasets da página 4", "`docs/dashboard.md` e `sql/05_dashboard_datasets_pagina4.sql`"],
        ["Testes da camada ouro", "`tests/test_gold_sqlite.py`"],
        ["Documento com o passo a passo completo do desenvolvimento", "`docs/DOCUMENTO_COMPLETO_PROJETO.pdf`"],
    ], [8.2, 8.0], "Fonte: repositório do projeto.", tamanho=9)
    p("No Databricks, os objetos estão no catálogo `workspace`, esquema `passos_magicos`: a tabela `silver_aluno_ano` e as views `gold_aluno_ano`, `gold_kpis_ano_fase`, `gold_defasagem_ano_fase`, `gold_kpis_ano`, `gold_trajetoria`, `gold_variacao_anual` e `gold_transicao_pedra`. "
      "O dashboard chama-se \"Passos Mágicos, Painel Executivo\" e a Genie, \"Passos Mágicos, Genie (Datathon Fase 5)\". Os endereços de acesso constam no arquivo de links da entrega.")


def montar():
    configurar()
    capa()
    secao_1()
    secao_2()
    secao_3()
    secao_4()
    secao_5()
    secao_6()
    anexos()
    doc.core_properties.author = "Caike01"
    doc.core_properties.last_modified_by = "Caike01"
    doc.core_properties.title = "Relatório gerencial: o que os dados da PEDE mostram e onde agir"
    doc.core_properties.comments = ""
    SAIDA.parent.mkdir(exist_ok=True)
    doc.save(SAIDA)
    print("Salvo:", SAIDA)


if __name__ == "__main__":
    montar()
