"""Ambiente sqlite3 compartilhado pelos testes: carrega a prata e cria as views de sql/03_gold.sql."""
import re
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def run_script(con, path):
    """Executa um .sql ignorando o que é específico do Databricks (USE, CREATE SCHEMA, COMMENT ON)."""
    sql = re.sub(r"--[^\n]*", "", Path(path).read_text(encoding="utf-8"))
    for stmt in [s.strip() for s in sql.split(";") if s.strip()]:
        if re.match(r"(USE|CREATE SCHEMA|COMMENT ON)", stmt, re.I):
            continue
        m = re.match(r"CREATE OR REPLACE VIEW (\w+) AS", stmt, re.I)
        if m:
            con.execute(f"DROP VIEW IF EXISTS {m.group(1)}")
            stmt = re.sub(r"CREATE OR REPLACE VIEW", "CREATE VIEW", stmt, count=1, flags=re.I)
        con.execute(stmt)


def build():
    """Retorna (conexão, dataframe da prata) com as views da ouro já criadas."""
    silver = pd.read_csv(ROOT / "data" / "derived" / "silver_aluno_ano.csv")
    con = sqlite3.connect(":memory:")
    silver.to_sql("silver_aluno_ano", con, index=False)
    run_script(con, ROOT / "sql" / "03_gold.sql")
    return con, silver
