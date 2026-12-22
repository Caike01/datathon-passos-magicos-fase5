"""Monta a pasta ../2_ENTREGA_APP_POS (o que vai para o aplicativo da pós).

Cria: 01_ENTREGA_LINKS.txt, 02_DOCUMENTO_COMPLETO_DO_PROJETO.docx/.pdf, 03_DOCUMENTO_DE_ENTREGA/, 04_EVIDENCIAS/,
05_VIDEO/ e CHECKLIST_ENTREGA.md.

O endereço real do workspace do Databricks não fica no repositório: informe nas variáveis de ambiente
DATABRICKS_WORKSPACE (ex.: dbc-xxxx-xxxx) e DATABRICKS_ORG (ex.: 1234567890123456). Sem elas, o TXT sai com <WORKSPACE> e <ORG>.

Uso (PowerShell):  $env:DATABRICKS_WORKSPACE="dbc-..."; $env:DATABRICKS_ORG="..."; python src/montar_entrega.py
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import gerar_documento

RAIZ = Path(__file__).resolve().parent.parent
DEST = RAIZ.parent / "2_ENTREGA_APP_POS"
GH = "https://github.com/Caike01/datathon-passos-magicos-fase5"
BLOB = GH + "/blob/main/"
DASH_ID = "01f1fd4d89361f8eabb7f26b6c192b93"
GENIE_ID = "01f1fd48da9e17f881c1964c7ac4b2eb"


def links_txt(ws, org):
    base = f"https://{ws}.cloud.databricks.com"
    o = f"?o={org}"
    return f"""DATATHON FASE 5 - PASSOS MÁGICOS - LINKS DA ENTREGA
Grupo: Armando Caliari Silva (rm372117), Caike Herbe Jauch Soares (rm371123), Gabriel Santos de Oliveira Arruda (rm371178),
       Gustavo Ferreira da Silva Santana (rm370545), Kauan Lucas Gomes Jardim (rm370438)

1. REPOSITÓRIO GITHUB (código de ingestão, preparação, análise e documentação das decisões técnicas)
   {GH}
   Ingestão e preparação ..... {BLOB}src/pede_prep.py
   Análise ................... {BLOB}src/analise.py
   Decisões técnicas ......... {BLOB}docs/decisoes_tecnicas.md
   Revisão do tratamento (v2)  {BLOB}docs/revisao_tratamento_grupo.md
   Documento completo ........ {BLOB}docs/DOCUMENTO_COMPLETO_PROJETO.pdf

2. CAMADA ANALÍTICA NO DATABRICKS (tabelas organizadas, métricas documentadas, evidências de qualidade)
   Esquema workspace.passos_magicos (tabela prata + 9 views ouro):
   {base}/explore/data/workspace/passos_magicos{o}
   Métricas documentadas ..... {BLOB}docs/dicionario_metricas.md
   Validações de qualidade ... {BLOB}docs/dq_checks.csv
   SQL da camada ouro ........ {BLOB}sql/03_gold.sql
   Descrições dos campos ..... {BLOB}sql/04_comentarios.sql
   Testes da camada ouro ..... {BLOB}tests/test_gold_sqlite.py
   Print do catálogo ......... {BLOB}evidencias/databricks_catalogo_tabelas_views.jpg
   Conferência da carga ...... {BLOB}evidencias/databricks_validacao_prata_v2.jpg

3. DASHBOARD EXECUTIVO (AI/BI Dashboard, 4 páginas, filtros de Gênero, Ano e Tipo de Instituição)
   Publicado ................. {base}/dashboardsv3/{DASH_ID}/published{o}
   Descrição e conferência ... {BLOB}docs/dashboard.md
   Print da versão publicada . {BLOB}evidencias/dashboard_publicado.jpg
   Prints das páginas ........ {BLOB}evidencias/dashboard_p1_visao_geral.jpg
                               {BLOB}evidencias/dashboard_p2_fases_indicadores.jpg
                               {BLOB}evidencias/dashboard_p3_trajetoria.jpg
                               {BLOB}evidencias/dashboard_p4_percepcao_e_ipp.jpg
                               {BLOB}evidencias/dashboard_p4_ipv_e_perfil.jpg
                               {BLOB}evidencias/dashboard_p4_risco.jpg
                               {BLOB}evidencias/dashboard_filtro_ano_2025.jpg (filtro funcionando)

4. GENIE CONFIGURADO (contexto semântico, perguntas sugeridas, testes realizados)
   Agente .................... {base}/genie/rooms/{GENIE_ID}{o}
   Instruções gerais ......... {BLOB}genie/instrucoes_gerais.md
   Perguntas sugeridas ....... {BLOB}genie/perguntas_sugeridas.md
   Consultas de exemplo ...... {BLOB}genie/exemplos_sql.sql
   Print da configuração ..... {BLOB}evidencias/genie_agente_configurado_sobre.jpg
   Print das perguntas ....... {BLOB}evidencias/genie_perguntas_sugeridas.jpg

5. VALIDAÇÃO DA GENIE (16 perguntas testadas, comparação com SQL de referência e análise das divergências)
   Resultado e divergências .. {BLOB}genie/resultados_validacao.md
   SQL de referência ......... {BLOB}genie/benchmarks.sql
   Valores esperados ......... {BLOB}genie/validacao_genie.md
   Print do run 1 (13/16) .... {BLOB}evidencias/genie_benchmark_run1_13de16_81pct.jpg
   Print do run 2 (16/16) .... {BLOB}evidencias/genie_benchmark_run2_16de16_100pct.jpg
   Print do run 3 (16/16) .... {BLOB}evidencias/genie_benchmark_run3_16de16_100pct.jpg (prata v2)
   Print do run 4 (16/16) .... {BLOB}evidencias/genie_benchmark_run4_16de16_100pct.jpg (critérios com valores v2)

6. DOCUMENTO DE ENTREGA E APRESENTAÇÃO GERENCIAL (formato da Fase 3: problema, arquitetura, passo a passo bronze,
   prata e ouro, tratamentos, dashboard e Genie, análises, recomendações e conclusão)
   Documento (PDF) ........... {BLOB}relatorio/Datathon_Fase5_Passos_Magicos.pdf
   Documento (DOCX) .......... {BLOB}relatorio/Datathon_Fase5_Passos_Magicos.docx

7. VÍDEO DEMONSTRATIVO (até 5 minutos, com pelo menos uma pessoa do grupo)
   [PENDENTE: colar aqui o link do vídeo depois de gravar]

OBSERVAÇÃO SOBRE O ACESSO
Os links do Databricks (itens 2, 3 e 4) abrem somente para quem tem login com acesso ao workspace (Databricks Free Edition,
que não oferece link público). Por isso há prints de cada página do dashboard e da Genie no GitHub (itens 3, 4 e 5), o
documento de entrega traz os resultados e o documento completo descreve cada etapa com imagens.
"""


CHECKLIST = """# Checklist da entrega

Esta pasta contém o que vai para o aplicativo da pós. O desenvolvimento (código, SQL, análises) está em `..\\1_DESENVOLVIMENTO`, que é o repositório do GitHub.

| Arquivo ou pasta | O que é |
|---|---|
| `01_ENTREGA_LINKS.txt` | O arquivo TXT com todos os links, que o enunciado pede |
| `02_DOCUMENTO_COMPLETO_DO_PROJETO.docx` e `.pdf` | Conceitos, passo a passo com imagens, resultados, entregáveis e todos os caminhos |
| `03_DOCUMENTO_DE_ENTREGA\\` | Documento de entrega no formato da Fase 3 (item 6 do enunciado), em DOCX e PDF, com os links do Databricks |
| `04_EVIDENCIAS\\` | Prints do dashboard, da Genie, do catálogo e do GitHub |
| `05_VIDEO\\` | Colocar aqui o vídeo (ou um arquivo com o link) |

## O que falta (depende do grupo)

- [ ] Gravar o vídeo de até 5 minutos, com pelo menos uma pessoa do grupo (roteiro em `05_VIDEO\\LEIA-ME_VIDEO.txt`).
- [ ] Colar o link do vídeo no item 7 de `01_ENTREGA_LINKS.txt`.
- [ ] Informar o prazo e conferir se ainda dá tempo.
- [ ] Enviar `01_ENTREGA_LINKS.txt` no aplicativo da pós.

## Já feito

- [x] Repositório público no GitHub com código, SQL, testes, documentação, evidências e documento de entrega.
- [x] Camada analítica no Databricks (esquema `workspace.passos_magicos`: tabela prata versão 2 e 9 views ouro, com descrições dos campos).
- [x] Dashboard AI/BI publicado (4 páginas, 3 filtros).
- [x] Genie configurada e validada (16 perguntas: 13 de 16 no primeiro teste e 16 de 16 nas execuções 2, 3 e 4).
- [x] Documento de entrega no formato da Fase 3, com o grupo na capa (DOCX e PDF).
- [x] Documento completo do projeto.

## Atenção

- Os links do Databricks só abrem para quem tem acesso ao workspace. Se a banca precisar abrir ao vivo, o dono do workspace deve compartilhar pelo botão Share de cada objeto; os prints cobrem o caso contrário.
- Antes de gravar o vídeo, abra o dashboard publicado e a Genie e confira que carregam.
"""

VIDEO = """VÍDEO DEMONSTRATIVO (até 5 minutos, com pelo menos uma pessoa do grupo)

Coloque nesta pasta o arquivo do vídeo, ou um arquivo de texto com o link, e cole o link no item 7 de ..\\01_ENTREGA_LINKS.txt.

O enunciado pede: demonstrar o dashboard, uma exploração no Genie e os principais insights.

Roteiro sugerido
  0:00 a 0:30  Quem somos, o caso Passos Mágicos e o que o painel responde.
  0:30 a 2:00  Dashboard: as 4 páginas; filtro de Ano em 2025; KPI de defasagem severa (7,2%) e o aviso de comparabilidade.
  2:00 a 3:30  Genie: perguntar "Quantos alunos estão com defasagem severa em cada fase em 2025?", aprofundar com uma segunda
               pergunta e formular a hipótese (a mudança de numeração das fases em 2025 explica parte do salto).
  3:30 a 4:30  Insights: IDA em queda nos mesmos alunos; engajamento (IEG) como alerta; regra de prioridade (157 + 103 alunos).
  4:30 a 5:00  Limitações e próximos passos.

Antes de gravar: conferir que o dashboard publicado e a Genie abrem e que o filtro de Ano responde.
"""


def main():
    ws = os.environ.get("DATABRICKS_WORKSPACE", "")
    org = os.environ.get("DATABRICKS_ORG", "")
    completo = bool(ws and org)
    if not completo:
        print("AVISO: DATABRICKS_WORKSPACE/DATABRICKS_ORG não definidas; o TXT sai com <WORKSPACE> e <ORG>.")
    for antiga in ("03_APRESENTACAO_GERENCIAL", "03_RELATORIO_GERENCIAL"):  # versões anteriores do item 6
        if (DEST / antiga).exists():
            shutil.rmtree(DEST / antiga)
    for sub in ("03_DOCUMENTO_DE_ENTREGA", "04_EVIDENCIAS", "05_VIDEO"):
        (DEST / sub).mkdir(parents=True, exist_ok=True)

    # documento de entrega com os links do Databricks (as variáveis de ambiente passam para o gerador)
    entrega = DEST / "03_DOCUMENTO_DE_ENTREGA" / "Datathon - Fase 5.docx"
    subprocess.run([sys.executable, str(RAIZ / "src" / "gerar_relatorio.py"), str(entrega)], check=True)
    subprocess.run(["powershell", "-NoProfile", "-File", str(RAIZ / "docs" / "exportar_documento.ps1"), "-Docx", str(entrega)], check=True)
    gerar_documento.normalizar_autor(str(entrega))
    for img in sorted((RAIZ / "evidencias").glob("*.jpg")):
        shutil.copy2(img, DEST / "04_EVIDENCIAS" / img.name)

    docx = DEST / "02_DOCUMENTO_COMPLETO_DO_PROJETO.docx"
    md = gerar_documento.FONTE.read_text(encoding="utf-8")
    gerar_documento.converter(md, str(docx), {"<WORKSPACE>": ws, "<ORG>": org} if completo else {})
    subprocess.run(["powershell", "-NoProfile", "-File", str(RAIZ / "docs" / "exportar_documento.ps1"), "-Docx", str(docx)], check=True)
    gerar_documento.normalizar_autor(str(docx))

    (DEST / "01_ENTREGA_LINKS.txt").write_text(links_txt(ws or "<WORKSPACE>", org or "<ORG>"), encoding="utf-8-sig")
    (DEST / "CHECKLIST_ENTREGA.md").write_text(CHECKLIST, encoding="utf-8")
    (DEST / "05_VIDEO" / "LEIA-ME_VIDEO.txt").write_text(VIDEO, encoding="utf-8-sig")
    print("Pasta de entrega montada em", DEST)


if __name__ == "__main__":
    main()
