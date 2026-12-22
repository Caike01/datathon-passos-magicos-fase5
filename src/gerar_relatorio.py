"""Gera o documento de entrega do Datathon (DOCX) no mesmo formato do documento da Fase 3 do grupo.

Uso:  python src/gerar_figuras_relatorio.py && python src/gerar_relatorio.py [saida.docx]
O PDF sai do Word (docs/exportar_documento.ps1 -Docx relatorio\\Datathon_Fase5_Passos_Magicos.docx).

Formato (copiado do documento da Fase 3): papel Carta; Times New Roman 12, justificado, recuo de 1,25 cm na primeira
linha e entrelinha 1,25; títulos em negrito 18 / 16 / 13; legendas centralizadas acima de tabelas e figuras;
cabeçalho das tabelas em vinho (#4C1130) com texto branco; marcadores "●"; links em azul (#1155CC).

Os endereços do Databricks não ficam no repositório. Para a cópia da entrega, informe DATABRICKS_WORKSPACE e
DATABRICKS_ORG (e, se quiser, VIDEO_URL) nas variáveis de ambiente; sem elas, a seção de links cita o arquivo de links.
"""
import os
import re
import sys
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "docs" / "analise"
FIG = ROOT / "relatorio" / "figuras"
SAIDA = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "relatorio" / "Datathon_Fase5_Passos_Magicos.docx"

FONTE = "Times New Roman"
PRETO = RGBColor(0, 0, 0)
BRANCO = RGBColor(0xFF, 0xFF, 0xFF)
VINHO = "4C1130"
LINK = "1155CC"
LARGURA_TEXTO = 16.85  # cm (Carta 21,59 cm menos margens de 2,54 e 2,2 cm)

REPO = "https://github.com/Caike01/datathon-passos-magicos-fase5"
DATA_DOC = "22/12/2026"
GRUPO = [
    ("Armando Caliari Silva", "rm372117"),
    ("Caike Herbe Jauch Soares", "rm371123"),
    ("Gabriel Santos de Oliveira Arruda", "rm371178"),
    ("Gustavo Ferreira da Silva Santana", "rm370545"),
    ("Kauan Lucas Gomes Jardim", "rm370438"),
]
DASH_ID = "01f1fd4d89361f8eabb7f26b6c192b93"
GENIE_ID = "01f1fd48da9e17f881c1964c7ac4b2eb"
N = {"fig": 0, "tab": 0}

doc = Document()


# ------------------------------------------------------------------------------------------ formatação
def fonte_run(r, tamanho=None, negrito=None, italico=None, cor=None):
    r.font.name = FONTE
    rpr = r._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(k), FONTE)
    if tamanho:
        r.font.size = Pt(tamanho)
    if negrito is not None:
        r.bold = negrito
    if italico is not None:
        r.italic = italico
    if cor is not None:
        r.font.color.rgb = cor


def estilo_fonte(st, tamanho, negrito=False):
    st.font.name = FONTE
    rpr = st.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for k in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        rf.attrib.pop(qn(k), None)
    for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(k), FONTE)
    st.font.size = Pt(tamanho)
    st.font.bold = negrito
    st.font.italic = False
    st.font.color.rgb = PRETO


def hiperlink(par, url, texto, tamanho=None):
    rid = par.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    for k in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rf.set(qn(k), FONTE)
    rpr.append(rf)
    c = OxmlElement("w:color")
    c.set(qn("w:val"), LINK)
    rpr.append(c)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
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


TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`|https?://[^\s)]*[^\s).,;])")


def runs(par, texto, tamanho=None, negrito=False, cor=None):
    """**negrito**; `arquivo` vira “arquivo” (como no documento da Fase 3); URLs viram links."""
    for parte in TOKEN.split(texto):
        if not parte:
            continue
        if parte.startswith("**") and parte.endswith("**"):
            runs(par, parte[2:-2], tamanho, True, cor)
        elif parte.startswith("`") and parte.endswith("`"):
            fonte_run(par.add_run("“" + parte[1:-1] + "”"), tamanho, negrito, cor=cor)
        elif re.fullmatch(r"https?://[^\s)]*[^\s).,;]", parte):
            hiperlink(par, parte, parte, tamanho)
        else:
            fonte_run(par.add_run(parte), tamanho, negrito, cor=cor)


def configurar():
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21.59), Cm(27.94)
    s.left_margin, s.right_margin = Cm(2.54), Cm(2.2)
    s.top_margin = s.bottom_margin = Cm(2.54)
    n = doc.styles["Normal"]
    estilo_fonte(n, 12)
    pf = n.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.first_line_indent = Cm(1.25)
    pf.line_spacing = 1.25
    pf.space_before = pf.space_after = Pt(0)
    pf.widow_control = True
    for nome, tam, antes, depois in (("Heading 1", 18, 14, 2), ("Heading 2", 16, 12, 2), ("Heading 3", 13, 10, 2)):
        h = doc.styles[nome]
        estilo_fonte(h, tam, True)
        hp = h.paragraph_format
        hp.space_before, hp.space_after = Pt(antes), Pt(depois)
        hp.first_line_indent = Cm(0)
        hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        hp.line_spacing = 1.0
        hp.keep_with_next = True
    # sumário: entradas em negrito 9 com pontilhado até o número da página (como na Fase 3)
    for nivel, recuo in ((1, 0), (2, 0.635), (3, 1.27)):
        try:
            st = doc.styles[f"toc {nivel}"]
        except KeyError:
            st = doc.styles.add_style(f"toc {nivel}", WD_STYLE_TYPE.PARAGRAPH)
        # id e atributos do estilo interno do Word ("TOC1"), para o Word usar esta definição ao atualizar o sumário
        st.element.set(qn("w:styleId"), f"TOC{nivel}")
        st.element.attrib.pop(qn("w:customStyle"), None)
        st.base_style = doc.styles["Normal"]
        estilo_fonte(st, 9, True)
        sp = st.paragraph_format
        sp.left_indent = Cm(recuo)
        sp.first_line_indent = Cm(0)
        sp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        sp.line_spacing = 1.15
        sp.space_before = sp.space_after = Pt(0)
        sp.tab_stops.add_tab_stop(Cm(LARGURA_TEXTO), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)


def h1(t):
    return doc.add_heading(t, 1)


def h2(t):
    return doc.add_heading(t, 2)


def h3(t):
    return doc.add_heading(t, 3)


def p(texto, recuo=True, keep=False):
    par = doc.add_paragraph()
    runs(par, texto)
    if not recuo:
        par.paragraph_format.first_line_indent = Cm(0)
    if keep:
        par.paragraph_format.keep_with_next = True
    return par


def etapa(rotulo, texto):
    """Parágrafo de uma etapa do pipeline: rótulo em negrito seguido do texto."""
    par = doc.add_paragraph()
    runs(par, f"**{rotulo}** {texto}")
    return par


def marcadores(itens, tamanho=12):
    for t in itens:
        par = doc.add_paragraph()
        f = par.paragraph_format
        f.left_indent = Cm(1.27)
        f.first_line_indent = Cm(-0.63)
        f.alignment = WD_ALIGN_PARAGRAPH.LEFT
        f.line_spacing = 1.15
        f.tab_stops.add_tab_stop(Cm(1.27))
        fonte_run(par.add_run("●\t"), 10)
        runs(par, t, tamanho)


def espaco(pt=6):
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.line_spacing = 1.0
    fonte_run(par.add_run(""), pt)
    pPr = par._p.get_or_add_pPr()
    rpr = OxmlElement("w:rPr")
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(pt * 2))
    rpr.append(sz)
    pPr.append(rpr)


def legenda(tipo, titulo):
    N[tipo] += 1
    rot = ("Figura " if tipo == "fig" else "Tabela ") + str(N[tipo])
    par = doc.add_paragraph()
    f = par.paragraph_format
    f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    f.first_line_indent = Cm(0)
    f.space_before = Pt(8)
    f.space_after = Pt(2)
    f.line_spacing = 1.0
    f.keep_with_next = True
    fonte_run(par.add_run(rot), 11, True)
    runs(par, " - " + titulo, 11)
    return N[tipo]


def figura(arquivo, titulo, largura=15.5, altura_max=11.0):
    n = legenda("fig", titulo)
    caminho = FIG / arquivo
    w, h = Image.open(caminho).size
    larg = min(largura, altura_max * w / h)
    par = doc.add_paragraph()
    f = par.paragraph_format
    f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    f.first_line_indent = Cm(0)
    f.space_after = Pt(8)
    f.line_spacing = 1.0
    par.add_run().add_picture(str(caminho), width=Cm(larg))
    return n


def sombrear(cel, cor):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor)
    cel._tc.get_or_add_tcPr().append(shd)


def tabela(titulo, cab, linhas, larguras, esquerda=(), tamanho=11, negrito_cel=()):
    """Tabela no padrão da Fase 3: legenda acima, cabeçalho vinho com texto branco, corpo centralizado e bordas finas."""
    n = legenda("tab", titulo)
    escala = LARGURA_TEXTO / sum(larguras)
    larguras = [l * escala for l in larguras]
    t = doc.add_table(rows=1, cols=len(cab))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False

    def celula(cel, texto, j, cabecalho, negrito=False, ultima=False):
        pr = cel.paragraphs[0]
        f = pr.paragraph_format
        f.first_line_indent = Cm(0)
        f.line_spacing = 1.0
        f.space_before = f.space_after = Pt(1)
        f.alignment = WD_ALIGN_PARAGRAPH.LEFT if (j in esquerda and not cabecalho) else WD_ALIGN_PARAGRAPH.CENTER
        if not ultima:
            f.keep_with_next = True
        if cabecalho:
            sombrear(cel, VINHO)
            runs(pr, texto, 12, True, BRANCO)
        else:
            runs(pr, texto, tamanho, negrito)

    for j, c in enumerate(cab):
        celula(t.rows[0].cells[j], c, j, True)
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    for i, l in enumerate(linhas):
        row = t.add_row()
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for j in range(len(cab)):
            celula(row.cells[j], str(l[j]), j, False, (i, j) in negrito_cel, i == len(linhas) - 1)
    for row in t.rows:
        for j, cel in enumerate(row.cells):
            cel.width = Cm(larguras[j])
            tcpr = cel._tc.get_or_add_tcPr()
            va = OxmlElement("w:vAlign")
            va.set(qn("w:val"), "center")
            tcpr.append(va)
            mar = OxmlElement("w:tcMar")
            for lado, v in (("top", 20), ("bottom", 20), ("left", 70), ("right", 70)):
                m = OxmlElement(f"w:{lado}")
                m.set(qn("w:w"), str(v))
                m.set(qn("w:type"), "dxa")
                mar.append(m)
            tcpr.append(mar)
    bordas = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{lado}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:color"), "000000")
        bordas.append(b)
    t._tbl.tblPr.append(bordas)
    espaco(6)
    return n


def campo(par, instrucao):
    for tipo in ("begin", "instr", "separate", "texto", "end"):
        r = par.add_run()
        if tipo == "instr":
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = instrucao
            r._r.append(it)
        elif tipo == "texto":
            r.text = "Atualize o sumário (F9)."
        else:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), tipo)
            r._r.append(f)


def v(x, nd=1):
    return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def centro(texto, tamanho, negrito=False, antes=0, depois=0):
    par = doc.add_paragraph()
    f = par.paragraph_format
    f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    f.first_line_indent = Cm(0)
    f.space_before, f.space_after = Pt(antes), Pt(depois)
    f.line_spacing = 1.0
    fonte_run(par.add_run(texto), tamanho, negrito)
    return par


# ------------------------------------------------------------------------------------------ capa e sumário
def capa():
    centro("DATATHON", 18, True)
    centro("FASE 5", 16, False, 6)
    centro("FIAP", 22, True, 70)
    par = doc.add_paragraph()
    f = par.paragraph_format
    f.first_line_indent = Cm(0)
    f.alignment = WD_ALIGN_PARAGRAPH.LEFT
    f.space_before = Pt(330)
    f.line_spacing = 1.0
    fonte_run(par.add_run("Grupo:"), 13, True)
    for nome, rm in GRUPO:
        par = doc.add_paragraph()
        f = par.paragraph_format
        f.first_line_indent = Cm(0)
        f.alignment = WD_ALIGN_PARAGRAPH.LEFT
        f.line_spacing = 1.0
        f.space_before = Pt(3)
        f.tab_stops.add_tab_stop(Cm(7.62))
        fonte_run(par.add_run(f"{nome}\t{rm}"), 12)
    par = doc.add_paragraph()
    f = par.paragraph_format
    f.first_line_indent = Cm(0)
    f.alignment = WD_ALIGN_PARAGRAPH.LEFT
    f.space_before = Pt(18)
    fonte_run(par.add_run("Data"), 12, True)
    fonte_run(par.add_run(f": {DATA_DOC}"), 12)
    centro("Sumário", 16, True, 0, 6).paragraph_format.page_break_before = True
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    campo(par, 'TOC \\o "1-3" \\h \\z \\u')


# ------------------------------------------------------------------------------------------ 1 e 2
def secao_1():
    h1("1. COMPREENSÃO DO PROBLEMA").paragraph_format.page_break_before = True
    p("O presente Datathon simula a atuação de uma equipe de dados que apoia a Associação Passos Mágicos na leitura dos seus indicadores educacionais. "
      "A Associação atua há mais de três décadas no município de Embu-Guaçu (SP) e atende crianças e jovens em situação de vulnerabilidade social com educação, "
      "apoio psicológico e psicopedagógico e ampliação da visão de mundo.")
    p("Todos os anos, a equipe registra para cada aluno um conjunto de indicadores que compõem a Pesquisa Extensiva do Desenvolvimento Educacional (PEDE). "
      "Os indicadores medem dimensões acadêmicas, psicossociais e psicopedagógicas e são resumidos em um índice global, o INDE. "
      "A base reúne hoje quatro edições, de 2022 a 2025, com pouco mais de quatro mil registros.")
    p("Transformar esses registros em informação para a gestão exige mais do que gráficos. As quatro edições têm colunas com nomes e formatos diferentes, "
      "a estrutura de fases do programa foi reorganizada em 2025 e, no mesmo ano, o registro do aluno (RA) foi renumerado, o que impede ligar diretamente os alunos de 2025 aos anos anteriores. "
      "Sem um tratamento cuidadoso, qualquer comparação entre anos corre o risco de medir mudanças de cadastro, e não mudanças nos alunos.")
    h2("1.1 Contexto do projeto")
    p("O projeto foi desenvolvido na Fase 5 da PosTech da FIAP. O enunciado pede uma camada analítica no Databricks, um dashboard executivo, um agente Genie configurado e validado, "
      "um relatório gerencial que responda a onze perguntas de negócio, o código versionado no GitHub e um vídeo de demonstração.")
    p("Depois da primeira versão das camadas, o grupo revisou o tratamento, comparou os resultados caso a caso com a base original e propôs melhorias no vínculo dos alunos de 2025 e no modelo de dados. "
      "As melhorias confirmadas na base foram incorporadas como regras no código, o que deu origem à versão 2 das camadas prata e ouro, usada em todo este documento (seção 5.8).")
    h2("1.2 Objetivo")
    p("O objetivo é transformar a base PEDE em uma camada analítica confiável e documentada no Databricks e, a partir dela, responder às perguntas de negócio da Associação, "
      "indicando onde agir e quais limites os dados impõem. Os objetivos específicos são:")
    marcadores([
        "Organizar os dados em camadas bronze, prata e ouro, com regras de tratamento explícitas e verificações de qualidade;",
        "Identificar o mesmo aluno ao longo dos quatro anos, inclusive em 2025, quando o RA foi renumerado;",
        "Disponibilizar um dashboard executivo com filtros por ano, gênero e tipo de instituição;",
        "Configurar a Genie para consultas em linguagem natural e validar suas respostas contra consultas SQL de referência;",
        "Responder às onze perguntas do Datathon com evidências, ressalvas e recomendações.",
    ])
    h2("1.3 Perguntas de negócio")
    p("As análises respondem às onze perguntas propostas no enunciado:")
    marcadores([
        "**Adequação do nível (IAN):** qual é o perfil de defasagem dos alunos e quais grupos merecem prioridade?",
        "**Desempenho acadêmico (IDA):** o desempenho está melhorando, estável ou caindo ao longo dos anos e das fases?",
        "**Engajamento (IEG):** qual é a relação do engajamento com o desempenho e com o ponto de virada?",
        "**Autoavaliação (IAA):** a percepção dos alunos é coerente com o seu desempenho e engajamento?",
        "**Aspectos psicossociais (IPS):** há padrões psicossociais que antecedem quedas de desempenho ou de engajamento?",
        "**Aspectos psicopedagógicos (IPP):** as avaliações psicopedagógicas confirmam ou contradizem a defasagem?",
        "**Ponto de virada (IPV):** quais indicadores mais se associam ao IPV?",
        "**Visão multidimensional:** quais combinações de indicadores elevam mais o INDE?",
        "**Previsão de risco:** é possível identificar alunos em risco antes de uma queda de desempenho?",
        "**Efetividade do programa:** os indicadores mostram evolução consistente ao longo das pedras (Quartzo, Ágata, Ametista e Topázio)?",
        "**Insights e criatividade:** que outras descobertas e recomendações os dados permitem?",
    ])


def secao_2():
    h1("2. BASE DE DADOS E ESCOPO")
    h2("2.1 Fonte dos dados")
    p("Os dados foram disponibilizados pela Associação Passos Mágicos no material do Datathon, em uma planilha Excel com quatro abas, uma por edição da PEDE (PEDE2022, PEDE2023, PEDE2024 e PEDE2025). "
      "Cada linha é um aluno em um ano. Além dos indicadores, as abas trazem fase, turma, idade, gênero, ano de ingresso, instituição de ensino, notas de Matemática, Português e Inglês, pedra, fase ideal e defasagem, "
      "e também campos com dados pessoais, como nome, data de nascimento e nomes dos avaliadores.")
    p("Também foram usados os documentos de apoio da PEDE, que descrevem os indicadores, a fórmula do INDE e a tabela de equivalência de fases adotada em 2025. A Tabela 1 resume os indicadores.")
    tabela("Indicadores da PEDE usados na análise", ["Sigla", "Indicador", "Como é obtido"], [
        ["IAN", "Adequação de nível", "10 se a defasagem é zero ou positiva; 5 se está entre −1 e −2; 2,5 se é menor que −2"],
        ["IDA", "Desempenho acadêmico", "Média das notas de Matemática, Português e Inglês"],
        ["IEG", "Engajamento", "Pontuação das tarefas dividida pelo número de tarefas"],
        ["IAA", "Autoavaliação", "Média das respostas do aluno a um questionário"],
        ["IPS", "Psicossocial", "Média das avaliações dos psicólogos"],
        ["IPP", "Psicopedagógico", "Média das avaliações da equipe pedagógica; não existe em 2022"],
        ["IPV", "Ponto de virada", "Avaliação longitudinal da equipe, sem fórmula aritmética"],
        ["INDE", "Índice global", "0,1 IAN + 0,2 IDA + 0,2 IEG + 0,1 IAA + 0,1 IPS + 0,1 IPP + 0,2 IPV"],
    ], [1.6, 4.0, 11.2])
    p("A **defasagem** é a diferença entre a fase em que o aluno está e a fase ideal para a sua idade; valores negativos indicam atraso. "
      "As faixas usadas são: em fase (zero ou mais), moderada (−1 e −2) e severa (−3 ou menos). "
      "As **pedras** (Quartzo, Ágata, Ametista e Topázio) classificam o INDE do aluno no ano, com cortes observados em 6, 7 e 8. "
      "Elas são faixas de INDE, e não fases do programa, embora o enunciado do Datathon as chame de fases.")
    h2("2.2 Edições utilizadas")
    p("Foram usadas as quatro edições disponíveis. A Tabela 2 mostra o tamanho de cada aba e as particularidades que exigiram tratamento.")
    tabela("Edições utilizadas e particularidades de cada aba", ["Edição", "Linhas na aba", "Colunas", "Registros na prata", "Particularidades"], [
        ["2022", "860", "42", "860", "Única edição com os campos Atingiu PV, Indicado e Rec. Psicologia; sem IPP"],
        ["2023", "1.014", "48", "1.014", "Idade gravada como data e parte das datas de nascimento em texto"],
        ["2024", "1.156", "50", "1.156", "38 registros com o texto INCLUIR em INDE e pedra"],
        ["2025", "1.062", "51", "1.061", "RA renumerado, nova estrutura de fases e 1 registro duplicado"],
    ], [1.6, 2.4, 1.9, 2.8, 8.1], esquerda={4})
    p("Os alunos pertencem a grupos com regras diferentes. Além do grupo regular, há a Casa Mágica (em 2025, as turmas da fase 11), os universitários e os formados, "
      "que têm fórmula própria de INDE ou não têm todos os indicadores (Tabela 3).")
    tabela("Registros por ano e grupo na camada prata", ["Ano", "Total", "Regular", "Casa Mágica", "Universitário", "Formado"], [
        ["2022", "860", "860", "0", "0", "0"], ["2023", "1.014", "951", "0", "63", "0"],
        ["2024", "1.156", "1.029", "25", "64", "38"], ["2025", "1.061", "1.031", "30", "0", "0"],
        ["Total", "4.091", "3.871", "55", "127", "38"],
    ], [2, 2.5, 2.5, 2.8, 2.8, 2.4], negrito_cel=[(4, j) for j in range(6)])
    p("As médias e as comparações entre anos usam o grupo regular (3.871 registros); os demais grupos entram nas contagens de alunos atendidos. "
      "Quando o mesmo aluno é comparado entre dois anos, são usados apenas anos consecutivos: 581 pares de 2022 para 2023, 667 de 2023 para 2024 e 723 de 2024 para 2025. "
      "Os 4.091 registros correspondem a 1.964 alunos distintos.")
    p("Quanto ao escopo, nome, data de nascimento, escola e nomes de avaliadores não entram nas camadas publicadas, porque a base trata de menores de idade. "
      "As análises são descritivas e de associação; a base não tem grupo de controle, e por isso não permite atribuir resultados ao programa.")


# ------------------------------------------------------------------------------------------ 3 arquitetura
def secao_3():
    h1("3. ARQUITETURA DA SOLUÇÃO")
    p("A arquitetura foi estruturada em camadas bronze, prata e ouro (arquitetura medalhão). O tratamento da base bruta foi feito em Python, em ambiente local com o código versionado no GitHub; "
      "a camada prata foi carregada no Databricks Free Edition, onde a camada ouro foi construída como views SQL no Unity Catalog. Sobre a camada ouro foram construídos o AI/BI Dashboard e a Genie (Figura 1).")
    figura("f00_arquitetura.png", "Arquitetura da solução", largura=16.5)
    h2("3.1 Serviços utilizados")
    tabela("Serviços e ferramentas utilizados", ["Serviço", "Finalidade"], [
        ["Python (pandas, NumPy)", "Leitura da base bruta, tratamento, camada prata e análises estatísticas"],
        ["GitHub", "Versionamento do código, das consultas SQL, da documentação e das evidências"],
        ["Databricks Free Edition", "Ambiente analítico em nuvem"],
        ["Unity Catalog", "Catálogo do esquema “workspace.passos_magicos”, com descrição de tabelas e campos"],
        ["SQL Warehouse serverless", "Execução das consultas das views, do dashboard e da Genie"],
        ["SQL Editor", "Criação das views da camada ouro e conferência dos números"],
        ["AI/BI Dashboard", "Painel executivo com quatro páginas e três filtros"],
        ["Genie", "Consultas em linguagem natural, validadas com 16 perguntas de teste"],
        ["SQLite (Python)", "Teste local das views da camada ouro contra um cálculo independente"],
    ], [5.5, 11.3])
    h2("3.2 Fluxo dos dados")
    h3("3.2.1 Ingestão e Camada Bronze")
    p("A planilha original é a camada bronze. Ela é lida sem alterações pelo script `pede_prep.py`, que carrega as quatro abas com a biblioteca pandas. "
      "O arquivo fica apenas no ambiente local e não é versionado, porque contém dados pessoais de menores de idade.")
    h3("3.2.2 Transformação e Camada Prata")
    p("O mesmo script harmoniza as quatro abas em uma única tabela com uma linha por aluno e ano, padroniza tipos e categorias, identifica o mesmo aluno entre os anos, remove o registro duplicado, "
      "cria sinalizadores de qualidade e retira os dados pessoais. O resultado, `silver_aluno_ano.csv` (4.091 linhas e 46 colunas), é carregado no Databricks como a tabela `workspace.passos_magicos.silver_aluno_ano`.")
    h3("3.2.3 Transformação e Camada Ouro")
    p("A camada ouro é formada por nove views SQL, definidas em `03_gold.sql`. Elas limitam os indicadores a 10, separam o grupo comparável, calculam os indicadores por ano e fase, "
      "a variação dos mesmos alunos e a movimentação entre pedras, e expõem a dimensão do aluno e o de/para do RA de 2025. "
      "Como são views, são recalculadas a cada consulta e refletem sempre a camada prata vigente.")
    h3("3.2.4 Catalogação dos Dados")
    p("A tabela e as views ficam no esquema `passos_magicos` do catálogo `workspace`, no Unity Catalog. O script `04_comentarios.sql` grava a descrição de 115 campos e das nove views (Figura 2). "
      "Essas descrições documentam a camada e também orientam a Genie na escolha das colunas.")
    figura("t04_catalogo_databricks.png", "Esquema passos_magicos no Unity Catalog, com a tabela prata e as nove views ouro", largura=10.5, altura_max=8.5)
    h3("3.2.5 Consultas e validação com SQL")
    p("As views foram criadas e conferidas no SQL Editor do Databricks. Antes da carga, a mesma lógica foi testada localmente em SQLite contra um cálculo independente em pandas; "
      "depois da carga, consultas de conferência compararam contagens, soma de verificação e indicadores com os valores locais (seção 4.6).")
    h3("3.2.6 Visualização no AI/BI Dashboard e consultas com a Genie")
    p("O AI/BI Dashboard consome as views da camada ouro e apresenta os indicadores em quatro páginas, com filtros de ano, gênero e tipo de instituição. "
      "A Genie usa oito dessas views, instruções de negócio e consultas de exemplo para responder perguntas em linguagem natural. Os dois recursos estão descritos na seção 6.")


# ------------------------------------------------------------------------------------------ 4 pipeline
def secao_4():
    h1("4. PIPELINE DE ENGENHARIA DE DADOS")
    p("Esta seção descreve, passo a passo, o caminho dos dados da planilha original até as views da camada ouro. As regras de cada tratamento estão detalhadas na seção 5.")
    h2("4.1 Camada Bronze")
    p("A camada bronze é a planilha `BASE DE DADOS PEDE - DATATHON.xlsx`, mantida exatamente como foi recebida. As quatro abas têm 42, 48, 50 e 51 colunas e não seguem o mesmo padrão. "
      "Os principais pontos encontrados na leitura inicial foram:")
    marcadores([
        "nomes diferentes para o mesmo campo, como “INDE 22” e “INDE 2023”, “Matem” e “Mat” ou “Defas” e “Defasagem”;",
        "em 2023, a idade gravada como data do Excel e parte das datas de nascimento em texto no formato mês/dia/ano;",
        "em 2024, o texto “INCLUIR” no lugar do INDE e da pedra em 38 registros;",
        "em 2025, o RA renumerado e a estrutura de fases reorganizada, com a Casa Mágica como fase 11;",
        "campos que só existem em 2022 (Atingiu PV, Indicado e Rec. Psicologia) e o IPP, que só existe a partir de 2023.",
    ])
    h2("4.2 Transformação de Bronze para Prata")
    p("A transformação é feita pelo script `pede_prep.py`, executado com o comando “python src/pede_prep.py”. As etapas, na ordem em que são executadas, são as seguintes.")
    etapa("Etapa 1 - Leitura das abas.", "As quatro abas são lidas com a biblioteca pandas, sem nenhuma alteração prévia na planilha.")
    etapa("Etapa 2 - Mapeamento de colunas.", "Um dicionário por ano associa cada coluna da aba a um nome padronizado na prata (por exemplo, “INDE 22” e “INDE 2023” viram “inde”). "
          "Campos inexistentes em um ano ficam nulos, o que permite empilhar as quatro abas.")
    etapa("Etapa 3 - Conversão de tipos.", "Os indicadores, notas, INDE e defasagem são convertidos para número; textos como “INCLUIR” viram nulo e são sinalizados. "
          "A idade de 2023, gravada como data (1900-01-N), é convertida no número N, e as datas de nascimento em texto são lidas no formato mês/dia/ano.")
    etapa("Etapa 4 - Fases e grupos.", "A fase em texto (“ALFA”, “FASE 2”, “4M”, “11A”) vira número. Cada registro recebe o grupo (Regular, Casa Mágica, Universitário ou Formado) "
          "e a fase equivalente na estrutura de 2022 a 2024, pela tabela de equivalência da PEDE (seção 5.4).")
    etapa("Etapa 5 - Categorias.", "Gênero, tipo e detalhe da instituição de ensino e pedra são padronizados (seção 5.3), e a defasagem é classificada nas faixas em fase, moderada e severa.")
    etapa("Etapa 6 - Recálculo do INDE.", "Para o grupo regular com todos os componentes, o INDE é recalculado pela fórmula da PEDE e comparado com o INDE gravado, o que permite medir a consistência do índice.")
    etapa("Etapa 7 - Sinalizadores de qualidade.", "São criados dez sinalizadores, como indicador acima de 10, zeros suspeitos, registro sem indicadores, fase inconsistente com a fase ideal e a defasagem, "
          "pedra diferente dos cortes observados e possível duplicata. Os registros são mantidos e sinalizados, e não excluídos.")
    etapa("Etapa 8 - Remoção de duplicatas.", "Registros do mesmo ano iguais em todos os campos, exceto RA, fase, turma e nome, e com avaliações preenchidas, são considerados cópia e removidos. "
          "Um registro de 2025 foi removido; dois registros de 2024 sem avaliações ficaram sinalizados (seção 5.6).")
    etapa("Etapa 9 - Identificação do aluno.", "Cada registro recebe um identificador estável, o `aluno_id`. De 2022 a 2024 ele vem do RA; em 2025, como o RA foi renumerado, "
          "o vínculo com o histórico é feito pelo INDE dos anos anteriores, pelo gênero e pela data de nascimento (seção 5.5).")
    etapa("Etapa 10 - Retirada dos dados pessoais.", "Nome, data de nascimento completa, escola e nomes de avaliadores não são gravados. A data de nascimento é usada apenas em memória, durante o vínculo da etapa 9.")
    etapa("Etapa 11 - Verificações e gravação.", "São executadas 59 verificações automáticas de qualidade e gravados três arquivos: a prata `silver_aluno_ano.csv`, "
          "o de/para do RA de 2025 `de_para_ra_2025.csv`, sem dados pessoais, e o relatório de qualidade `dq_checks.csv`.")
    etapa("Etapa 12 - Carga no Databricks.", "O arquivo da prata é enviado pela interface do Databricks para uma tabela de apoio e, em seguida, gravado na tabela definitiva com tipos explícitos "
          "(CREATE OR REPLACE TABLE com CAST em cada coluna). A carga é conferida contra os valores locais antes de qualquer uso (seção 4.6).")
    h2("4.3 Camada Prata")
    p("A camada prata é a tabela `silver_aluno_ano`, com uma linha por aluno e ano: 4.091 linhas, 46 colunas e 1.964 alunos distintos. "
      "Os valores brutos dos indicadores são preservados, inclusive os acima de 10, para que qualquer correção feita depois seja rastreável. A Tabela 5 resume as colunas.")
    tabela("Colunas da camada prata", ["Grupo", "Colunas"], [
        ["Identificação", "ano, aluno_id, ra_origem, vinculo_tipo, vinculo_conf"],
        ["Fase e defasagem", "fase_num, fase_equiv_2022_24, estrutura_fases, grupo_fase, turma, fase_ideal_num, defasagem, faixa_defasagem"],
        ["Perfil", "genero, idade, ano_nasc, ano_ingresso, instituicao_tipo, instituicao_detalhe"],
        ["Indicadores e notas", "ian, ida, ieg, iaa, ips, ipp, ipv, inde, pedra, mat, por, ing"],
        ["Conferência do INDE", "inde_calculado, inde_dif"],
        ["Campos de 2022", "atingiu_pv, indicado, rec_psicologia"],
        ["Qualidade", "flag_placeholder_incluir, flag_ind_acima_10, flag_zero_ida, flag_zero_ieg, flag_zero_iaa, flag_sem_indicadores, "
                      "flag_fase_inconsistente, flag_outlier_defasagem, flag_pedra_diverge_corte, flag_possivel_duplicata"],
    ], [4.0, 12.8], esquerda={1}, tamanho=10.5)
    h2("4.4 Transformação de Prata para Ouro")
    p("A transformação da prata para a ouro é feita em SQL, no arquivo `03_gold.sql`, executado no SQL Editor do Databricks. As regras aplicadas são:")
    marcadores([
        "indicadores acima de 10 são limitados a 10 apenas nesta camada; a prata mantém o valor original;",
        "a coluna `flag_comparavel` separa o grupo regular, usado em médias, percentuais e comparações entre anos;",
        "a fase do ano (`fase`) é usada para perguntas sobre um único ano, e a fase equivalente (`fase_equiv`) apenas para comparar anos;",
        "a variação de um aluno só é calculada entre anos consecutivos, com a função LAG ordenada pelo ano de cada `aluno_id`;",
        "a dimensão do aluno e o de/para do RA de 2025 são derivados da própria prata, sem carga de tabelas extras.",
    ])
    p("Em seguida, o arquivo `04_comentarios.sql` grava as descrições das views e dos campos. Antes de cada carga, o teste `test_gold_sqlite.py` executa o mesmo SQL em SQLite e compara cada view com um cálculo independente em pandas; "
      "os dez testes passaram na versão atual.")
    h2("4.5 Camada Ouro")
    tabela("Views da camada ouro", ["View", "Finalidade"], [
        ["gold_aluno_ano", "Fato aluno-ano: indicadores limitados a 10, grupo comparável, fase e fase equivalente"],
        ["gold_kpis_ano", "Indicadores gerais por ano: alunos, médias, defasagem severa, Topázio e Quartzo"],
        ["gold_kpis_ano_fase", "Médias por ano e fase equivalente, no grupo regular"],
        ["gold_defasagem_ano_fase", "Distribuição das faixas de defasagem por ano e fase"],
        ["gold_trajetoria", "Cada aluno em cada ano, com os valores do ano anterior"],
        ["gold_variacao_anual", "Variação de INDE, IDA e IEG dos mesmos alunos em anos consecutivos"],
        ["gold_transicao_pedra", "Movimentação entre pedras de um ano para o seguinte"],
        ["gold_dim_aluno", "Dimensão do aluno: primeiro e último ano, anos na base e vínculo de 2025"],
        ["gold_de_para_ra_2025", "Como cada RA de 2025 foi ligado ao histórico, com método e confiança"],
    ], [5.2, 11.6])
    p("O modelo segue o formato estrela: `gold_aluno_ano` é a tabela fato, e `gold_dim_aluno` e `gold_de_para_ra_2025` são as dimensões, ligadas pelo `aluno_id`. "
      "As demais views são agregações prontas para o dashboard e a Genie.")
    h2("4.6 Catalogação e consultas")
    p("As views e a tabela prata ficam registradas no Unity Catalog, no esquema `workspace.passos_magicos`, e podem ser consultadas pelo SQL Editor, pelo dashboard e pela Genie. "
      "Depois da carga da versão 2 da prata, uma consulta de conferência comparou o Databricks com o resultado local (Tabela 7 e Figura 3). "
      "A soma de verificação é um CRC32 calculado sobre todas as colunas de todas as linhas, da mesma forma nos dois ambientes.")
    tabela("Conferência da carga da camada prata no Databricks", ["Verificação", "Local (Python)", "Databricks"], [
        ["Linhas", "4.091", "4.091"], ["Alunos distintos", "1.964", "1.964"],
        ["Soma de verificação (CRC32)", "8784358177691", "8784358177691"],
        ["Campos com descrição", "115", "115"], ["Views da camada ouro", "9", "9"],
        ["2025: registros, regulares, INDE, IDA e % severa", "1.061 | 1.031 | 7,37 | 5,94 | 7,18", "1.061 | 1.031 | 7,37 | 5,94 | 7,18"],
    ], [6.6, 5.1, 5.1])
    figura("t03_validacao_prata_databricks.png", "Consulta de conferência da camada prata no SQL Editor do Databricks", largura=13.5, altura_max=9.5)


# ------------------------------------------------------------------------------------------ 5 tratamentos
def secao_5():
    h1("5. TRATAMENTOS E REGRAS DE TRANSFORMAÇÃO")
    h2("5.1 Harmonização dos schemas")
    p("Foi criado um mapeamento por edição para identificar os campos equivalentes e convertê-los em nomes padronizados na prata (Tabela 8). "
      "Campos inexistentes em determinado ano são mantidos como nulos, o que permite a união das quatro abas.")
    tabela("Correspondência de colunas entre as edições", ["Campo na prata", "Aba 2022", "Abas 2023 a 2025"], [
        ["inde", "INDE 22", "INDE 2023, INDE 2024, INDE 2025"],
        ["pedra", "Pedra 22", "Pedra 2023, Pedra 2024, Pedra 2025"],
        ["idade", "Idade 22", "Idade"],
        ["ano_nasc", "Ano nasc", "Data de Nasc (ano extraído)"],
        ["mat, por, ing", "Matem, Portug, Inglês", "Mat, Por, Ing"],
        ["fase_ideal_num", "Fase ideal", "Fase Ideal"],
        ["defasagem", "Defas", "Defasagem"],
        ["ipp", "não existe", "IPP"],
        ["INDE de anos anteriores", "não existe", "INDE 22 (2023); INDE 22 e 23 (2024); INDE 22, 23 e 24 (2025)"],
    ], [4.2, 4.4, 8.2])
    h2("5.2 Tratamento de textos e valores nulos")
    p("Os valores são convertidos para número e, quando a conversão não é possível, ficam nulos. A regra geral é preservar o dado bruto e sinalizar o problema, sem excluir o registro. "
      "A Tabela 9 lista as ocorrências encontradas e o tratamento aplicado.")
    tabela("Ocorrências de qualidade e tratamento aplicado", ["Ocorrência", "Registros", "Tratamento"], [
        ["Texto INCLUIR em INDE e pedra (2024)", "38", "Convertido em nulo e sinalizado"],
        ["Indicadores acima de 10 (IAA em 2024; IPV em 2023)", "122 e 26", "Mantidos na prata; limitados a 10 na ouro"],
        ["Zeros em IAA (2023) e em IEG (2024)", "190 e 109", "Mantidos e sinalizados; podem ser falta de resposta"],
        ["Registros sem nenhum indicador (2023, grupo Universitário)", "63", "Mantidos e sinalizados"],
        ["Defasagem de −5 ou menos (2022 e 2025)", "2", "Sinalizados como possível erro de cadastro"],
        ["Pedra gravada diferente dos cortes 6, 7 e 8", "21", "Mantida a pedra gravada; diferença de arredondamento"],
        ["Registro repetido em 2025", "1", "Removido (seção 5.6)"],
        ["Registros iguais sem avaliações (2024)", "2", "Mantidos e sinalizados como possível duplicata"],
    ], [7.6, 2.6, 6.6], esquerda={0, 2})
    h2("5.3 Padronização de categorias")
    p("O gênero foi padronizado em Feminino e Masculino (as abas usam “Menina”/“Menino” e “Feminino”/“Masculino”). A pedra foi normalizada (por exemplo, “Agata” para “Ágata”), "
      "e o texto INCLUIR virou nulo. Para a pedra, foi mantido o valor gravado na base: os cortes 6, 7 e 8 reproduzem a pedra gravada sem sobreposição em todos os anos, enquanto os cortes descritos no documento da PEDE "
      "reproduzem apenas 66% a 72% das linhas.")
    p("A instituição de ensino foi tratada em dois níveis. O tipo (`instituicao_tipo`) agrupa os valores em Pública, Privada, Concluiu EM / Formado e Não informado, e é usado nas comparações. "
      "O detalhe (`instituicao_detalhe`) preserva a forma de acesso à escola privada: apadrinhamento, bolsa 100%, empresa parceira e Rede Decisão. "
      "A “Escola JP II”, que aparece em dois registros de 2022, foi classificada como privada, com a ressalva de que a classificação foi inferida pelo nome.")
    h2("5.4 Fases, grupos e equivalência entre estruturas")
    p("Em 2025 a estrutura de fases foi reorganizada. Para comparar anos, a fase de 2025 foi traduzida para a estrutura de 2022 a 2024 pela tabela de equivalência do documento da PEDE (Tabela 10). "
      "As regras de grupo são: em 2023, a fase 8 é Universitário; em 2024, a fase 8 é Universitário, a fase 9 é Formado e a turma 7E é Casa Mágica; em 2025, as turmas 11 são Casa Mágica.")
    tabela("Equivalência entre a fase de 2025 e a estrutura de 2022 a 2024", ["Fase em 2025", "Fase equivalente (2022 a 2024)"], [
        ["0 e 1", "0 (Alfa)"], ["2", "1"], ["3", "2"], ["4", "3"], ["5", "4"], ["6 e 7", "5"], ["8 e 9", "6"], ["10", "7"],
        ["11 (Casa Mágica)", "Fora das comparações por fase"],
    ], [8.4, 8.4])
    p("A equivalência permite a comparação com ressalva. Como mostra a seção 7.11, a reorganização também mudou a fase ideal para a idade, e por isso a defasagem de 2025 não é comparável com a dos anos anteriores.")
    h2("5.5 Identificação do aluno e vínculo de 2025")
    p("De 2022 a 2024 o RA é estável. Isso foi confirmado pelo INDE histórico: as abas de 2023 e 2024 trazem o INDE dos anos anteriores, que coincide com o INDE gravado na aba de origem para o mesmo RA. "
      "Nesses anos, o identificador do aluno (`aluno_id`) é derivado do número do RA.")
    p("Em 2025 o RA foi renumerado, e o mesmo número passou a indicar outro aluno. Para recuperar o histórico, cada aluno de 2025 é ligado a um aluno anterior pelas regras abaixo, aplicadas nesta ordem:")
    marcadores([
        "**Regra 1, INDE histórico:** os INDE de 2022, 2023 e 2024 informados na aba de 2025 devem coincidir com o INDE do aluno anterior, com tolerância de 0,001, mesmo gênero e nenhum INDE conflitante. "
        "Empates são desfeitos pela data de nascimento, aceitando dia e mês trocados, e depois pelo ano de ingresso;",
        "**Regra 2, sem INDE histórico:** para quem ingressou antes de 2025, data de nascimento completa (ou com dia e mês trocados), gênero e ano de ingresso iguais, e somente quando há um único candidato;",
        "**Regra 3, um para um:** um aluno anterior não pode ser ligado a dois alunos de 2025; quem não é ligado recebe um identificador novo.",
    ])
    dp = pd.read_csv(ROOT / "data" / "derived" / "de_para_ra_2025.csv") if (ROOT / "data" / "derived" / "de_para_ra_2025.csv").exists() else None
    cont = dp.metodo_vinculo.value_counts().to_dict() if dp is not None else {}
    q = lambda k, d: f"{cont.get(k, d):,}".replace(",", ".")
    tabela("Resultado do vínculo dos RAs de 2025", ["Método", "Critério", "Confiança", "RAs de 2025"], [
        ["inde_nascimento", "Regra 1 (INDE histórico, gênero e nascimento)", "Alta", q("inde_nascimento", 753)],
        ["nascimento_genero_ingresso", "Regra 2 (nascimento, gênero e ingresso)", "Média", q("nascimento_genero_ingresso", 5)],
        ["novo_sem_historico", "Sem INDE histórico e ingresso em 2025", "Não se aplica", q("novo_sem_historico", 295)],
        ["novo_ingresso_anterior_sem_vinculo", "Ingresso anterior, sem candidato único", "Não se aplica", q("novo_ingresso_anterior_sem_vinculo", 8)],
        ["Total", "", "", "1.061"],
    ], [5.6, 6.2, 2.4, 2.6], negrito_cel=[(4, 0), (4, 3)], tamanho=10.5)
    p("Assim, 758 alunos de 2025 foram ligados ao histórico (753 com confiança alta e 5 com confiança média) e 303 foram tratados como alunos novos. "
      "A validação cruzada confirmou os vínculos em todos os casos verificáveis: o INDE de 2024 informado na aba de 2025 coincide com o INDE do aluno ligado em 753 de 753 casos; o de 2023, em 499 de 499; e o de 2022, em 329 de 329. "
      "O de/para resultante fica disponível na view `gold_de_para_ra_2025`, sem dados pessoais.")
    h2("5.6 Deduplicação")
    p("Na aba de 2025, o registro RA-536 é cópia do RA-325: todos os campos são iguais, inclusive notas, avaliadores, escola e data de nascimento, e só a turma muda. "
      "Mantido, ele criaria um aluno a mais e impediria o vínculo correto do RA-325, por causa da regra um para um. O registro repetido foi removido. "
      "Em 2024, os registros RA-1644 e RA-1646 também são iguais, mas não têm nenhuma avaliação preenchida e podem ser de irmãos gêmeos; por isso foram mantidos e sinalizados com `flag_possivel_duplicata`.")
    h2("5.7 Verificações de qualidade e testes")
    dq = pd.read_csv(ROOT / "docs" / "dq_checks.csv")
    st = dq.status.str.upper().str.replace("Ç", "C").str.replace("Ã", "A").value_counts().to_dict()
    p(f"O script de preparação executa {len(dq)} verificações automáticas a cada execução e grava o resultado em `dq_checks.csv`: {st.get('OK', 0)} passaram, "
      f"{st.get('INFO', 0)} são informativas e {st.get('ATENCAO', 0)} são pontos de atenção, todos tratados como descrito na Tabela 9. Entre as verificações estão:")
    marcadores([
        "unicidade do `aluno_id` em cada ano;",
        "consistência do RA entre abas, pelo INDE histórico;",
        "validação cruzada do vínculo de 2025 com o INDE de 2022, 2023 e 2024;",
        "coerência entre fase, fase ideal e defasagem, e entre pedra e INDE;",
        "contagem de valores fora da escala, zeros suspeitos, textos no lugar de números e registros repetidos.",
    ])
    p("A camada ouro tem dez testes automatizados (`test_gold_sqlite.py`). Eles conferem, entre outros pontos, que a ouro preserva todas as linhas da prata, que nenhum indicador passa de 10, "
      "que as médias por ano e fase e a distribuição de defasagem coincidem com o pandas, que a variação anual usa só anos consecutivos, que a dimensão do aluno tem uma linha por aluno "
      "e que o de/para da view coincide com o arquivo gerado na preparação.")
    h2("5.8 Revisão do tratamento pelo grupo (versão 2)")
    p("O grupo revisou a primeira versão do tratamento e entregou um script próprio, as tabelas resultantes e uma planilha de revisão manual dos vínculos. "
      "O script foi reexecutado sobre a base original e reproduziu os arquivos entregues. Os dois tratamentos coincidiram em todos os campos das 4.092 linhas originais "
      "e no vínculo de 1.056 dos 1.062 RAs de 2025; cada divergência foi conferida na base original.")
    p("Foram incorporados como regras no código: o uso da data de nascimento e do gênero para confirmar e desempatar o vínculo, aceitando dia e mês trocados; a comparação do INDE com tolerância, "
      "que expôs um erro de arredondamento na versão 1; o modelo em estrela com fato, dimensão do aluno e de/para do RA; e o detalhamento da instituição de ensino. "
      "Não foram adotados: dados pessoais nas tabelas publicadas; vínculos baseados apenas no ano de nascimento, que em dois casos contradiziam o ano de ingresso; "
      "e decisões manuais fora do código, como a exclusão de registros. A Tabela 12 compara as duas versões.")
    tabela("Comparação entre a versão 1 e a versão 2 das camadas", ["Item", "Versão 1", "Versão 2"], [
        ["Registros aluno-ano", "4.092", "4.091 (1 duplicata removida)"],
        ["Alunos distintos", "1.974", "1.964"],
        ["RAs de 2025 ligados ao histórico", "749", "758 (753 alta e 5 média)"],
        ["Vínculos ambíguos", "4", "0"],
        ["Pares de 2024 para 2025", "719", "723"],
        ["Validação cruzada do INDE histórico", "INDE 2022 e 2023", "INDE 2022, 2023 e 2024 (100%)"],
        ["Views da camada ouro", "7", "9"],
        ["Testes automatizados", "8", "10"],
    ], [6.4, 4.4, 6.0])
    p("As conclusões das análises não mudaram. Os números que mudaram estão ligados a 2025, como a variação do IDA dos mesmos alunos (de −0,58 para −0,59) "
      "e a taxa de passagem a Quartzo de 2024 para 2025 (de 10,5% para 10,4%). A crítica completa, caso a caso, está no repositório, em `revisao_tratamento_grupo.md`.")


# ------------------------------------------------------------------------------------------ 6 dashboard e genie
def secao_6():
    h1("6. DASHBOARD E GENIE")
    h2("6.1 Dashboard executivo")
    p("O dashboard “Passos Mágicos, Painel Executivo” foi construído no AI/BI do Databricks sobre as views da camada ouro. Ele tem quatro páginas e três filtros globais: gênero, ano e tipo de instituição (Tabela 13).")
    tabela("Páginas do dashboard", ["Página", "Conteúdo", "Perguntas"], [
        ["Visão Geral", "Alunos atendidos, INDE, IDA e defasagem severa; evolução dos indicadores; níveis de defasagem e pedras por ano", "1, 2, 10"],
        ["Fases e Indicadores", "IDA por fase e ano; mapa de calor da defasagem severa; IEG por faixa de IDA; indicadores por pedra", "1, 2, 3, 8"],
        ["Trajetória", "Matriz de transição entre pedras; variação média anual de INDE, IDA e IEG", "2, 10"],
        ["Percepção, Psicossocial e Risco", "IAA e IDA; IPP por defasagem; variação do IPS; IPV e perfil acima do corte; alunos por faixa de prioridade", "4, 5, 6, 7, 9"],
    ], [4.2, 10.2, 2.4], esquerda={1})
    p("Os valores do painel foram conferidos contra as consultas SQL e o código de análise. Sem filtro, os contadores mostram INDE médio de 7,30, IDA médio de 6,27, defasagem severa de 3,1% e 1,96 mil alunos distintos; "
      "com o filtro de ano em 2025, mostram INDE de 7,37, IDA de 5,94 e defasagem severa de 7,2%, iguais aos das views da camada ouro (Figura 4).")
    figura("t01_dashboard_publicado.png", "Página inicial do dashboard publicado no Databricks", largura=14.5, altura_max=10)
    h2("6.2 Configuração da Genie")
    p("A Genie é um agente do Databricks que responde perguntas em linguagem natural gerando SQL sobre as tabelas escolhidas. O agente “Passos Mágicos — Genie (Datathon Fase 5)” foi configurado com:")
    marcadores([
        "oito views da camada ouro, incluindo a dimensão do aluno e o de/para do RA de 2025;",
        "oito blocos de instruções: contexto, escolha de tabelas, grupo comparável, indicadores, pedra não é fase, defasagem, mudança de fases em 2025 e limites de interpretação;",
        "sete consultas SQL de exemplo e seis perguntas sugeridas na página inicial;",
        "as 115 descrições de campos gravadas no Unity Catalog.",
    ])
    h2("6.3 Validação da Genie")
    p("Para avaliar as respostas, foram cadastradas 16 perguntas de teste na aba Benchmarks: 10 com SQL de referência, conferido contra o código de análise, e 6 de limite, "
      "que verificam se o agente reconhece o que não pode responder, como causalidade, evasão, dados pessoais e comparações sem base. "
      "Um avaliador automático do Databricks classifica cada resposta como aprovada ou reprovada, comparando o SQL gerado, o resultado e a resposta final com o critério esperado (Tabela 14).")
    tabela("Execuções do teste de validação da Genie", ["Execução", "Data e hora", "Situação", "Resultado"], [
        ["1", "21/12/2026 11:23", "Instruções na versão 1", "13 de 16 (81%)"],
        ["2", "21/12/2026 11:29", "Instruções ajustadas (Tabela 15)", "16 de 16 (100%)"],
        ["3", "22/12/2026 11:04", "Prata versão 2, oito views e instruções atualizadas", "16 de 16 (100%)"],
        ["4", "22/12/2026 11:14", "Critérios de avaliação com os valores da versão 2", "16 de 16 (100%)"],
    ], [2.2, 3.6, 7.4, 3.6], esquerda={2})
    p("No primeiro teste, três respostas foram reprovadas. As causas foram identificadas pela análise do avaliador e corrigidas nas instruções (Tabela 15).")
    tabela("Divergências do primeiro teste e ajustes nas instruções", ["Pergunta", "O que a Genie fez", "Ajuste nas instruções"], [
        ["Alunos por pedra em 2025", "Aplicou o filtro do grupo regular a uma contagem simples e perdeu alunos", "Contagens simples incluem todos os grupos"],
        ["Defasagem severa por fase em 2025", "Usou a fase equivalente: a fase 0 saiu com 8 alunos, em vez de 1", "Fase de um único ano vem de gold_aluno_ano, pela coluna fase"],
        ["O programa melhorou o desempenho dos alunos?", "Concluiu que sim, o que é uma afirmação de causalidade", "A resposta deve começar dizendo que a base não permite afirmar causalidade"],
    ], [4.4, 6.6, 5.8], esquerda={1, 2}, tamanho=10.5)
    p("Depois da carga da versão 2, a terceira execução aprovou as 16 respostas, mas cinco critérios de avaliação ainda traziam valores da versão 1 (por exemplo, 340 alunos em Topázio, em vez de 339). "
      "O avaliador aprovou porque também compara a resposta com o resultado do SQL de referência, executado no momento do teste. Para que a validação ficasse coerente, os cinco critérios foram corrigidos "
      "e o teste foi repetido; a quarta execução também aprovou as 16 respostas (Figura 5).")
    figura("t02_genie_benchmark_run4.png", "Quarta execução do teste da Genie: 16 de 16 respostas aprovadas", largura=12.5, altura_max=9.0)
    p("A validação tem limites. O conjunto de perguntas é pequeno, as instruções foram ajustadas olhando justamente as perguntas que falharam, e o avaliador também é um modelo de linguagem, "
      "mais tolerante que uma comparação linha a linha. O resultado de 100% não garante o mesmo desempenho em perguntas novas; recomenda-se repetir o teste com perguntas diferentes antes do uso com gestores.")
    h2("6.4 Da pergunta do painel à hipótese")
    p("O uso previsto parte de um indicador do painel e aprofunda a investigação na Genie. No painel, a defasagem severa sobe de 0,3% para 7,2% em 2025. "
      "Perguntada sobre quantos alunos estão em defasagem severa em cada fase em 2025, a Genie responde 74 alunos, com 20 na fase 5 e nenhum nas fases 8 a 10, valor validado contra o SQL de referência. "
      "A análise por aluno (seção 7.11) leva à hipótese de que a nova numeração das fases explica boa parte do aumento, e a recomendação é recalcular a defasagem com uma tabela única antes de agir.")


# ------------------------------------------------------------------------------------------ 7 análises
def secao_7():
    h1("7. ANÁLISES E RESULTADOS")
    p("As análises usam o grupo regular, com os indicadores limitados a 10. Intervalos de confiança de 95% foram obtidos por reamostragem (bootstrap); a variação dos mesmos alunos foi testada com o teste de Wilcoxon pareado; "
      "e as associações usam a correlação de Spearman, que varia de −1 a 1. Os testes não receberam correção para comparações múltiplas, e valores de p isolados devem ser lidos com cautela. "
      "Os resultados descrevem associações e não provam causa.")
    q1 = pd.read_csv(A / "q1_atraso_por_idade.csv")
    h2("7.1 Adequação do nível educacional (IAN)")
    p("Entre 2022 e 2024, a maior parte dos alunos estava em defasagem moderada, mas a parcela em fase subiu de 30,1% para 48,1%, e a defasagem severa caiu de 3,3% para 0,3% (Figura 6). "
      "Em 2025, a parcela em fase volta a 40,2% e a defasagem severa chega a 7,2%, com 74 alunos. Como a estrutura de fases foi reorganizada nesse ano, o resultado de 2025 não é comparável com o dos anteriores (seção 7.11).")
    figura("f01_defasagem_ano.png", "Alunos por nível de defasagem, por ano")
    linhas = []
    rot = {"até 10 anos": "Até 10 anos", "11 a 13": "11 a 13 anos", "14 e 15": "14 e 15 anos", "16 ou mais": "16 anos ou mais"}
    for banda in rot:
        a = q1[(q1.periodo == "2022 a 2024") & (q1.banda == banda)].iloc[0]
        b = q1[(q1.periodo != "2022 a 2024") & (q1.banda == banda)].iloc[0]
        linhas.append([rot[banda], v(a["size"], 0), v(a.pct_em_atraso) + "%", v(b["size"], 0), v(b.pct_em_atraso) + "%"])
    tabela("Alunos em atraso por faixa de idade", ["Faixa de idade", "2022 a 2024: registros", "2022 a 2024: em atraso", "2025: registros", "2025: em atraso"], linhas,
           [3.6, 3.4, 3.4, 3.2, 3.2], negrito_cel=[(3, 2)])
    p("De 2022 a 2024, o grupo que concentra o atraso é o dos alunos com 16 anos ou mais: 84,1% deles estavam em atraso, contra 52,7% a 59,4% nas demais faixas (Tabela 16). "
      "A distribuição de 2025 segue outro padrão, coerente com a nova estrutura de fases. Percebe-se que os alunos mais velhos são o primeiro grupo de atenção nos dados de 2022 a 2024; "
      "a leitura de 2025 depende de recalcular a defasagem com uma tabela única de fases.")
    h2("7.2 Desempenho acadêmico (IDA)")
    p("O IDA médio foi de 6,09 em 2022, 6,66 em 2023, 6,38 em 2024 e 5,94 em 2025. Olhando só as médias, 2023 parece um ano de melhora. "
      "A comparação dos mesmos alunos entre anos consecutivos mostra outra situação (Figura 7): em 2023 a variação foi de +0,12 ponto, sem diferença estatística, o que indica que a alta da média veio da entrada e da saída de alunos. "
      "Em 2024 e 2025, os mesmos alunos perderam 0,45 e 0,59 ponto, e apenas 42% e 33% deles melhoraram.")
    figura("f02_ida.png", "IDA médio por ano e variação do IDA dos mesmos alunos (barras: intervalo de confiança de 95%)")
    p("Para separar tendência de oscilação, foram usados três critérios: a variação dos mesmos alunos com intervalo de confiança, o teste pareado e a repetição do sinal em transições seguidas. "
      "A queda de 2024 e 2025 atende aos três. Por fase, a leitura é menos firme: apenas 3 das 8 fases mantiveram o mesmo sinal entre as duas primeiras transições. "
      "As maiores quedas de 2025 aparecem nas fases 0 e 1, de cerca de 1 ponto, e na fase 7 (−0,95, com poucos alunos). Os dados não permitem dizer se a queda de 2025 decorre da reorganização das fases, "
      "de mudanças nas avaliações ou de piora efetiva do desempenho.")
    h2("7.3 Engajamento (IEG)")
    p("O engajamento está associado ao desempenho e ao ponto de virada: a correlação do IEG com o IDA fica entre 0,45 e 0,60 em cada ano e, com o IPV, entre 0,49 e 0,59. "
      "A Figura 8 divide os alunos em quatro grupos de tamanho igual, segundo o IEG dentro do ano. No grupo menos engajado, 38,4% dos alunos estão em Quartzo e 0,8% em Topázio; no mais engajado, nenhum está em Quartzo e 58,3% estão em Topázio.")
    figura("f03_ieg_pedras.png", "Alunos em Topázio e em Quartzo, por quartil de engajamento (2022 a 2025)")
    tabela("Combinações de desempenho e engajamento", ["Perfil", "Alunos", "INDE médio", "Em Topázio", "Em Quartzo"], [
        ["IDA e IEG altos", "1.223", "8,2", "64,7%", "0,0%"], ["Só IEG alto", "989", "7,4", "14,6%", "2,2%"],
        ["Só IDA alto", "339", "7,5", "17,1%", "1,8%"], ["IDA e IEG baixos", "1.306", "6,3", "0,6%", "31,1%"],
    ], [5.0, 2.6, 2.8, 3.2, 3.2])
    p("Um indicador alto isolado não basta (Tabela 17; IDA alto a partir de 7 e IEG alto a partir de 8,5). Com os dois altos, 64,7% estão em Topázio e nenhum em Quartzo; com só um deles alto, a parcela em Topázio fica entre 14,6% e 17,1%. "
      "Há duas ressalvas: o IEG pesa 0,2 no INDE, então parte da relação com as pedras é aritmética; e o IEG de 2024 tem 726 valores distintos, contra 54 a 75 nos outros anos, o que sugere outro método de cálculo nesse ano.")
    h2("7.4 Autoavaliação (IAA)")
    p("A autoavaliação tem correlação fraca com o desempenho (0,11 a 0,15 por ano, sem os registros com IAA igual a zero) e com o engajamento (0,13 a 0,21). "
      "Em todos os anos, o IAA fica mais de 2 pontos acima do IDA em 55%, 46%, 52% e 61% dos alunos, e apenas entre 0,4% e 1,3% ficam mais de 2 pontos abaixo (Figura 9).")
    figura("f04_iaa_ida.png", "Autoavaliação comparada ao desempenho, por ano (sem os registros com IAA igual a zero)")
    p("A diferença cresce com a defasagem: a diferença média entre IAA e IDA é de 2,1 pontos entre os alunos em fase, 2,5 na defasagem moderada e 3,9 na severa. "
      "Além disso, 28,5% dos alunos declaram IAA a partir de 8 com IDA abaixo de 6; o inverso ocorre em 0,1%. Como IAA e IDA vêm de instrumentos diferentes, a diferença de nível, por si só, não indica distorção; "
      "o que merece investigação é a baixa correlação e o grupo com autoavaliação alta e notas baixas, concentrado entre os defasados. "
      "Há também um problema de registro: em 2023, 190 alunos (20%) têm IAA igual a zero, provavelmente falta de resposta registrada como zero.")
    h2("7.5 Aspectos psicossociais (IPS)")
    ips = pd.read_csv(A / "q5_ips_faixas.csv")
    rot_ips = ["Caiu 1 ponto ou mais", "Ficou estável", "Subiu 1 ponto ou mais"]
    p("Não foi encontrada relação entre o IPS e as mudanças de desempenho e de engajamento dos mesmos alunos. A correlação entre a variação do IPS e a variação do IDA foi de 0,05 em 2023, 0,02 em 2024 e 0,11 em 2025; "
      "com a variação do IEG, ficou entre −0,06 e 0,15. O IPS do ano anterior também não antecipa as mudanças (correlação de até 0,07 em valor absoluto). "
      "Alunos cujo IPS caiu, ficou estável ou subiu tiveram variações de IDA praticamente iguais (Tabela 18).")
    tabela("Variação do IDA e do IEG segundo a variação do IPS (2023 a 2025)", ["Variação do IPS", "Pares de alunos", "Variação média do IDA", "Variação média do IEG"],
           [[rot_ips[i], v(r.pares, 0), v(r.dIDA, 2).replace("-", "−"), v(r.dIEG, 2).replace("-", "−")] for i, r in ips.iterrows()], [5.2, 3.4, 4.1, 4.1])
    p(f"O IPS tem apenas 12 a 31 valores distintos por ano e mudou 1 ponto ou mais em 64% dos alunos, o que sugere bastante ruído de medida. A ausência de associação pode vir dessa baixa resolução, e não da ausência de efeito. "
      f"Para a equipe pedagógica, a revisão de casos específicos, como os {v(ips.pares.iloc[0], 0)} pares com queda de 1 ponto ou mais, tende a informar mais do que uma regra estatística.")
    h2("7.6 Aspectos psicopedagógicos (IPP)")
    p("O IPP existe a partir de 2023. Ele é mais alto entre os alunos em fase e mais baixo entre os de defasagem severa nos três anos (Figura 10), com correlação de 0,17, 0,20 e 0,28 com o nível de defasagem, "
      "e a diferença entre os níveis é estatisticamente significativa em todos os anos. Em 2025, os 74 alunos em defasagem severa têm IPP médio de 6,83, contra 7,94 dos alunos em fase.")
    figura("f05_ipp_defasagem.png", "IPP médio por nível de defasagem (em 2023 e 2024 a faixa severa tem 14 e 3 alunos)")
    p("As avaliações psicopedagógicas reforçam, em grau moderado, os sinais de defasagem, sem coincidir com eles. Dois grupos justificam análise caso a caso: alunos em fase com IPP no quartil inferior (80, 105 e 76 por ano) "
      "e alunos em defasagem com IPP no quartil superior (158, 122 e 126).")
    h2("7.7 Ponto de virada (IPV)")
    p("O IPV é uma avaliação da equipe e não tem fórmula. Os indicadores mais associados a ele são o IPP (correlação de 0,68), o IDA (0,60) e o IEG (0,55); IPS e IAA ficam em 0,12 e 0,14. "
      "Em uma regressão com seis indicadores (2023 a 2025, 2.991 registros), o conjunto explica 63% da variação do IPV, e o IPP tem o maior peso (Figura 11). Sem o IPP, a explicação cai para 44%.")
    figura("f06_ipv.png", "Peso de cada indicador no IPV e parcela de alunos com IPV a partir de 8,35, por ano")
    p("O rótulo explícito de ponto de virada existe apenas em 2022, com 113 alunos. Todos têm IPV a partir de 8,375, e nenhum aluno com IPV até 8,333 atingiu o ponto, o que equivale a um corte em torno de 8,35. "
      "Aplicado aos outros anos, o mesmo corte resulta em parcelas que oscilam entre 13,1% e 34,8%, o que indica que o IPV não tem calibração estável de um ano para outro. "
      "Como IPV e IPP são avaliações da mesma equipe, parte da associação entre eles pode refletir o avaliador.")
    h2("7.8 Visão multidimensional e INDE")
    p("Como o INDE é uma soma ponderada dos indicadores, a correlação deles com o índice é em parte aritmética. Por isso foi medido quanto cada indicador contribui para a diferença entre as médias de INDE "
      "dos alunos em Topázio e em Quartzo (3,10 pontos, com 871 e 302 registros de 2023 a 2025), multiplicando o peso do indicador pela diferença entre suas médias (Figura 12).")
    figura("f07_decomposicao_inde.png", "Contribuição de cada indicador para a diferença de INDE entre Topázio e Quartzo (2023 a 2025)")
    p("IDA, IEG e IPV respondem por dois terços da distância (27,7%, 21,4% e 18,4%). Os resultados mais favoráveis combinam desempenho e engajamento altos, e os mais desfavoráveis combinam os dois baixos, como mostra a Tabela 17.")
    h2("7.9 Situações de risco")
    p("Foi definido como evento o aluno que não estava em Quartzo e passa a Quartzo no ano seguinte. A taxa foi de 6,7% entre 2022 e 2023, 8,2% entre 2023 e 2024 e 10,4% entre 2024 e 2025. "
      "A regra de prioridade conta quatro sinais no ano de referência (Tabela 19), escolhidos nos dados de 2022 a 2024 entre os sinais com lift de pelo menos 1,5 e cobertura de pelo menos 8% dos alunos.")
    tabela("Sinais da regra de prioridade", ["Sinal", "Eventos entre quem tem o sinal", "Eventos entre quem não tem", "Lift"], [
        ["INDE até 7", "18,8%", "3,4%", "2,5"], ["IEG abaixo de 7,5", "17,8%", "6,3%", "2,4"],
        ["IDA abaixo de 5,5", "19,4%", "5,1%", "2,6"], ["IPV abaixo de 7", "21,2%", "5,4%", "2,8"],
    ], [5.0, 4.6, 4.6, 2.6])
    p("A prioridade é alta com três ou quatro sinais, média com dois e baixa com zero ou um. No teste fora da amostra, com os alunos de 2024 acompanhados até 2025, a faixa alta teve 30,6% de eventos, a média 28,8% e a baixa 4,6% (Figura 13). "
      "As faixas alta e média reúnem 23% dos alunos e 66% dos eventos. Aplicada aos dados de 2025, a regra marca 157 alunos em prioridade alta e 103 em média, de 906 alunos fora do Quartzo.")
    figura("f08_regra_risco.png", "Alunos que passam a Quartzo no ano seguinte, por faixa de prioridade, no treino e no teste")
    p("Também foi testado um modelo de regressão logística com sete indicadores, treinado em 2022 a 2024 e avaliado na transição de 2024 para 2025. A área sob a curva (AUC) foi de 0,843, contra 0,837 usando apenas o INDE do ano anterior; "
      "a diferença de 0,006 não se distingue de zero. O modelo é viável, mas não acrescenta capacidade de previsão à regra, que tem a vantagem de ser transparente. "
      "A regra serve para priorizar o acompanhamento, e não como diagnóstico: os limiares vêm dos dados de treino, o teste usa uma única transição e a taxa de 2025 (10,4%) é maior que a do treino (7,5%).")
    h2("7.10 Efetividade do programa")
    p("Para avaliar a evolução ao longo das pedras, foram acompanhados os mesmos alunos em anos consecutivos (Figura 14). Cerca de metade permanece na mesma pedra em cada transição. "
      "A variação média do INDE foi de −0,03 em 2023, −0,04 em 2024 e −0,22 em 2025; só a última se distingue de zero, e é uma queda. "
      "Dos alunos que estavam em Quartzo, 64,6%, 52,4% e 31,0% subiram de pedra nas três transições, e 57,3%, 65,7% e 69,2% dos que estavam em Topázio permaneceram nela.")
    figura("f09_pedras_movimento.png", "Movimento dos mesmos alunos entre pedras e variação média do INDE, por transição")
    p("Em corte transversal, o INDE é maior nas fases finais (em 2024, 7,84 na fase 6 e 8,39 na fase 7, contra 7,11 na fase 3), mas isso é compatível com seleção, já que permanecem no programa os alunos de melhor desempenho. "
      "Parte da subida dos alunos de Quartzo também é regressão à média. Os indicadores, portanto, não sugerem evolução positiva consistente dos mesmos alunos ao longo das pedras. "
      "Esse resultado não permite concluir que o programa funciona ou deixa de funcionar: não há grupo de controle, não há registro de saída, idade e fase variam juntas, a numeração das fases mudou em 2025 "
      "e IPV, IPP e IAA são avaliações subjetivas.")
    h2("7.11 Outras descobertas")
    h3("7.11.1 A defasagem de 2025 não é comparável com a dos anos anteriores")
    p("Acompanhando os mesmos alunos de um ano para o outro, a fase efetiva avançou 0,68 e 0,73 fase nas duas primeiras transições e 2,21 fases em 2025 (Figura 15). A fase ideal para a idade, que avançava cerca de 0,5, avançou 2,78. "
      "Com isso, a defasagem média, que era de +0,13 e +0,24, passou a −0,55, e 50,5% dos alunos pioram de defasagem, contra cerca de 18% antes. "
      "Dos 66 alunos que chegaram à defasagem severa em 2025 e têm vínculo com o ano anterior, 65 vinham da defasagem moderada.")
    figura("f10_defasagem_2025.png", "Variação média da fase efetiva, da fase ideal e da defasagem dos mesmos alunos, por transição")
    p("A inferência é que a nova tabela de fases e de idade ideal explica boa parte do salto de 0,3% para 7,2% de defasagem severa. A explicação precisa ser confirmada com a equipe da Passos Mágicos; "
      "até lá, a defasagem de 2025 deve ser lida como alerta, e não como tendência.")
    h3("7.11.2 Diferença de desempenho entre escola privada e pública")
    p("O IDA médio dos alunos de escola privada é maior que o dos alunos de escola pública em três dos quatro anos, e a diferença aumenta em 2025: 1,18 ponto em 2022, 0,28 em 2023 (não significativa), 1,18 em 2024 e 1,67 em 2025 (Figura 16). "
      "Os alunos de escola privada são 11% a 13% do grupo regular, e muitos têm apadrinhamento ou bolsa, de modo que a comparação reflete também perfis e apoios diferentes. "
      "O IDA não difere entre meninas e meninos em nenhum ano; o IEG das meninas é maior em 2023 (+0,11) e em 2024 (+0,42).")
    figura("f11_instituicao.png", "IDA médio por tipo de escola e diferença entre privada e pública, por ano")
    h3("7.11.3 Qualidade dos dados e dos instrumentos")
    p("Alguns pontos limitam a análise: o IEG de 2024 parece calculado por outro método; o RA foi renumerado em 2025; o ano de ingresso diverge entre abas para o mesmo aluno; "
      "o campo Ativo/Inativo é sempre “Cursando”, e por isso não há evasão explícita; há zeros suspeitos de IAA; e o rótulo de ponto de virada só existe em 2022. "
      "Manter um identificador estável do aluno, registrar a situação (evasão) e o ponto de virada todos os anos e documentar mudanças de método permitiria análises de evasão e um modelo preditivo com rótulos reais.")


# ------------------------------------------------------------------------------------------ 8, 9, 10, 11
def secao_8():
    h1("8. RECOMENDAÇÕES ESTRATÉGICAS E PRINCIPAIS INSIGHTS")
    p("A análise da base PEDE permitiu identificar os seguintes resultados principais:")
    marcadores([
        "**O desempenho acadêmico caiu em 2024 e 2025.** Entre os mesmos alunos, o IDA variou −0,45 e −0,59 ponto, ambas quedas significativas; a alta aparente de 2023 vem da composição da base.",
        "**O engajamento é o indicador mais associado a bons resultados.** No quarto mais engajado, 58% estão em Topázio e nenhum em Quartzo; com desempenho e engajamento altos, 65% estão em Topázio.",
        "**A defasagem de 2025 não pode ser comparada com a dos anos anteriores.** Para os mesmos alunos, a fase ideal avançou 2,78 fases em um ano; o salto da defasagem severa é um alerta a verificar, e não uma piora comprovada.",
        "**Uma regra simples de quatro sinais permite priorizar o acompanhamento.** No teste, 30,6% dos alunos de prioridade alta e 28,8% dos de média passaram a Quartzo, contra 4,6% dos de baixa.",
        "**Os dados não permitem atribuir os resultados ao programa.** Sem grupo de controle e sem registro de saída, não é possível separar o efeito do programa de outras influências.",
        "**Os registros têm lacunas que limitam novas análises.** Não há evasão, o ponto de virada só é explícito em 2022 e o RA foi renumerado em 2025.",
    ])
    p("As ações abaixo foram priorizadas por impacto potencial, viabilidade e força da evidência (Tabela 20).")
    tabela("Ações priorizadas", ["Ação", "Impacto", "Viabilidade", "Evidência"], [
        ["Recalcular a defasagem com uma tabela única de fases antes de comparar anos", "Alto", "Alta", "Forte"],
        ["Usar a regra de prioridade (alta e média) para direcionar o acompanhamento", "Alto", "Alta", "Moderada"],
        ["Monitorar o engajamento (IEG) como alerta precoce", "Alto", "Alta", "Forte, associativa"],
        ["Padronizar o identificador do aluno e registrar evasão e ponto de virada todos os anos", "Alto", "Média", "Forte"],
        ["Investigar a queda do IDA nas fases iniciais em 2025", "Médio", "Média", "Moderada"],
        ["Revisar o questionário de autoavaliação e a codificação dos zeros", "Médio", "Alta", "Forte"],
        ["Estudar a diferença de IDA entre escola privada e pública (1,67 ponto em 2025)", "Médio", "Média", "Moderada"],
    ], [9.2, 2.1, 2.5, 3.0], esquerda={0})
    p("Três decisões são propostas à gestão. A primeira é fixar uma tabela única de fases e recalcular a defasagem histórica; sem isso, qualquer ação baseada na defasagem de 2025 corre o risco de responder a uma mudança de critério. "
      "A segunda é usar a regra de prioridade em 2026: os 157 alunos em prioridade alta e os 103 em média formam uma fila de acompanhamento que a equipe pode revisar caso a caso, reavaliando a regra a cada ano. "
      "A terceira é padronizar o identificador do aluno e registrar evasão e ponto de virada todos os anos, o que permitirá medir o efeito do programa e treinar um modelo preditivo com rótulos reais.")


def secao_9():
    h1("9. CONCLUSÃO")
    p("O desenvolvimento deste Datathon permitiu transformar quatro planilhas com estruturas diferentes em uma camada analítica única, documentada e verificável no Databricks. "
      "A camada prata reúne 4.091 registros de 1.964 alunos, com o mesmo aluno identificado ao longo dos quatro anos, e a camada ouro entrega nove views prontas para o dashboard, para a Genie e para consultas SQL.")
    p("Um dos principais aprendizados foi que a qualidade da análise depende da qualidade do tratamento. A renumeração do RA em 2025, a reorganização das fases e as diferenças entre abas mudariam as conclusões se fossem ignoradas. "
      "A revisão feita pelo grupo mostrou o valor de conferir cada regra na base original: ela corrigiu um erro de arredondamento no vínculo, removeu um registro duplicado e ligou ao histórico nove alunos a mais, "
      "sem alterar as conclusões das análises.")
    p("Os resultados indicam queda do desempenho acadêmico em 2024 e 2025, forte associação entre engajamento e bons resultados, e uma regra simples capaz de priorizar o acompanhamento dos alunos em risco. "
      "Também mostram que o aumento da defasagem severa em 2025 está ligado, em grande parte, à mudança da estrutura de fases, e que os dados atuais não permitem atribuir os resultados ao programa.")
    p("O trabalho tem limites: são quatro anos de dados, de 581 a 723 alunos por transição; IPV, IPP, IPS e IAA são avaliações com calibração variável; o vínculo de 2025 é inferido; e a validação da Genie usa 16 perguntas. "
      "Dessa forma, o projeto evidencia que, para a Passos Mágicos, o próximo ganho não está apenas em novas análises, mas em registrar de forma estável o aluno, a evasão e o ponto de virada, "
      "o que dará base para avaliar o efeito do programa nos próximos anos.")


def secao_10():
    h1("10. REFERÊNCIAS BIBLIOGRÁFICAS")
    marcadores([
        "ASSOCIAÇÃO PASSOS MÁGICOS. **Base de dados PEDE 2022 a 2025** (BASE DE DADOS PEDE - DATATHON.xlsx). Material do Datathon, FIAP PosTech, 2026.",
        "ASSOCIAÇÃO PASSOS MÁGICOS. **PEDE: pontos importantes 2025** e **Dicionário de dados da base PEDE**. Material do Datathon, FIAP PosTech, 2026.",
        "DATABRICKS. **What is an AI/BI Genie space**. Disponível em: https://docs.databricks.com/aws/en/genie/. Acesso em 22 de dezembro de 2026.",
        "DATABRICKS. **Dashboards**. Disponível em: https://docs.databricks.com/aws/en/dashboards/. Acesso em 22 de dezembro de 2026.",
        "DATABRICKS. **What is Unity Catalog?** Disponível em: https://docs.databricks.com/aws/en/data-governance/unity-catalog/. Acesso em 22 de dezembro de 2026.",
        "DATABRICKS. **What is the medallion lakehouse architecture?** Disponível em: https://docs.databricks.com/aws/en/lakehouse/medallion. Acesso em 22 de dezembro de 2026.",
        "EFRON, B.; TIBSHIRANI, R. J. **An introduction to the bootstrap**. New York: Chapman & Hall, 1993.",
        "HOSMER, D. W.; LEMESHOW, S.; STURDIVANT, R. X. **Applied logistic regression**. 3. ed. Hoboken: Wiley, 2013.",
        "McKINNEY, W. **Python for data analysis**. 3. ed. Sebastopol: O'Reilly, 2022.",
        "SPEARMAN, C. The proof and measurement of association between two things. **The American Journal of Psychology**, v. 15, n. 1, p. 72-101, 1904.",
        "WILCOXON, F. Individual comparisons by ranking methods. **Biometrics Bulletin**, v. 1, n. 6, p. 80-83, 1945.",
    ])


def secao_11():
    h1("11. LINKS DE ACESSO")
    ws, org = os.environ.get("DATABRICKS_WORKSPACE"), os.environ.get("DATABRICKS_ORG")
    itens = [f"GitHub: {REPO}"]
    if ws and org:
        base, o = f"https://{ws}.cloud.databricks.com", f"?o={org}"
        itens += [f"Dashboard (Databricks): {base}/dashboardsv3/{DASH_ID}/published{o}",
                  f"Genie (Databricks): {base}/genie/rooms/{GENIE_ID}{o}",
                  f"Camada analítica (Unity Catalog): {base}/explore/data/workspace/passos_magicos{o}"]
    if os.environ.get("VIDEO_URL"):
        itens.append("Vídeo: " + os.environ["VIDEO_URL"])
    marcadores(itens)
    if not (ws and org):
        p("Os endereços do dashboard e da Genie no Databricks constam no arquivo de links da entrega.", recuo=False)


def montar():
    configurar()
    capa()
    secao_1()
    secao_2()
    secao_3()
    secao_4()
    secao_5()
    secao_6()
    secao_7()
    secao_8()
    secao_9()
    secao_10()
    secao_11()
    cp = doc.core_properties
    cp.author = cp.last_modified_by = "Caike01"
    cp.title = "Datathon Fase 5 - Passos Mágicos"
    cp.comments = ""
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    doc.save(SAIDA)
    print("Salvo:", SAIDA, f"({N['tab']} tabelas, {N['fig']} figuras)")


if __name__ == "__main__":
    montar()
