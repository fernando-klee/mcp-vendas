"""Funções de acesso ao banco de vendas (read-only).

Separadas do server.py para poderem ser reutilizadas por outros projetos
(ex.: o agente em agente-carteira) sem precisar do SDK MCP.
"""
import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "data" / "vendas.db"


def _connect() -> sqlite3.Connection:
    """Abre o banco em modo read-only via URI."""
    uri = f"{DB_PATH.as_uri()}?mode=ro"
    return sqlite3.connect(uri, uri=True)


def descrever_tabelas() -> str:
    """Lista as tabelas do banco de vendas e seus esquemas (CREATE TABLE)."""
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT name, sql FROM sqlite_master "
            "WHERE type='table' AND sql IS NOT NULL "
            "ORDER BY name"
        ).fetchall()
        return "\n\n".join(sql for _, sql in rows)
    finally:
        conn.close()


def consultar_banco(sql: str) -> str:
    """Executa uma consulta SELECT read-only e retorna {colunas, linhas} em JSON."""
    if not sql.strip().lower().startswith("select"):
        return json.dumps(
            {"erro": "Apenas queries SELECT são permitidas (read-only)."},
            ensure_ascii=False,
        )
    conn = _connect()
    try:
        cur = conn.execute(sql)
        colunas = [d[0] for d in cur.description]
        linhas = cur.fetchall()
        return json.dumps({"colunas": colunas, "linhas": linhas}, ensure_ascii=False)
    except sqlite3.Error as e:
        return json.dumps({"erro": f"Erro SQL: {e}"}, ensure_ascii=False)
    finally:
        conn.close()