"""Preparação da base PEDE (Passos Mágicos) -> camada prata.

Uso:  python src/pede_prep.py
Entrada: data/raw/BASE DE DADOS PEDE - DATATHON.xlsx
Saídas (data/derived/): silver_aluno_ano.csv (1 linha por aluno-ano), dq_checks.csv

Decisões validadas (ver docs/decisoes_tecnicas.md):
  D2 chave do aluno: RA em 2022-2024; 2025 ligado por INDE histórico (RA foi renumerado em 2025)
  D3 pedra: cortes observados no dado (<=6 Quartzo, <=7 Ágata, <=8 Ametista, >8 Topázio)
  D4 'INCLUIR' vira nulo; valores >10 e zeros são preservados e sinalizados (truncamento só na camada ouro)
  D5 Casa Mágica / Universitário / Formado ficam em `grupo_fase` para serem excluídos das comparações
  D6 colunas pessoais (nome, data de nascimento, escola, avaliadores) não vão para a camada prata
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
    else:
        o["idade"] = g("idade").map(idade_2023) if ano == 2023 else num(g("idade"))
        o["ano_nasc"] = pd.to_datetime(g("data_nasc"), errors="coerce").dt.year
    o["ano_ingresso"] = num(g("ano_ingresso"))
    o["instituicao_tipo"] = g("inst").map(inst_tipo)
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


def link_ids(parts, raws):
    """Atribui aluno_id. 2022-2024: RA (validado por INDE histórico). 2025: ligação por INDE histórico."""
    seen = set()
    for ano in (2022, 2023, 2024):
        p = parts[ano]
        num_ra = p.ra_origem.str.extract(r"(\d+)")[0].str.zfill(5)
        p["aluno_id"] = "A" + num_ra
        p["vinculo_tipo"] = np.where(p.aluno_id.isin(seen), "ra", "novo")
        p["vinculo_conf"] = np.where(p.aluno_id.isin(seen), "alta", "n/a")
        seen |= set(p.aluno_id)

    p25, r25 = parts[2025], raws[2025]
    hist = pd.DataFrame({f"inde{y}": num(r25[col]) for y, col in HIST_INDE[2025].items()}, index=r25.index)
    for y, col in HIST_PEDRA[2025].items():
        hist[f"pedra{y}"] = r25[col].map(norm_pedra) if col in r25.columns else np.nan
    prev = {}
    for ano in (2022, 2023, 2024):
        p = parts[ano]
        prev[ano] = pd.DataFrame({"aluno_id": p.aluno_id, "inde": p.inde, "genero": p.genero,
                                  "ing": p.ano_ingresso, "pedra": p.pedra})
    assigned = pd.Series([None] * len(p25), index=p25.index, dtype=object)
    tipo = pd.Series(np.where(hist.notna().any(axis=1), "novo_sem_match", "novo_sem_historico"), index=p25.index, dtype=object)
    conf = pd.Series("n/a", index=p25.index, dtype=object)
    used = set()
    for y in (24, 23, 22):
        ano = 2000 + y
        todo = p25.index[assigned.isna() & hist[f"inde{y}"].notna()]
        if len(todo) == 0:
            continue
        left = pd.DataFrame({"i": todo, "k": hist.loc[todo, f"inde{y}"].round(5).values,
                             "genero": p25.loc[todo, "genero"].values, "ing": p25.loc[todo, "ano_ingresso"].values,
                             "pedra": hist.loc[todo, f"pedra{y}"].values})
        pool = prev[ano]
        pool = pool[pool.inde.notna() & ~pool.aluno_id.isin(used)]
        right = pd.DataFrame({"aluno_id": pool.aluno_id.values, "k": pool.inde.round(5).values,
                              "genero_p": pool.genero.values, "ing_p": pool.ing.values, "pedra_p": pool.pedra.values})
        m = left.merge(right, on="k")
        m = m[m.genero == m.genero_p]
        escolhido = {}
        for i, grp in m.groupby("i"):
            cand, cf = grp, "alta"
            if len(cand) > 1:
                cf = "media"
                c2 = cand[cand.ing == cand.ing_p]
                cand = c2 if len(c2) >= 1 else cand
                if len(cand) > 1:
                    c3 = cand[cand.pedra == cand.pedra_p]
                    cand = c3 if len(c3) >= 1 else cand
            if len(cand) == 1:
                escolhido[i] = (cand.aluno_id.iloc[0], cf)
            else:
                tipo[i] = "ambiguo"
        cont = pd.Series([a for a, _ in escolhido.values()]).value_counts()
        for i, (a, cf) in escolhido.items():
            if cont[a] > 1:
                tipo[i] = "ambiguo"  # dois alunos de 2025 disputam o mesmo registro anterior
                continue
            assigned[i], tipo[i], conf[i] = a, f"inde_{ano}", cf
            used.add(a)
    novo = "N25-" + p25.ra_origem.str.extract(r"(\d+)")[0].str.zfill(5)
    p25["aluno_id"] = assigned.where(assigned.notna(), novo)
    p25["vinculo_tipo"] = tipo.values
    p25["vinculo_conf"] = conf.values
    return hist


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raws = pd.read_excel(RAW, sheet_name=None)
    raws = {ano: raws[f"PEDE{ano}"] for ano in ANOS}
    parts = {ano: load_year(ano, raws[ano]) for ano in ANOS}
    hist25 = link_ids(parts, raws)
    silver = pd.concat([parts[a] for a in ANOS], ignore_index=True)
    cols = ["ano", "aluno_id", "ra_origem", "vinculo_tipo", "vinculo_conf", "fase_num", "fase_equiv_2022_24",
            "estrutura_fases", "grupo_fase", "turma", "fase_ideal_num", "defasagem", "faixa_defasagem", "genero",
            "idade", "ano_nasc", "ano_ingresso", "instituicao_tipo", "ian", "ida", "ieg", "iaa", "ips", "ipp",
            "ipv", "inde", "pedra", "mat", "por", "ing", "inde_calculado", "inde_dif"] + \
           [c for c in silver.columns if c.startswith("flag_")]
    silver = silver[cols]
    silver.to_csv(OUT / "silver_aluno_ano.csv", index=False, encoding="utf-8")

    dq = []

    def chk(cid, desc, ano, obs, esp, ok, tipo="regra"):
        dq.append(dict(check_id=cid, descricao=desc, ano=ano, observado=obs, esperado=esp,
                       status=("INFO" if tipo == "info" else "OK" if ok else "ATENÇÃO")))

    for a in ANOS:
        p, r = parts[a], raws[a]
        chk("DQ01", "Linhas na aba", a, len(p), "-", True, "info")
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
    lig = p25[p25.vinculo_tipo.str.startswith("inde_")]
    chk("DQ17", "Vínculo 2025 com confiança 'media' (precisou de desempate)", 2025,
        int((lig.vinculo_conf == "media").sum()), "-", True, "info")
    # validação cruzada: INDE 23 / INDE 22 da aba 2025 versus INDE do aluno ligado nesses anos
    for y, ano_ref in ((23, 2023), (22, 2022)):
        ref = parts[ano_ref].set_index("aluno_id").inde
        h = pd.DataFrame({"aluno_id": lig.aluno_id.values, "h": hist25.loc[lig.index, f"inde{y}"].values}).dropna()
        h = h.join(ref.rename("ref"), on="aluno_id").dropna()
        n = int(((h.h - h.ref).abs() < 1e-6).sum())
        chk("DQ18", f"Validação cruzada do vínculo 2025: INDE {2000 + y} da aba 2025 = INDE do aluno ligado", 2025,
            f"{n} de {len(h)}", "100%", len(h) > 0 and n / len(h) >= 0.98)
    chk("DQ19", "aluno_id único por ano", "todos", int(silver.groupby(["ano", "aluno_id"]).size().max()), 1,
        silver.groupby(["ano", "aluno_id"]).size().max() == 1)
    pd.DataFrame(dq).to_csv(OUT / "dq_checks.csv", index=False, encoding="utf-8")
    print(f"silver_aluno_ano.csv: {len(silver)} linhas, {silver.aluno_id.nunique()} alunos distintos")
    print(pd.DataFrame(dq).to_string(index=False))


if __name__ == "__main__":
    main()
