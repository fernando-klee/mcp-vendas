import json
import sqlite3
from pathlib import Path

from mcp.server import MCPServer

DB_PATH = Path(__file__).resolve().parent / "data" / "vendas.db"

mcp = MCPServer("vendas")


def _connect():
    """Abre o banco em modo read-only via URI."""
    uri = f"{DB_PATH.as_uri()}?mode=ro"
    return sqlite3.connect(uri, uri=True)


@mcp.tool()
def descrever_tabelas() -> str:
    """Lista as tabelas do banco de vendas e seus esquemas (CREATE TABLE).

    Use esta ferramenta ANTES de consultar_banco para conhecer o schema.
    """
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


@mcp.tool()
def consultar_banco(sql: str) -> str:
    """Executa uma consulta SELECT read-only no banco de vendas e retorna as linhas em JSON.

    Apenas comandos SELECT são permitidos. Use descrever_tabelas primeiro
    para conhecer o schema.
    """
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
        return json.dumps(
            {"colunas": colunas, "linhas": linhas},
            ensure_ascii=False,
        )
    except sqlite3.Error as e:
        return json.dumps({"erro": f"Erro SQL: {e}"}, ensure_ascii=False)
    finally:
        conn.close()


if __name__ == "__main__":
    mcp.run()