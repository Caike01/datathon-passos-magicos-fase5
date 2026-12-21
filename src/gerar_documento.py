"""Converte docs/DOCUMENTO_COMPLETO_PROJETO.md em DOCX (e o PDF sai do Word via docs/exportar_documento.ps1).

Dois modos:
  python src/gerar_documento.py                    -> docs/DOCUMENTO_COMPLETO_PROJETO.docx (versão pública, com <WORKSPACE> e <ORG>)
  python src/gerar_documento.py --completo SAIDA   -> mesma coisa, com o endereço real do Databricks (use só na pasta de entrega)

O endereço real do workspace não fica em nenhum arquivo versionado: informe por variáveis de ambiente
DATABRICKS_WORKSPACE (ex.: dbc-xxxx-xxxx) e DATABRICKS_ORG (ex.: 1234567890123456) ao usar --completo.
"""
import argparse
import os
import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "docs" / "DOCUMENTO_COMPLETO_PROJETO.md"
AZUL_ESCURO = RGBColor(0x0F, 0x27, 0x44)
CINZA = RGBColor(0x52, 0x51, 0x4E)
LARGURA_MAX_CM, ALTURA_MAX_CM = 16.5, 20.0

TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|https?://[^\s)<>`]{3,}|(?<!\*)\*(?!\*)[^*\n]+?\*(?!\*))")


def sombrear(elem, cor):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor)
    elem.append(shd)


def hiperlink(par, url, texto):
    rid = par.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    cor = OxmlElement("w:color")
    cor.set(qn("w:val"), "1C5CAB")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rpr.append(cor)
    rpr.append(u)
    r.append(rpr)
    t = OxmlElement("w:t")
    t.text = texto
    t.set(qn("xml:space"), "preserve")
    r.append(t)
    h.append(r)
    par._p.append(h)


def runs(par, texto, negrito=False, tamanho=None, cor=None):
    for parte in TOKEN.split(texto):
        if not parte:
            continue
        if parte.startswith("**") and parte.endswith("**") and len(parte) > 4:
            runs(par, parte[2:-2], True, tamanho, cor)
        elif parte.startswith("`") and parte.endswith("`"):
            r = par.add_run(parte[1:-1])
            r.font.name = "Consolas"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            r.font.size = Pt((tamanho or 10.5) - 1)
            r.bold = negrito
            r.font.color.rgb = RGBColor(0x8A, 0x2B, 0x0E)
        elif parte.startswith("[") and "](" in parte:
            rot, url = re.match(r"\[([^\]]+)\]\(([^)]+)\)", parte).groups()
            if url.startswith("http"):
                hiperlink(par, url, rot)
            else:
                r = par.add_run(rot)
                r.bold = negrito
        elif re.fullmatch(r"https?://[^\s)<>`]{3,}", parte):
            hiperlink(par, parte, parte)
        elif parte.startswith("*") and parte.endswith("*") and len(parte) > 2:
            r = par.add_run(parte[1:-1])
            r.italic = True
            r.bold = negrito
            if tamanho:
                r.font.size = Pt(tamanho)
        else:
            r = par.add_run(parte)
            r.bold = negrito
            if tamanho:
                r.font.size = Pt(tamanho)
            if cor:
                r.font.color.rgb = cor


def campo(par, instrucao):
    for tipo, txt in (("begin", None), (None, instrucao), ("separate", None), (None, "Clique com o botão direito e escolha Atualizar campo."), ("end", None)):
        r = par.add_run()
        if tipo:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), tipo)
            r._r.append(f)
        elif txt == instrucao:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = instrucao
            r._r.append(it)
        else:
            r.text = txt


def estilos(doc):
    s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.orientation = WD_ORIENT.PORTRAIT
    s.left_margin = s.right_margin = Cm(2)
    s.top_margin, s.bottom_margin = Cm(2), Cm(2)
    n = doc.styles["Normal"]
    n.font.name = "Calibri"
    n._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    n.font.size = Pt(10.5)
    n.paragraph_format.space_after = Pt(6)
    n.paragraph_format.line_spacing = 1.12
    for nome, tam, antes, depois in (("Heading 1", 17, 20, 8), ("Heading 2", 13.5, 14, 5), ("Heading 3", 11.5, 10, 4)):
        h = doc.styles[nome]
        h.font.name = "Calibri"
        for atrib in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            h._element.rPr.rFonts.attrib.pop(qn(atrib), None)
        h.font.size = Pt(tam)
        h.font.bold = True
        h.font.color.rgb = AZUL_ESCURO
        h.paragraph_format.space_before = Pt(antes)
        h.paragraph_format.space_after = Pt(depois)
        h.paragraph_format.keep_with_next = True
    # rodapé com número de página
    p = s.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Datathon Fase 5 — Passos Mágicos · página ")
    r.font.size = Pt(8.5)
    r.font.color.rgb = CINZA
    campo(p, "PAGE")


def tabela(doc, linhas):
    cab = [c.strip() for c in linhas[0].strip().strip("|").split("|")]
    corpo = [[c.strip() for c in l.strip().strip("|").split("|")] for l in linhas[2:]]
    t = doc.add_table(rows=1, cols=len(cab))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    tam = 8.5 if len(cab) >= 4 else 9
    for i, c in enumerate(cab):
        cel = t.rows[0].cells[i]
        sombrear(cel._tc.get_or_add_tcPr(), "0F2744")
        cel.paragraphs[0].paragraph_format.space_after = Pt(2)
        runs(cel.paragraphs[0], c, True, tam, RGBColor(0xFF, 0xFF, 0xFF))
    trpr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    trpr.append(th)
    for k, l in enumerate(corpo):
        row = t.add_row()
        cs = OxmlElement("w:cantSplit")
        row._tr.get_or_add_trPr().append(cs)
        for i in range(len(cab)):
            cel = row.cells[i]
            if k % 2:
                sombrear(cel._tc.get_or_add_tcPr(), "EEF3FA")
            p = cel.paragraphs[0]
            p.paragraph_format.space_after = Pt(2)
            runs(p, l[i] if i < len(l) else "", False, tam)
    for row in t.rows:
        for cel in row.cells:
            tcpr = cel._tc.get_or_add_tcPr()
            mar = OxmlElement("w:tcMar")
            for lado in ("top", "bottom"):
                m = OxmlElement(f"w:{lado}")
                m.set(qn("w:w"), "40")
                m.set(qn("w:type"), "dxa")
                mar.append(m)
            tcpr.append(mar)
    bordas = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{lado}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:color"), "C9CED6")
        bordas.append(b)
    t._tbl.tblPr.append(bordas)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def imagem(doc, alt, caminho_rel, base):
    arq = (base / caminho_rel).resolve()
    if not arq.exists():
        p = doc.add_paragraph(f"[imagem não encontrada: {caminho_rel}]")
        return
    w, h = Image.open(arq).size
    larg = LARGURA_MAX_CM
    if h / w * larg > ALTURA_MAX_CM:
        larg = ALTURA_MAX_CM * w / h
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(arq), width=Cm(larg))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(10)
    r = c.add_run(alt)
    r.italic = True
    r.font.size = Pt(9)
    r.font.color.rgb = CINZA


def converter(md, saida, subst):
    for k, v in subst.items():
        md = md.replace(k, v)
    base = FONTE.parent
    doc = Document()
    estilos(doc)
    linhas = md.split("\n")
    i = 0
    capa_pendente = False
    em_codigo = False
    while i < len(linhas):
        l = linhas[i]
        if l.startswith("```"):
            em_codigo = not em_codigo
            i += 1
            continue
        if em_codigo:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            sombrear(p._p.get_or_add_pPr(), "F4F3EF")
            r = p.add_run(l if l else " ")
            r.font.name = "Consolas"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            r.font.size = Pt(7.5)
            i += 1
            continue
        if not l.strip():
            i += 1
            continue
        if l.startswith("# "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(120)
            p.paragraph_format.space_after = Pt(10)
            r = p.add_run(l[2:].strip())
            r.bold = True
            r.font.size = Pt(26)
            r.font.color.rgb = AZUL_ESCURO
            capa_pendente = True
        elif l.startswith("## "):
            doc.add_heading(l[3:].strip(), 1)
        elif l.startswith("### "):
            doc.add_heading(l[4:].strip(), 2)
        elif l.startswith("#### "):
            doc.add_heading(l[5:].strip(), 3)
        elif l.startswith("!["):
            m = re.match(r"!\[(.*)\]\((.*)\)", l.strip())
            imagem(doc, m.group(1), m.group(2), base)
        elif l.startswith("|"):
            bloco = []
            while i < len(linhas) and linhas[i].startswith("|"):
                bloco.append(linhas[i])
                i += 1
            tabela(doc, bloco)
            continue
        elif l.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.4)
            sombrear(p._p.get_or_add_pPr(), "EEF3FA")
            runs(p, l[2:].strip())
        elif re.match(r"- \[[ x]\] ", l):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.9)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            p.paragraph_format.space_after = Pt(3)
            p.add_run("☐  " if l[3] == " " else "☑  ")
            runs(p, l[6:].strip())
        elif l.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(3)
            runs(p, l[2:].strip())
        elif re.match(r"\d+\. ", l):
            n, resto = re.match(r"(\d+)\. (.*)", l).groups()
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.9)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            p.paragraph_format.space_after = Pt(3)
            p.add_run(f"{n}.  ")
            runs(p, resto)
        else:
            p = doc.add_paragraph()
            if capa_pendente:
                runs(p, l.strip(), False, 13, CINZA)
                # sumário e quebra de página depois da capa
                doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
                t = doc.add_paragraph()
                r = t.add_run("Sumário")
                r.bold = True
                r.font.size = Pt(17)
                r.font.color.rgb = AZUL_ESCURO
                campo(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')
                doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
                capa_pendente = False
            else:
                runs(p, l.strip())
        i += 1
    doc.core_properties.author = "Caike01"
    doc.core_properties.last_modified_by = "Caike01"
    doc.core_properties.title = "Datathon Fase 5 — Passos Mágicos: documento completo do projeto"
    doc.core_properties.comments = ""
    doc.save(saida)
    print("Salvo:", saida)


def normalizar_autor(caminho):
    """O Word grava o nome do usuário do Windows em 'último a salvar'; troca pelo usuário do GitHub."""
    doc = Document(caminho)
    doc.core_properties.author = "Caike01"
    doc.core_properties.last_modified_by = "Caike01"
    doc.save(caminho)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--completo", default="", help="caminho de saída da versão com o endereço real do Databricks")
    ap.add_argument("--normalizar-autor", default="", help="ajusta os metadados de autoria de um DOCX já salvo pelo Word")
    a = ap.parse_args()
    if a.normalizar_autor:
        normalizar_autor(a.normalizar_autor)
        raise SystemExit(0)
    md = FONTE.read_text(encoding="utf-8")
    if a.completo:
        ws, org = os.environ.get("DATABRICKS_WORKSPACE", ""), os.environ.get("DATABRICKS_ORG", "")
        if not ws or not org:
            raise SystemExit("Defina DATABRICKS_WORKSPACE e DATABRICKS_ORG para gerar a versão completa.")
        converter(md, a.completo, {"<WORKSPACE>": ws, "<ORG>": org})
    else:
        converter(md, str(RAIZ / "docs" / "DOCUMENTO_COMPLETO_PROJETO.docx"), {})
