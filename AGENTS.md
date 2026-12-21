# AGENTS.md

Instruções para agentes de código que forem trabalhar neste repositório.

## Projeto

Servidor MCP (Model Context Protocol) em Python que expõe um banco SQLite de vendas como duas ferramentas read-only: `descrever_tabelas` e `consultar_banco`.

## Como rodar

~~~bash
python -m venv .venv
source .venv/Scripts/activate   # Git Bash
pip install -r requirements.txt
mcp dev server.py               # testa no MCP Inspector
~~~

## Estrutura

- `server.py` — servidor MCP (SDK v2: `from mcp.server import MCPServer`)
- `data/vendas.db` — banco SQLite (não versionado; copiar do projeto-sql-python)

## Regras

- **Nunca commitar `.venv/` nem `data/*.db`** (ver `.gitignore`).
- **Manter o read-only em duas camadas:** URI `mode=ro` + bloqueio de query não-SELECT. Não remover nenhuma das duas.
- **Não quebrar a assinatura das ferramentas** (`descrever_tabelas()` sem args, `consultar_banco(sql: str) -> str`) — clientes MCP dependem dos nomes.
- **Erros retornam JSON** (`{"erro": ...}`), não exceção — o agente lê e se recupera.
- **SDK MCP é v2 (>=2.4):** `FastMCP` foi renomeado para `MCPServer`. Não usar `mcp.server.fastmcp` (removido no v2).
- Ao adicionar ferramenta nova, documentar no README e testar no Inspector.

## Limitações conhecidas

Ver seção "⚠️ Limitações conhecidas e próximos passos" no `README.md`.