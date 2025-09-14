# Configuração Global do JIRA MCP

## Status: ✅ Configurado e Funcionando

O JIRA MCP está configurado globalmente no Claude Code SDK e disponível em qualquer projeto!

## Pré-requisitos

- Python 3.11+ (necessário para MCP)
- Claude Code SDK instalado
- Credenciais JIRA configuradas no `.env`

## Instalação Realizada

### 1. Ambiente Virtual Python 3.11
```bash
cd /Users/2a/.claude/jira-ai-crewai-mcp
python3.11 -m venv venv311
source venv311/bin/activate
```

### 2. Dependências Instaladas
```bash
pip install mcp fastmcp jira python-dotenv structlog atlassian-python-api
```

### 3. Configuração Global
```bash
claude mcp add --scope user jira-mcp \
  /Users/2a/.claude/jira-ai-crewai-mcp/venv311/bin/python \
  /Users/2a/.claude/jira-ai-crewai-mcp/src/mcp_jira/server.py
```

## Verificação

```bash
claude mcp list
```

Resultado:
```
neo4j-memory: ... - ✓ Connected
jira-mcp: ... - ✓ Connected
```

## Ferramentas Disponíveis

### 🔧 Ferramentas MCP JIRA

1. **create_issue** - Criar nova issue no JIRA
2. **search_issues** - Buscar issues usando JQL
3. **update_issue** - Atualizar campos de uma issue
4. **transition_issue** - Transicionar issue para novo status
5. **add_comment** - Adicionar comentário a uma issue
6. **get_project_info** - Obter informações de um projeto
7. **get_sprint_issues** - Obter issues de um sprint
8. **bulk_update_issues** - Atualizar múltiplas issues

### 📚 Recursos MCP

- `jira://project/{project_key}` - Informações do projeto
- `jira://issues/recent` - Issues recentes

### 💬 Prompts MCP

- `create_user_story` - Template para criar user story
- `sprint_planning` - Template para planejamento de sprint

## Uso no Claude Code

Agora você pode usar as ferramentas JIRA em qualquer sessão do Claude Code:

```
"Crie uma issue no JIRA para implementar dark mode"
"Busque todas as issues em progresso"
"Mova a issue SCRUM-10 para Done"
"Analise o sprint atual"
```

## Configuração de Credenciais

As credenciais estão em `/Users/2a/.claude/jira-ai-crewai-mcp/.env`:

```env
JIRA_URL=https://sut-hub.atlassian.net
JIRA_USERNAME=diegofornalha@gmail.com
JIRA_API_TOKEN=seu_token_aqui
JIRA_PROJECT_KEY=SCRUM
```

## Arquitetura

```
/Users/2a/.claude/jira-ai-crewai-mcp/
├── src/
│   └── mcp_jira/
│       ├── __init__.py
│       └── server.py        # Servidor MCP com FastMCP
├── venv311/                 # Ambiente Python 3.11
├── .env                     # Credenciais JIRA
└── pyproject.toml          # Configuração do projeto
```

## Integração com Neo4j MCP

O JIRA MCP trabalha em conjunto com o Neo4j MCP para:
- Armazenar histórico de issues
- Aprender padrões de desenvolvimento
- Sugerir melhores práticas baseadas em experiências anteriores

## Troubleshooting

### Servidor não conecta
```bash
# Verificar logs
cd /Users/2a/.claude/jira-ai-crewai-mcp
venv311/bin/python src/mcp_jira/server.py
```

### Reconfigurar servidor
```bash
# Remover configuração antiga
claude mcp remove jira-mcp

# Adicionar novamente
claude mcp add --scope user jira-mcp \
  /Users/2a/.claude/jira-ai-crewai-mcp/venv311/bin/python \
  /Users/2a/.claude/jira-ai-crewai-mcp/src/mcp_jira/server.py
```

## Próximos Passos

- [x] Configuração global MCP
- [ ] Integração com 9 agentes CrewAI
- [ ] Análise inteligente de sprints
- [ ] Automação de workflows
- [ ] Dashboard unificado

## Referências

- [Neo4j MCP Global](/Users/2a/.claude/mcp-neo4j-py/docs/CONFIGURACAO_GLOBAL_MCP.md)
- [JIRA API Documentation](https://developer.atlassian.com/cloud/jira/platform/)
- [MCP Protocol Specification](https://modelcontextprotocol.io/)