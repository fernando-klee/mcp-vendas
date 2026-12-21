import sys
from pathlib import Path

from mcp.server import MCPServer

# Permite importar db_tools mesmo quando o server.py é executado de outro cwd.
sys.path.insert(0, str(Path(__file__).resolve().parent))

import db_tools  # noqa: E402

mcp = MCPServer("vendas")


@mcp.tool()
def descrever_tabelas() -> str:
    """Lista as tabelas do banco de vendas e seus esquemas (CREATE TABLE).

    Use esta ferramenta ANTES de consultar_banco para conhecer o schema.
    """
    return db_tools.descrever_tabelas()


@mcp.tool()
def consultar_banco(sql: str) -> str:
    """Executa uma consulta SELECT read-only no banco de vendas e retorna as linhas em JSON.

    Apenas comandos SELECT são permitidos. Use descrever_tabelas primeiro
    para conhecer o schema.
    """
    return db_tools.consultar_banco(sql)


if __name__ == "__main__":
    mcp.run()