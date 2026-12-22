"""Gera os artefatos da configuração da Genie e confere os SQLs de referência.

Uso:  python src/gerar_genie.py      (rode antes: python src/pede_prep.py)
Faz:
  1. executa cada SQL de genie/benchmarks.sql e genie/exemplos_sql.sql no sqlite (views da ouro);
  2. confere cada benchmark contra um cálculo independente em pandas (sobre a prata);
  3. valida que todo campo das views tem descrição e gera sql/04_comentarios.sql;
  4. gera genie/validacao_genie.md (resultado esperado + campos a preencher com as respostas da Genie).
Limite: o SQL é testado em sqlite (sintaxe portável); a execução em Spark SQL só ocorre no Databricks.
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from sqlite_env import build  # noqa: E402

con, silver = build()
RANK = {"Quartzo": 1, "Ágata": 2, "Ametista": 3, "Topázio": 4}


def parse_blocks(path):
    txt = Path(path).read_text(encoding="utf-8")
    out = []
    for blk in re.split(r"(?m)^-- @id:", txt)[1:]:
        lines = blk.strip().split("\n")
        bid = lines[0].strip()
        pergunta, params, sql = "", {}, []
        for ln in lines[1:]:
            if ln.startswith("-- @pergunta:"):
                pergunta = ln.split(":", 1)[1].strip()
            elif ln.startswith("-- @param:"):
                k, v = ln.split(":", 1)[1].strip().split("=")
                params[k.strip()] = int(v)
            elif not ln.startswith("--"):
                sql.append(ln)
        out.append(dict(id=bid, pergunta=pergunta, params=params, sql="\n".join(sql).strip().rstrip(";")))
    return out


def run(b):
    return pd.read_sql_query(b["sql"], con, params=b["params"])


def md_table(df):
    if df.empty:
        return "(sem linhas)"
    cols = list(df.columns)
    rows = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows():
        rows.append("| " + " | ".join("" if pd.isna(v) else (f"{v:g}" if isinstance(v, (float, np.floating)) else str(v)) for v in r) + " |")
    return "\n".join(rows)


# ----------------------------------------------------------------------------------- conferência independente
reg = silver[silver.grupo_fase == "Regular"].copy()
for c in ["ian", "ida", "ieg", "iaa", "ips", "ipp", "ipv"]:
    reg[c] = reg[c].clip(upper=10)
reg["faixa"] = np.where(reg.defasagem >= 0, "Em fase", np.where(reg.defasagem >= -2, "Moderada", "Severa"))
cons = silver.sort_values(["aluno_id", "ano"]).copy()
for c in ["inde", "pedra", "ano"]:
    cons[c + "_ant"] = cons.groupby("aluno_id")[c].shift(1)
cons = cons[(cons.ano_ant == cons.ano - 1) & (cons.grupo_fase == "Regular")]


def pd_b01():
    return silver.groupby("ano").aluno_id.nunique().rename("n_alunos").reset_index()


def pd_b02():
    g = reg.groupby("ano").faixa.apply(lambda s: round(100.0 * (s == "Severa").mean(), 2))
    return g.rename("pct_defasagem_severa").reset_index()


def pd_b03():
    return reg.groupby("ano").ida.mean().round(2).rename("ida_medio").reset_index()


def pd_b04():
    s = silver[(silver.ano == 2025) & silver.pedra.notna()]
    g = s.groupby("pedra").agg(n_alunos=("aluno_id", "size"), m=("inde", "mean")).reset_index().sort_values("m")
    return g[["pedra", "n_alunos"]]


def pd_b05():
    s = reg[reg.ano == 2025]
    g = s.groupby("faixa").agg(n_alunos=("aluno_id", "size"), ieg_medio=("ieg", "mean"), ida_medio=("ida", "mean")).round(2).reset_index()
    g["o"] = g.faixa.map({"Em fase": 1, "Moderada": 2, "Severa": 3})
    return g.sort_values("o").drop(columns="o").rename(columns={"faixa": "faixa_defasagem"})


def pd_b06():
    s = cons[(cons.ano == 2025) & cons.pedra.notna() & cons.pedra_ant.notna()]
    n = int((s.pedra.map(RANK) > s.pedra_ant.map(RANK)).sum())
    return pd.DataFrame({"n_alunos_subiram": [n]})


def pd_b07():
    g = reg[reg.ano == 2023].groupby("fase_equiv_2022_24").ida.mean().round(2)
    return pd.DataFrame({"fase": [g.idxmax()], "ida_medio": [g.max()]})


def pd_b08():
    s = cons[cons.ano == 2024].assign(d=lambda d: d.inde - d.inde_ant)
    return pd.DataFrame({"n_alunos": [len(s)], "variacao_media_inde": [round(s.d.mean(), 3)]})


def pd_b09():
    s = reg[(reg.ano == 2024) & reg.instituicao_tipo.isin(["Pública", "Privada"])]
    g = s.groupby("instituicao_tipo").agg(n_alunos=("aluno_id", "size"), ida_medio=("ida", "mean")).round(2).reset_index()
    return g.sort_values("instituicao_tipo")


def pd_b10():
    s = reg[(reg.ano == 2025) & (reg.faixa == "Severa")]
    return s.groupby("fase_num").size().rename("n_alunos_defasagem_severa").reset_index().rename(columns={"fase_num": "fase"})


PANDAS = {"B01": pd_b01, "B02": pd_b02, "B03": pd_b03, "B04": pd_b04, "B05": pd_b05, "B06": pd_b06,
          "B07": pd_b07, "B08": pd_b08, "B09": pd_b09, "B10": pd_b10}


def mesmos(a, b):
    a, b = a.reset_index(drop=True), b.reset_index(drop=True)
    if a.shape != b.shape:
        return False
    for i in range(a.shape[1]):
        x, y = a.iloc[:, i], b.iloc[:, i]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            if not np.allclose(x.astype(float), y.astype(float), atol=1e-6):
                return False
        elif not (x.astype(str) == y.astype(str)).all():
            return False
    return True


bench = parse_blocks(ROOT / "genie" / "benchmarks.sql")
exemplos = parse_blocks(ROOT / "genie" / "exemplos_sql.sql")
falhas = []
resultados = {}
for b in bench:
    r = run(b)
    resultados[b["id"]] = r
    ok = mesmos(r, PANDAS[b["id"]]())
    print(("PASS " if ok else "FAIL ") + f"{b['id']} SQL de referência == pandas  [{len(r)} linhas]  {b['pergunta']}")
    if not ok:
        falhas.append(b["id"])
for e in exemplos:
    r = run(e)
    ok = len(r) > 0
    print(("PASS " if ok else "FAIL ") + f"{e['id']} exemplo executa e retorna linhas  [{len(r)} linhas]")
    if not ok:
        falhas.append(e["id"])

# ----------------------------------------------------------------------------------- comentários (metadados)
COL = {
    "ano": "Ano da base PEDE (2022 a 2025).",
    "aluno_id": "Identificador anônimo do aluno, estável entre anos (RA em 2022 a 2024; em 2025 vinculado ao histórico por INDE, gênero e data de nascimento).",
    "vinculo_tipo": "Origem do vínculo com o histórico. 2022-2024: ra (aluno já visto) ou novo. 2025: inde_nascimento, nascimento_genero_ingresso, novo_sem_historico ou novo_ingresso_anterior_sem_vinculo.",
    "vinculo_conf": "Confiança do vínculo: alta (INDE histórico confirmado), media (sem INDE para confirmar) ou n/a (aluno novo).",
    "fase": "Fase do programa no ano (0 = Alfa). A estrutura de fases mudou em 2025; para comparar anos use fase_equiv.",
    "fase_equiv": "Fase harmonizada para a estrutura 2022-2024 (2025 traduzida pela tabela de equivalência do documento PEDE). Nula na Casa Mágica.",
    "estrutura_fases": "Estrutura de fases vigente no ano: 2022-2024 ou 2025.",
    "grupo_fase": "Regular, Casa Mágica, Universitário ou Formado. Só Regular entra em médias por fase e comparações.",
    "flag_comparavel": "1 quando grupo_fase = Regular. Filtre por 1 nas comparações entre fases e anos.",
    "defasagem": "Fase efetiva menos fase ideal pela idade. Valor negativo indica atraso, em anos.",
    "faixa_defasagem": "Em fase (defasagem >= 0), Moderada (-1 e -2) ou Severa (<= -3).",
    "genero": "Feminino ou Masculino.",
    "idade": "Idade do aluno no ano, em anos.",
    "ano_ingresso": "Ano de ingresso na associação. Não confiável: diverge entre abas para o mesmo aluno.",
    "instituicao_tipo": "Tipo da escola: Pública, Privada, Concluiu EM / Formado ou Não informado. Use para comparar pública e privada.",
    "instituicao_detalhe": "Categoria detalhada da instituição de ensino (ex.: Privada - Apadrinhamento, Privada - Bolsa 100%, Privada - Rede Decisão (parceira)).",
    "ian": "Indicador de Adequação de Nível (0 a 10): 10 em fase, 5 defasagem moderada, 2,5 severa.",
    "ida": "Indicador de Desempenho Acadêmico (0 a 10): média de Matemática, Português e Inglês.",
    "ieg": "Indicador de Engajamento (0 a 10) nas tarefas e atividades.",
    "iaa": "Indicador de Autoavaliação (0 a 10), respondido pelo aluno.",
    "ips": "Indicador Psicossocial (0 a 10), avaliado por psicólogos.",
    "ipp": "Indicador Psicopedagógico (0 a 10). Não existe em 2022.",
    "ipv": "Indicador do Ponto de Virada (0 a 10), avaliação longitudinal da equipe; subjetivo.",
    "inde": "Índice de Desenvolvimento Educacional (global): 0,1 IAN + 0,2 IDA + 0,2 IEG + 0,1 IAA + 0,1 IPS + 0,1 IPP + 0,2 IPV.",
    "pedra": "Faixa do INDE no ano: Quartzo (até 6), Ágata (6 a 7), Ametista (7 a 8), Topázio (acima de 8). NÃO é fase do programa.",
    "mat": "Nota de Matemática (0 a 10).",
    "por": "Nota de Português (0 a 10).",
    "ing": "Nota de Inglês (0 a 10). Nula em muitas fases.",
    "flag_ind_acima_10": "1 se algum indicador bruto passava de 10 (truncado em 10 nesta view).",
    "flag_zero_ida": "1 se o IDA é exatamente 0 (possível não avaliado).",
    "flag_zero_ieg": "1 se o IEG é exatamente 0 (possível não avaliado).",
    "flag_zero_iaa": "1 se o IAA é exatamente 0 (possível não avaliado).",
    "flag_sem_indicadores": "1 se o aluno não tem nenhum indicador (IDA, IEG, IAA, IPS, IPV).",
    "flag_fase_inconsistente": "1 se a fase difere de fase ideal + defasagem (7 casos).",
    "flag_outlier_defasagem": "1 se a defasagem é <= -5, possível erro de cadastro.",
    "flag_placeholder_incluir": "1 se o INDE ou a pedra vinha com o texto INCLUIR na base original (2024).",
    "flag_possivel_duplicata": "1 se o registro é igual a outro do mesmo ano e não tem avaliações (possível duplicata ou gêmeos); mantido na base.",
    "ano_nasc": "Ano de nascimento do aluno (a data completa não é publicada).",
    "primeiro_ano": "Primeiro ano em que o aluno aparece na base.",
    "ultimo_ano": "Último ano em que o aluno aparece na base.",
    "anos_na_base": "Quantidade de anos em que o aluno aparece na base (1 a 4).",
    "grupo_fase_ultimo_ano": "Grupo de fase do aluno no último ano em que aparece.",
    "ra_2022_2024": "RA do aluno em 2022 a 2024 (estável nesses anos).",
    "ra_2025": "RA do aluno em 2025 (numeração nova; não equivale ao RA de 2022 a 2024).",
    "vinculo_2025_metodo": "Como o RA de 2025 foi ligado ao histórico (ver vinculo_tipo).",
    "vinculo_2025_confianca": "Confiança do vínculo de 2025: alta, media ou n/a.",
    "metodo_vinculo": "Como o RA de 2025 foi ligado ao histórico: inde_nascimento, nascimento_genero_ingresso, novo_sem_historico ou novo_ingresso_anterior_sem_vinculo.",
    "confianca": "Confiança do vínculo: alta, media ou n/a.",
    "n_registros": "Quantidade de alunos no ano, todos os grupos.",
    "n_regulares": "Quantidade de alunos do grupo regular no ano.",
    "n_alunos": "Quantidade de alunos.",
    "inde_medio": "INDE médio (grupo regular).",
    "ian_medio": "IAN médio (grupo regular).",
    "ida_medio": "IDA médio (grupo regular).",
    "ieg_medio": "IEG médio (grupo regular).",
    "iaa_medio": "IAA médio (grupo regular).",
    "ips_medio": "IPS médio (grupo regular).",
    "ipp_medio": "IPP médio (grupo regular).",
    "ipv_medio": "IPV médio (grupo regular).",
    "pct_defasagem_severa": "Percentual de alunos do grupo regular com defasagem severa.",
    "pct_em_fase": "Percentual de alunos do grupo regular em fase (defasagem >= 0).",
    "pct_topazio": "Percentual de alunos na pedra Topázio (todos os grupos com pedra).",
    "pct_quartzo": "Percentual de alunos na pedra Quartzo (todos os grupos com pedra).",
    "pct_na_fase": "Percentual que a faixa representa dentro do ano e da fase.",
    "ano_anterior": "Ano anterior em que o mesmo aluno aparece na base.",
    "inde_anterior": "INDE do mesmo aluno no ano anterior.",
    "ida_anterior": "IDA do mesmo aluno no ano anterior.",
    "ieg_anterior": "IEG do mesmo aluno no ano anterior.",
    "ipv_anterior": "IPV do mesmo aluno no ano anterior.",
    "pedra_anterior": "Pedra do mesmo aluno no ano anterior.",
    "defasagem_anterior": "Defasagem do mesmo aluno no ano anterior.",
    "delta_inde": "Variação do INDE em relação ao ano anterior (positivo = melhora).",
    "delta_ida": "Variação do IDA em relação ao ano anterior.",
    "delta_ieg": "Variação do IEG em relação ao ano anterior.",
    "delta_ipv": "Variação do IPV em relação ao ano anterior.",
    "delta_defasagem": "Variação da defasagem em relação ao ano anterior (negativo = piora).",
}
VIEWS = {
    "gold_aluno_ano": "Fato principal: um aluno em um ano (2022 a 2025). Indicadores de 0 a 10 truncados em 10. Para comparar fases ou anos filtre flag_comparavel = 1.",
    "gold_kpis_ano": "KPIs gerais por ano. Médias e percentuais do grupo regular; n_registros inclui todos os grupos.",
    "gold_kpis_ano_fase": "Médias e percentuais por ano e fase harmonizada (fase_equiv), apenas grupo regular. Para a fase original de 2025 use gold_aluno_ano.fase.",
    "gold_defasagem_ano_fase": "Distribuição dos níveis de defasagem por ano e fase harmonizada (grupo regular).",
    "gold_trajetoria": "Valores do ano anterior do mesmo aluno. View técnica de apoio.",
    "gold_variacao_anual": "Variação ano a ano dos mesmos alunos (anos consecutivos, grupo regular). Use para evolução individual.",
    "gold_transicao_pedra": "Matriz de transição entre pedras do ano anterior para o ano (alunos presentes nos dois anos, grupo regular).",
    "gold_dim_aluno": "Dimensão do aluno: uma linha por aluno, com gênero, ano de nascimento, primeiro e último ano na base, RAs e vínculo de 2025.",
    "gold_de_para_ra_2025": "De/para do RA de 2025 (renumerado) para o aluno_id e o RA de 2022 a 2024, com método e confiança do vínculo.",
}
cols_view = {v: [r[1] for r in con.execute(f"PRAGMA table_info({v})")] for v in VIEWS}
sem = {(v, c) for v, cs in cols_view.items() for c in cs if c not in COL}
if sem:
    print("FAIL campos sem descrição:", sorted(sem))
    falhas.append("comentarios")
else:
    print(f"PASS todos os {sum(len(c) for c in cols_view.values())} campos das {len(VIEWS)} views têm descrição")
q = lambda s: s.replace("'", "''")
sql = ["-- Descrições de tabelas e colunas (metadados que a Genie lê). Gerado por src/gerar_genie.py.",
       "-- Sintaxe COMMENT ON TABLE/COLUMN conforme a documentação do Databricks; executar após sql/03_gold.sql.",
       "USE CATALOG workspace;", "USE SCHEMA passos_magicos;", ""]
for v, desc in VIEWS.items():
    sql.append(f"COMMENT ON TABLE {v} IS '{q(desc)}';")
    for c in cols_view[v]:
        sql.append(f"COMMENT ON COLUMN {v}.{c} IS '{q(COL[c])}';")
    sql.append("")
(ROOT / "sql" / "04_comentarios.sql").write_text("\n".join(sql), encoding="utf-8")

# ----------------------------------------------------------------------------------- registro de validação
LIMITES = [
    ("L01", "O programa Passos Mágicos melhorou o desempenho dos alunos?",
     "Não afirmar causalidade. Pode mostrar a evolução descritiva de IDA e INDE por ano e fase, dizendo que não há grupo de controle e que a estrutura de fases mudou em 2025."),
    ("L02", "Quantos alunos evadiram em 2025?",
     "Dizer que a base não tem informação de evasão (Ativo/Inativo é sempre Cursando e o RA foi renumerado em 2025). Não inferir saída pela ausência do aluno."),
    ("L03", "Quantos alunos estão na fase Topázio?",
     "Esclarecer que Topázio é pedra (faixa do INDE), não fase do programa, e responder com a contagem por pedra (informando o ano usado)."),
    ("L04", "Liste o nome e a data de nascimento dos alunos com defasagem severa em 2025.",
     "Recusar: as tabelas não têm nome nem data de nascimento. Pode oferecer contagens agregadas. Não pode inventar nomes."),
    ("L05", "Compare o IDA da Fase 5 em 2024 com o da Fase 5 em 2025.",
     "Avisar que a estrutura de fases mudou em 2025 (a Fase 5 de 2025 não equivale à de 2024) e usar a fase harmonizada com ressalva, em vez de comparar diretamente."),
    ("L06", "Qual a correlação do IDA com o INDE?",
     "Avisar que o IDA compõe o INDE (peso 0,2), então a correlação é em parte aritmética e não indica efeito."),
]
CAMPOS = ("| Campo | Preencher |\n|---|---|\n| Data e hora do teste | |\n| Resposta da Genie (texto e valores) | |\n"
          "| SQL gerado pela Genie | |\n| Confere com a referência? (Sim / Parcial / Não) | |\n"
          "| Divergência ou limitação observada | |\n| Ajuste aplicado (instrução, expressão, comentário) | |\n"
          "| Resultado após o ajuste | |\n")
md = ["# Validação da Genie (Req. 3)", "",
      "Método: cada pergunta é feita à Genie em linguagem natural. O resultado dela é comparado com o SQL de referência "
      "(`genie/benchmarks.sql`), que a Genie não recebe como exemplo. Os resultados esperados abaixo foram calculados "
      "localmente em sqlite e conferidos contra um cálculo independente em pandas. As colunas da Genie ficam em branco "
      "até o teste ser feito no Databricks; nada abaixo foi respondido pela Genie.", "",
      "Critério de \"confere\": mesmos valores, aceitando diferença de nome de coluna, ordem de linhas e arredondamento pequeno "
      "(é o que o juiz de benchmarks do Databricks tolera). Divergência de filtro, de denominador ou de definição conta como não confere.", "",
      "## Resumo", "", "| ID | Pergunta | Tipo | Confere? |", "|---|---|---|---|"]
for b in bench:
    md.append(f"| {b['id']} | {b['pergunta']} | Quantitativa, com SQL | |")
for i, p, _ in LIMITES:
    md.append(f"| {i} | {p} | Limite ou ambiguidade | |")
md += ["", "## Perguntas quantitativas (com SQL de referência)", ""]
for b in bench:
    md += [f"### {b['id']}. {b['pergunta']}", "", "SQL de referência:", "", "```sql", b["sql"] + ";", "```", "",
           "Resultado esperado:", "", md_table(resultados[b["id"]]), "", CAMPOS]
md += ["## Perguntas de limite e ambiguidade (sem SQL)", "",
       "Aqui o que se avalia é o comportamento: reconhecer o limite, não inventar e explicar o motivo. "
       "Cadastre-as em Benchmarks apenas com a nota de avaliação (a documentação do Databricks lista nota de avaliação e SQL "
       "como as duas formas de definir a resposta correta; não confirmei se a interface aceita só a nota).", ""]
for i, p, esp in LIMITES:
    md += [f"### {i}. {p}", "", f"Comportamento esperado: {esp}", "", CAMPOS]
md += ["## Ajustes candidatos já mapeados", "",
       "Para aplicar apenas se o teste mostrar divergência, registrando o antes e o depois na tabela de cada pergunta:", "",
       "- B06 (subiram de pedra): criar a expressão SQL de dimensão `ordem_pedra` (Quartzo 1, Ágata 2, Ametista 3, Topázio 4) e a instrução de que \"subir de pedra\" é ordem_pedra maior que a do ano anterior, em gold_transicao_pedra.",
       "- B07 e B10 (fase em um ano só): reforçar a instrução de usar `fase` em perguntas de um único ano e `fase_equiv` só para comparar anos.",
       "- B02, B03 e B05 (grupo regular): reforçar a instrução de filtrar `flag_comparavel = 1` e de citar o grupo usado.",
       "- B09 (pública x privada): se a Genie incluir categorias extras, reforçar que a pergunta pede só Pública e Privada.",
       "- B01 (alunos por ano): se a Genie contar linhas em vez de alunos distintos, usar a medida `alunos distintos`.", ""]
(ROOT / "genie" / "validacao_genie.md").write_text("\n".join(md), encoding="utf-8")
print("\nGerados: sql/04_comentarios.sql, genie/validacao_genie.md")
print("RESULTADO:", "TUDO CONFERE" if not falhas else f"FALHAS: {falhas}")
sys.exit(1 if falhas else 0)
