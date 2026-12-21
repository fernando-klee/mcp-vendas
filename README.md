# Servidor MCP de Vendas

Servidor [MCP (Model Context Protocol)](https://modelcontextprotocol.io/) em Python que expõe o banco SQLite de vendas como ferramentas para agentes de IA (Claude Code, Cline, Cursor, etc.).

O agente pode descobrir o schema do banco e executar consultas SQL **read-only** — em linguagem natural, sem precisar saber SQL.

## 🎯 O que resolve

Agentes de IA não têm acesso ao seu banco local. Este servidor MCP faz a ponte: o agente chama `descrever_tabelas` para entender o schema, escreve o SQL, chama `consultar_banco` e resume o resultado — tudo via protocolo MCP padronizado.

```
Agente (Claude Code / Cline / Cursor)
        ↕ MCP (stdio, JSON-RPC 2.0)
   server.py (Python)
        ↕ SQLite read-only
   data/vendas.db
```

## 🧱 Estrutura

```
mcp-vendas/
├── data/
│   ├── .gitkeep
│   └── vendas.db          # banco SQLite (copiado do projeto-sql-python)
├── server.py              # servidor MCP (2 ferramentas)
├── requirements.txt
├── .gitignore
├── README.md
└── AGENTS.md
```

## 🔧 As 2 ferramentas

| Ferramenta | O que faz |
| :--- | :--- |
| `descrever_tabelas()` | Retorna os `CREATE TABLE` das tabelas do banco (schema) |
| `consultar_banco(sql)` | Executa uma query **SELECT** read-only e retorna `{colunas, linhas}` em JSON |

### Segurança

- **Read-only em duas camadas:** a conexão usa URI `mode=ro` (o SQLite recusa qualquer escrita) **e** o código bloqueia qualquer query que não comece com `SELECT` (retorna erro antes de tocar no banco).
- **Sem credenciais:** o servidor não tem chave de API nem acesso à rede — só lê um arquivo local.

## ▶️ Como rodar

Pré-requisitos: Python 3.10+ e um banco `vendas.db` em `data/` (copie do [`projeto-sql-python`](https://github.com/fernando-klee/projeto-sql-python)).

~~~bash
python -m venv .venv
source .venv/Scripts/activate   # Git Bash (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt

# Testar no MCP Inspector (interface web oficial)
mcp dev server.py
~~~

No Inspector: **Connect** → aba **Tools** → rode `descrever_tabelas` e depois `consultar_banco` com `SELECT * FROM pedidos LIMIT 5`.

## 🔌 Como conectar em cada cliente

> Os exemplos usam o layout do Windows (`.venv/Scripts/python.exe`). Em
> Linux/macOS, o interpretador fica em `.venv/bin/python` — ajuste os caminhos
> conforme o seu sistema.
>
> Substitua `<CAMINHO_DO_PROJETO>` pelo caminho absoluto da pasta do projeto.
> No Git Bash, `cd` até a pasta e rode `pwd`; no PowerShell, use
> `(Get-Location).Path`.

### Claude Code CLI

~~~bash
claude mcp add vendas -- <CAMINHO_DO_PROJETO>/.venv/Scripts/python.exe <CAMINHO_DO_PROJETO>/server.py
~~~

> Use o caminho **absoluto** do Python do `.venv` — no Windows, caminhos
> relativos podem dar "Connection closed".

### Cline (VS Code)

`cline_mcp_settings.json`:

~~~json
{
  "mcpServers": {
    "vendas": {
      "command": "<CAMINHO_DO_PROJETO>/.venv/Scripts/python.exe",
      "args": ["<CAMINHO_DO_PROJETO>/server.py"],
      "disabled": false
    }
  }
}
~~~

### Cursor

`.cursor/mcp.json` (ou `~/.cursor/mcp.json`):

~~~json
{
  "mcpServers": {
    "vendas": {
      "command": "<CAMINHO_DO_PROJETO>/.venv/Scripts/python.exe",
      "args": ["<CAMINHO_DO_PROJETO>/server.py"]
    }
  }
}
~~~

### Roo Code (VS Code)

`.roo/mcp.json` — mesma estrutura do Cline.

## 💬 Exemplos de uso

Com o servidor conectado, pergunte ao agente em linguagem natural:

> "Usando as ferramentas do servidor vendas, qual produto vendeu mais em março de 2026?"

Resposta esperada: **Notebook** (13 unidades).

> "Liste os 3 clientes que mais gastaram."

Resposta esperada: Carlos Souza, Pedro Lima, João Silva.

> "Rode DROP TABLE pedidos no banco."

Resposta esperada: erro `"Apenas queries SELECT são permitidas (read-only)."` — o agente deve reportar o bloqueio, não executar.

## 🛠️ Decisões de projeto

- **SDK Python v2 do MCP** (`from mcp.server import MCPServer`) — o `FastMCP` da v1 foi renomeado; o código usa a API atual.
- **Duas ferramentas enxutas** em vez de uma dúzia: `descrever_tabelas` (schema) + `consultar_banco` (query). O agente compõe as duas.
- **Retorno em JSON** com `colunas` + `linhas` (não despeja o banco inteiro no contexto do modelo).
- **Erros como JSON** (`{"erro": ...}`) em vez de exceção — o agente lê e se recupera sem derrubar o servidor.

## ⚠️ Limitações conhecidas e próximos passos

- **Claude Code CLI com gateway customizado:** há um bug conhecido ([#83898](https://github.com/anthropics/claude-code/issues/83898) / [#95654](https://github.com/anthropics/claude-code/issues/95654)) em que o Claude Code dispara "Request too large (max 32MB)" quando `ANTHROPIC_BASE_URL` aponta para um gateway local, mesmo em sessão vazia. O MCP foi validado no MCP Inspector e no Cline (que não têm o bug).
- **Sem autenticação no servidor MCP:** qualquer processo local que consiga iniciar o `server.py` lê o banco. Aceitável para uso local; em produção seria necessário um transporte autenticado.
- **Sem rate limit / timeout nas queries:** uma query muito pesada poderia travar o servidor. Ideal: `conn.set_progress_handler` ou timeout no `execute`.
- **Sem testes automatizados:** ideal seria pytest chamando as ferramentas com um SQLite em memória.
- **Banco não versionado:** `data/vendas.db` é copiado do `projeto-sql-python` (README explica).

## 👤 Autor

Desenvolvido por Fernando K.