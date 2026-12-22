"""Preparação da base PEDE (Passos Mágicos) -> camada prata.

Uso:  python src/pede_prep.py
Entrada: data/raw/BASE DE DADOS PEDE - DATATHON.xlsx
Saídas (data/derived/): silver_aluno_ano.csv (1 linha por aluno-ano), de_para_ra_2025.csv, dq_checks.csv

Decisões validadas (ver docs/decisoes_tecnicas.md):
  D2 chave do aluno: RA em 2022-2024; 2025 ligado ao histórico (RA foi renumerado em 2025) por INDE histórico
     com tolerância, gênero e data de nascimento (aceitando dia e mês trocados); sem INDE histórico, por data de
     nascimento completa + gênero + ano de ingresso, só com candidato único (revisão v2, com as melhorias do grupo)
  D3 pedra: cortes observados no dado (<=6 Quartzo, <=7 Ágata, <=8 Ametista, >8 Topázio)
  D4 'INCLUIR' vira nulo; valores >10 e zeros são preservados e sinalizados (truncamento só na camada ouro)
  D5 Casa Mágica / Universitário / Formado ficam em `grupo_fase` para serem excluídos das comparações
  D6 colunas pessoais (nome, data de nascimento, escola, avaliadores) não vão para a camada prata;
     a data de nascimento é usada apenas em memória, para o vínculo de 2025
  D8 registros duplicados no mesmo ano (todos os campos iguais, exceto RA, fase, turma e nome, com avaliações
     preenchidas) são removidos; duplicatas sem nenhuma avaliação ficam apenas sinalizadas
"""
import re
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "BASE DE DADOS PEDE - DATATHON.xlsx"
OUT = ROOT / "data" / "derived"

ANOS = [2022, 2023, 2024, 2025]
IND = ["ian", "ida", "ieg", "iaa", "ips", "ipp", "ipv"]
PEDRAS = ["Quartzo", "Ágata", "Ametista", "Topázio"]

_base = dict(ra="RA", fase="Fase", turma="Turma", data_nasc="Data de Nasc", idade="Idade", genero="Gênero",
             ano_ingresso="Ano ingresso", inst="Instituição de ensino", ian="IAN", ida="IDA", ieg="IEG",
             iaa="IAA", ips="IPS", ipp="IPP", ipv="IPV", mat="Mat", por="Por", ing="Ing",
             fase_ideal="Fase Ideal", defasagem="Defasagem")
COLS = {
    2022: dict(ra="RA", fase="Fase", turma="Turma", ano_nasc="Ano nasc", idade="Idade 22", genero="Gênero",
               ano_ingresso="Ano ingresso", inst="Instituição de ensino", pedra="Pedra 22", inde="INDE 22",
               ian="IAN", ida="IDA", ieg="IEG", iaa="IAA", ips="IPS", ipv="IPV", mat="Matem", por="Portug",
               ing="Inglês", fase_ideal="Fase ideal", defasagem="Defas"),
    2023: {**_base, "pedra": "Pedra 2023", "inde": "INDE 2023"},
    2024: {**_base, "pedra": "Pedra 2024", "inde": "INDE 2024"},
    2025: {**_base, "pedra": "Pedra 2025", "inde": "INDE 2025"},
}
# colunas de histórico presentes em cada aba (ano_historico -> coluna)
HIST_INDE = {2023: {22: "INDE 22"}, 2024: {22: "INDE 22", 23: "INDE 23"},
             2025: {22: "INDE 22", 23: "INDE 23", 24: "INDE 24"}}
HIST_PEDRA = {2025: {22: "Pedra 22", 23: "Pedra 23", 24: "Pedra 24"}}

# Tabela de equivalência 2024 -> 2025 (documento "PEDE Pontos importantes 2025"), lida no sentido 2025 -> estrutura 2022-24
EQ_2025_PARA_2024 = {0: 0, 1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 5, 8: 6, 9: 6, 10: 7}


def num(s):
    return pd.to_numeric(s, errors="coerce")


def parse_fase(v):
    """'ALFA'->0 ; 'FASE 2'->2 ; '4M'->4 ; '11A'->11 ; 7->7."""
    t = str(v).strip().upper()
    if t.startswith("ALFA"):
        return 0
    m = re.search(r"\d+", t)
    return int(m.group()) if m else np.nan


def norm_pedra(v):
    if pd.isna(v):
        return np.nan
    v = {"Agata": "Ágata"}.get(str(v).strip(), str(v).strip())
    return v if v in PEDRAS else np.nan


def pedra_por_corte(x):
    if pd.isna(x):
        return np.nan
    return "Quartzo" if x <= 6 else "Ágata" if x <= 7 else "Ametista" if x <= 8 else "Topázio"


def inst_tipo(v):
    if pd.isna(v):
        return "Não informado"
    t = str(v).lower()
    if "concluiu" in t or "formad" in t:
        return "Concluiu EM / Formado"
    if "nenhuma" in t:
        return "Não informado"
    if "privada" in t or "decisão" in t or "jp ii" in t:  # 'Rede Decisão' e 'Escola JP II' (2022): inferido pelo nome
        return "Privada"
    if "pública" in t or "publica" in t:
        return "Pública"
    return "Não informado"


INST_DETALHE = {
    "escola pública": "Pública", "pública": "Pública",
    "rede decisão": "Privada - Rede Decisão (parceira)",
    "escola jp ii": "Privada - Escola JP II (inferido pelo nome)",
    "privada": "Privada",
    "privada *parcerias com bolsa 100%": "Privada - Bolsa 100%",
    "privada - pagamento por *empresa parceira": "Privada - Empresa parceira",
    "privada - programa de apadrinhamento": "Privada - Apadrinhamento",
    "concluiu o 3º em": "Concluiu o 3º EM",
    "bolsista universitário *formado (a)": "Bolsista universitário / Formado",
    "nenhuma das opções acima": "Nenhuma das opções",
}


def inst_detalhe(v):
    """Categoria detalhada da instituição de ensino (mapeamento do grupo, completado para todos os valores brutos)."""
    if pd.isna(v):
        return "Não informado"
    return INST_DETALHE.get(str(v).strip().lower(), "Não informado")


def parse_nasc(v):
    """Data de nascimento completa. Em 2023 parte vem como texto m/d/Y e parte como data do Excel."""
    if isinstance(v, str):
        return pd.to_datetime(v.strip(), format="%m/%d/%Y", errors="coerce")
    return pd.to_datetime(v, errors="coerce")


def mesma_data(a, b):
    """Datas iguais ou com dia e mês trocados (erro comum de conversão do Excel)."""
    if pd.isna(a) or pd.isna(b):
        return False
    if a == b:
        return True
    try:
        return a.day <= 12 and b == pd.Timestamp(year=a.year, month=a.day, day=a.month)
    except ValueError:
        return False


def idade_2023(v):
    """Em 2023 a idade veio como data do Excel (1900-01-N); N é a idade."""
    if isinstance(v, (int, float)) and not pd.isna(v):
        return int(v)
    try:
        ts = pd.Timestamp(v)
        return ts.day if ts.year == 1900 else np.nan
    except Exception:
        return np.nan


def grupo_fase(ano, fase_raw, fase_num, turma):
    if ano == 2025:
        return "Casa Mágica" if str(turma).strip().startswith("11") else "Regular"
    if ano == 2024:
        if str(fase_raw).strip().upper() == "7E":  # equivalência do documento: Fase 7 (Turma 7E) -> Casa Mágica
            return "Casa Mágica"
        return "Universitário" if fase_num == 8 else "Formado" if fase_num == 9 else "Regular"
    if ano == 2023:
        return "Universitário" if fase_num == 8 else "Regular"
    return "Regular"


def load_year(ano, df):
    c = COLS[ano]

    def g(k):
        return df[c[k]] if k in c and c[k] in df.columns else pd.Series(np.nan, index=df.index)

    o = pd.DataFrame(index=df.index)
    o["ano"] = ano
    o["ra_origem"] = g("ra").astype(str)
    o["fase_raw"] = g("fase").astype(str)
    o["turma"] = g("turma").astype(str)
    o["fase_num"] = g("fase").map(parse_fase)
    o["fase_ideal_num"] = g("fase_ideal").map(parse_fase)
    o["grupo_fase"] = [grupo_fase(ano, a, b, t) for a, b, t in zip(o.fase_raw, o.fase_num, o.turma)]
    eq = o.fase_num if ano <= 2024 else o.fase_num.map(EQ_2025_PARA_2024)
    o["fase_equiv_2022_24"] = eq.where(o.grupo_fase != "Casa Mágica")
    o["estrutura_fases"] = "2022-2024" if ano <= 2024 else "2025"
    o["genero"] = g("genero").map({"Menina": "Feminino", "Menino": "Masculino", "Feminino": "Feminino", "Masculino": "Masculino"})
    if ano == 2022:
        o["idade"] = num(g("idade"))
        o["ano_nasc"] = num(g("ano_nasc"))
        o["nasc"] = pd.NaT  # 2022 só tem o ano de nascimento
    else:
        o["idade"] = g("idade").map(idade_2023) if ano == 2023 else num(g("idade"))
        o["ano_nasc"] = pd.to_datetime(g("data_nasc"), errors="coerce").dt.year
        o["nasc"] = g("data_nasc").map(parse_nasc)  # uso interno (vínculo); não vai para a prata
    o["ano_ingresso"] = num(g("ano_ingresso"))
    o["instituicao_tipo"] = g("inst").map(inst_tipo)
    o["instituicao_detalhe"] = g("inst").map(inst_detalhe)
    # campos que só existem em 2022 (ponto de virada e indicação explícitos, recomendação da psicologia)
    o["atingiu_pv"] = df["Atingiu PV"].where(df["Atingiu PV"].notna()) if ano == 2022 else np.nan
    o["indicado"] = df["Indicado"].where(df["Indicado"].notna()) if ano == 2022 else np.nan
    o["rec_psicologia"] = df["Rec Psicologia"].where(df["Rec Psicologia"].notna()) if ano == 2022 else np.nan
    for k in IND + ["mat", "por", "ing"]:
        o[k] = num(g(k))
    inde_raw = g("inde")
    o["inde"] = num(inde_raw)
    pedra_raw = g("pedra")
    o["flag_placeholder_incluir"] = (inde_raw.astype(str).str.upper().eq("INCLUIR") |
                                     pedra_raw.astype(str).str.upper().eq("INCLUIR")).astype(int)
    o["pedra"] = pedra_raw.map(norm_pedra)
    o["defasagem"] = num(g("defasagem"))
    d = o["defasagem"]
    o["faixa_defasagem"] = np.where(d >= 0, "Em fase", np.where(d >= -2, "Moderada", "Severa"))
    # INDE recalculado (fórmula fases 0-10, documento PEDE) apenas para o grupo regular com todos os componentes
    comp = o[["ian", "ida", "ieg", "iaa", "ips", "ipp", "ipv"]]
    calc = .1 * o.ian + .2 * o.ida + .2 * o.ieg + .1 * o.iaa + .1 * o.ips + .1 * o.ipp + .2 * o.ipv
    o["inde_calculado"] = calc.where(comp.notna().all(axis=1) & (o.grupo_fase == "Regular"))
    o["inde_dif"] = (o.inde_calculado - o.inde).abs()
    # sinalizadores de qualidade
    o["flag_ind_acima_10"] = (o[IND] > 10).any(axis=1).astype(int)
    for k in ["ida", "ieg", "iaa"]:
        o[f"flag_zero_{k}"] = (o[k] == 0).astype(int)
    o["flag_sem_indicadores"] = o[["ida", "ieg", "iaa", "ips", "ipv"]].isna().all(axis=1).astype(int)
    o["flag_fase_inconsistente"] = ((o.fase_num != o.fase_ideal_num + o.defasagem) & (o.grupo_fase != "Casa Mágica")).astype(int)
    o["flag_outlier_defasagem"] = (o.defasagem <= -5).astype(int)
    o["flag_pedra_diverge_corte"] = (o.pedra.notna() & o.inde.notna() & (o.pedra != o.inde.map(pedra_por_corte))).astype(int)
    return o


TOL_INDE = 1e-3  # o INDE histórico vem com 3 a 9 casas, conforme a aba; igualdade exata após arredondar falha na fronteira


def link_ids(parts, raws):
    """Atribui aluno_id.

    2022-2024: o RA é estável (validado pelo INDE histórico): aluno_id = 'A' + número do RA.
    2025: o RA foi renumerado. Cada aluno de 2025 é ligado a um aluno anterior por:
      1) INDE histórico (INDE 22/23/24 informados na aba 2025) igual ao INDE do ano, com tolerância de 0,001,
         mesmo gênero e nenhum INDE conflitante; empates são desfeitos pela data de nascimento (aceitando dia e
         mês trocados) e depois pelo ano de ingresso;
      2) sem INDE histórico e com ingresso antes de 2025: data de nascimento completa (ou com dia e mês trocados),
         gênero e ano de ingresso iguais, apenas se houver um único candidato;
      3) um aluno anterior não pode ser ligado a dois alunos de 2025 (os dois ficam como 'ambiguo').
    Quem não é ligado recebe aluno_id novo ('N25-' + número do RA de 2025).
    """
    seen = set()
    for ano in (2022, 2023, 2024):
        p = parts[ano]
        num_ra = p.ra_origem.str.extract(r"(\d+)")[0].str.zfill(5)
        p["aluno_id"] = "A" + num_ra
        p["vinculo_tipo"] = np.where(p.aluno_id.isin(seen), "ra", "novo")
        p["vinculo_conf"] = np.where(p.aluno_id.isin(seen), "alta", "n/a")
        seen |= set(p.aluno_id)

    # perfil do aluno anterior (2022-2024)
    leg = pd.concat([parts[a][["aluno_id", "ano", "genero", "nasc", "ano_nasc", "ano_ingresso", "inde"]] for a in (2022, 2023, 2024)])
    perfil = {}
    for aid, g in leg.sort_values("ano").groupby("aluno_id"):
        perfil[aid] = dict(genero=g.genero.dropna().iloc[-1] if g.genero.notna().any() else None,
                           nascs=[d for d in g.nasc.dropna().unique()],
                           ingressos=set(g.ano_ingresso.dropna().astype(int)),
                           inde={int(a): v for a, v in zip(g.ano, g.inde) if pd.notna(v)})

    p25, r25 = parts[2025], raws[2025]
    hist = pd.DataFrame({f"inde{y}": num(r25[col]) for y, col in HIST_INDE[2025].items()}, index=r25.index)
    escolha, metodo, conf = {}, {}, {}
    for i in p25.index:
        gen, nasc, ing = p25.at[i, "genero"], p25.at[i, "nasc"], p25.at[i, "ano_ingresso"]
        h = {2000 + y: hist.at[i, f"inde{y}"] for y in (22, 23, 24) if pd.notna(hist.at[i, f"inde{y}"])}
        if h:  # rota 1: INDE histórico
            cand = []
            for aid, pf in perfil.items():
                if pf["genero"] != gen:
                    continue
                comuns = [a for a in h if a in pf["inde"]]
                if not comuns:
                    continue
                if all(abs(h[a] - pf["inde"][a]) < TOL_INDE for a in comuns):
                    cand.append(aid)
            if len(cand) > 1:
                c2 = [a for a in cand if any(mesma_data(nasc, d) for d in perfil[a]["nascs"])]
                cand = c2 if c2 else cand
            if len(cand) > 1 and pd.notna(ing):
                c3 = [a for a in cand if int(ing) in perfil[a]["ingressos"]]
                cand = c3 if c3 else cand
            if len(cand) == 1:
                a = cand[0]
                nas = perfil[a]["nascs"]
                escolha[i] = a
                if any(mesma_data(nasc, d) for d in nas):
                    metodo[i], conf[i] = "inde_nascimento", "alta"
                elif not nas:
                    metodo[i], conf[i] = "inde", "alta"  # ano anterior sem data completa (só 2022)
                else:
                    metodo[i], conf[i] = "inde_nascimento_divergente", "media"
            else:
                metodo[i] = "ambiguo" if cand else "novo_sem_match"
        elif pd.notna(ing) and int(ing) < 2025 and pd.notna(nasc):  # rota 2: sem INDE histórico
            cand = [aid for aid, pf in perfil.items() if pf["genero"] == gen and int(ing) in pf["ingressos"]
                    and any(mesma_data(nasc, d) for d in pf["nascs"])]
            if len(cand) == 1:
                escolha[i], metodo[i], conf[i] = cand[0], "nascimento_genero_ingresso", "media"
            else:
                metodo[i] = "ambiguo" if cand else "novo_ingresso_anterior_sem_vinculo"
        else:
            metodo[i] = "novo_sem_historico" if pd.isna(ing) or int(ing) >= 2025 else "novo_ingresso_anterior_sem_vinculo"
    # regra 1:1 (um aluno anterior não pode ser reivindicado por dois alunos de 2025)
    cont = pd.Series(list(escolha.values())).value_counts()
    for i, a in list(escolha.items()):
        if cont[a] > 1:
            del escolha[i]
            metodo[i], conf[i] = "ambiguo", "n/a"
    novo = "N25-" + p25.ra_origem.str.extract(r"(\d+)")[0].str.zfill(5)
    p25["aluno_id"] = [escolha.get(i, novo[i]) for i in p25.index]
    p25["vinculo_tipo"] = [metodo[i] for i in p25.index]
    p25["vinculo_conf"] = [conf.get(i, "n/a") if i in escolha else "n/a" for i in p25.index]
    return hist


def remove_duplicatas(parts, raws):
    """Remove registros repetidos no mesmo ano (mesmos valores em tudo, exceto RA, fase, turma e nome).

    Só remove quando o registro tem avaliações preenchidas (IDA, IAA, IPS, IPP ou IPV), o que torna a coincidência
    de todos os campos praticamente impossível para alunos diferentes. Registros iguais sem nenhuma avaliação
    (ex.: dois formados com o mesmo nascimento) podem ser gêmeos: ficam e recebem flag_possivel_duplicata = 1.
    """
    removidos = []
    for ano in ANOS:
        r, p = raws[ano], parts[ano]
        chave = [c for c in r.columns if c not in ("RA", "Fase", "Turma", "Nome", "Nome Anonimizado")]
        rep = r.duplicated(subset=chave, keep=False)
        com_aval = p[["ida", "iaa", "ips", "ipp", "ipv"]].notna().any(axis=1)  # IEG = 0 aparece em quem não foi avaliado
        tira = r.duplicated(subset=chave, keep="first") & com_aval
        p["flag_possivel_duplicata"] = (rep & ~com_aval).astype(int)
        k = r[chave].apply(lambda linha: "|".join(map(str, linha.values)), axis=1)
        primeiro = r.groupby(k)["RA"].first()
        for i in r.index[tira]:
            removidos.append(dict(ano=ano, ra_removido=r.at[i, "RA"], ra_mantido=primeiro[k[i]]))
        raws[ano] = r[~tira]
        parts[ano] = p[~tira]
    return pd.DataFrame(removidos, columns=["ano", "ra_removido", "ra_mantido"])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raws = pd.read_excel(RAW, sheet_name=None)
    raws = {ano: raws[f"PEDE{ano}"] for ano in ANOS}
    parts = {ano: load_year(ano, raws[ano]) for ano in ANOS}
    removidos = remove_duplicatas(parts, raws)
    hist25 = link_ids(parts, raws)
    silver = pd.concat([parts[a] for a in ANOS], ignore_index=True)
    cols = ["ano", "aluno_id", "ra_origem", "vinculo_tipo", "vinculo_conf", "fase_num", "fase_equiv_2022_24",
            "estrutura_fases", "grupo_fase", "turma", "fase_ideal_num", "defasagem", "faixa_defasagem", "genero",
            "idade", "ano_nasc", "ano_ingresso", "instituicao_tipo", "instituicao_detalhe", "ian", "ida", "ieg", "iaa",
            "ips", "ipp", "ipv", "inde", "pedra", "mat", "por", "ing", "inde_calculado", "inde_dif",
            "atingiu_pv", "indicado", "rec_psicologia"] + \
           [c for c in silver.columns if c.startswith("flag_")]
    silver = silver[cols]
    silver.to_csv(OUT / "silver_aluno_ano.csv", index=False, encoding="utf-8")
    # de/para do RA de 2025 (sem dados pessoais): como cada RA de 2025 foi ligado ao histórico
    leg_ra = silver[silver.ano <= 2024].groupby("aluno_id").ra_origem.first()
    p25 = parts[2025]
    de_para = pd.DataFrame({"ra_2025": p25.ra_origem.values, "aluno_id": p25.aluno_id.values,
                            "ra_2022_2024": p25.aluno_id.map(leg_ra).values,
                            "metodo_vinculo": p25.vinculo_tipo.values, "confianca": p25.vinculo_conf.values})
    de_para.to_csv(OUT / "de_para_ra_2025.csv", index=False, encoding="utf-8")

    dq = []

    def chk(cid, desc, ano, obs, esp, ok, tipo="regra"):
        dq.append(dict(check_id=cid, descricao=desc, ano=ano, observado=obs, esperado=esp,
                       status=("INFO" if tipo == "info" else "OK" if ok else "ATENÇÃO")))

    for a in ANOS:
        p, r = parts[a], raws[a]
        chk("DQ01", "Linhas na aba (após remover duplicatas)", a, len(p), "-", True, "info")
        chk("DQ02", "RA único na aba", a, int(p.ra_origem.nunique()), len(p), p.ra_origem.is_unique)
        ian_regra = np.where(p.defasagem >= 0, 10, np.where(p.defasagem >= -2, 5, 2.5))
        n = int((p.ian != ian_regra).sum())
        chk("DQ03", "IAN diverge da regra do documento (defasagem)", a, n, 0, n == 0)
        cmp_ = p.inde_dif.dropna()
        n = int((cmp_ > 0.02).sum())
        chk("DQ04", "INDE reportado diverge da fórmula (grupo regular, tol. 0,02)", a, f"{n} de {len(cmp_)}", "0", n == 0)
        n = int(p.flag_pedra_diverge_corte.sum())
        chk("DQ05", "Pedra diverge dos cortes 6/7/8 observados", a, n, 0, n == 0)
        n = int(p.flag_ind_acima_10.sum())
        chk("DQ06", "Linhas com algum indicador > 10 (truncado na camada ouro)", a, n, 0, n == 0)
        n = int(p.flag_placeholder_incluir.sum())
        chk("DQ07", "Placeholder 'INCLUIR' em INDE/Pedra (vira nulo)", a, n, 0, n == 0)
        n = int(p.flag_sem_indicadores.sum())
        chk("DQ08", "Linhas sem nenhum indicador (IDA, IEG, IAA, IPS, IPV)", a, n, 0, n == 0)
        n = int(p.flag_fase_inconsistente.sum())
        chk("DQ09", "Fase diferente de Fase ideal + Defasagem (exceto Casa Mágica)", a, n, 0, n == 0)
        n = int(p.flag_outlier_defasagem.sum())
        chk("DQ10", "Defasagem extrema (<= -5), possível erro de cadastro", a, n, 0, n == 0)
        chk("DQ11", "Zeros suspeitos (IAA / IEG / IDA)", a,
            f"{int(p.flag_zero_iaa.sum())} / {int(p.flag_zero_ieg.sum())} / {int(p.flag_zero_ida.sum())}", "0", False, "info")
    p23 = parts[2023]
    ok_age = (p23.idade - (2023 - p23.ano_nasc)).abs().le(1)
    chk("DQ12", "Idade recuperada em 2023 coerente com ano de nascimento (±1)", 2023, int(ok_age.sum()), len(p23), bool(ok_age.all()))

    # consistência da chave RA entre abas (INDE histórico da aba mais nova x INDE da aba mais antiga, mesmo RA)
    def cons(novo, col, antigo, desc, cid, tol=1e-6):
        a = parts[antigo].set_index("aluno_id").inde
        b = pd.DataFrame({"aluno_id": parts[novo].aluno_id, "h": num(raws[novo][col])}).dropna().set_index("aluno_id").h
        j = pd.concat([a.rename("a"), b.rename("b")], axis=1, join="inner").dropna()
        n = int(((j.a - j.b).abs() < tol).sum())
        chk(cid, desc, novo, f"{n} de {len(j)}", "100%", n == len(j) and len(j) > 0)
    cons(2023, "INDE 22", 2022, "RA estável 2022->2023: INDE 22 da aba 2023 = INDE da aba 2022", "DQ13")
    cons(2024, "INDE 23", 2023, "RA estável 2023->2024: INDE 23 da aba 2024 = INDE da aba 2023", "DQ14")
    # a aba 2022 guarda o INDE com 3 casas; a aba 2024 guarda o histórico com até 9 -> tolerância de arredondamento
    cons(2024, "INDE 22", 2022, "RA estável 2022->2024: INDE 22 da aba 2024 = INDE da aba 2022 (tol. 0,001)", "DQ15", tol=1e-3)

    # vínculo 2025
    p25 = parts[2025]
    vc = p25.vinculo_tipo.value_counts()
    for t, n in vc.items():
        chk("DQ16", f"Vínculo 2025 -> histórico: {t}", 2025, int(n), "-", True, "info")
    lig = p25[p25.vinculo_conf != "n/a"]
    chk("DQ17", "Vínculo 2025 com confiança 'media' (sem INDE para confirmar ou nascimento divergente)", 2025,
        int((lig.vinculo_conf == "media").sum()), "-", True, "info")
    # validação cruzada: INDE histórico da aba 2025 versus INDE do aluno ligado no ano original
    for y, ano_ref in ((24, 2024), (23, 2023), (22, 2022)):
        ref = parts[ano_ref].set_index("aluno_id").inde
        h = pd.DataFrame({"aluno_id": lig.aluno_id.values, "h": hist25.loc[lig.index, f"inde{y}"].values}).dropna()
        h = h.join(ref.rename("ref"), on="aluno_id").dropna()
        n = int(((h.h - h.ref).abs() < TOL_INDE).sum())
        chk("DQ18", f"Validação cruzada do vínculo 2025: INDE {2000 + y} da aba 2025 = INDE do aluno ligado", 2025,
            f"{n} de {len(h)}", "100%", len(h) > 0 and n == len(h))
    chk("DQ19", "aluno_id único por ano", "todos", int(silver.groupby(["ano", "aluno_id"]).size().max()), 1,
        silver.groupby(["ano", "aluno_id"]).size().max() == 1)
    for _, r in removidos.iterrows():
        chk("DQ20", f"Registro duplicado removido ({r.ra_removido} repete {r.ra_mantido})", int(r.ano), 1, 0, False)
    for a in ANOS:
        n = int(parts[a].flag_possivel_duplicata.sum())
        if n:
            chk("DQ21", "Registros iguais sem avaliações (possível duplicata ou gêmeos): mantidos e sinalizados", a, n, 0, False)
    pd.DataFrame(dq).to_csv(OUT / "dq_checks.csv", index=False, encoding="utf-8")
    print(f"silver_aluno_ano.csv: {len(silver)} linhas, {silver.aluno_id.nunique()} alunos distintos")
    print(pd.DataFrame(dq).to_string(index=False))


if __name__ == "__main__":
    main()
