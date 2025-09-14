#!/usr/bin/env python3
"""
Script para criar tarefas no JIRA para implementação do MCP global
"""

from jira import JIRA
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

# Conectar ao JIRA
jira = JIRA(
    server=os.getenv('JIRA_URL'),
    basic_auth=(os.getenv('JIRA_USERNAME'), os.getenv('JIRA_API_TOKEN'))
)

# Épico principal
epic_data = {
    'summary': '[EPIC] Implementar JIRA MCP Global',
    'description': '''## Objetivo
Criar servidor MCP para JIRA que funcione globalmente no Claude Code SDK, similar ao Neo4j MCP.

## Escopo
- Servidor MCP com protocolo padrão
- Ferramentas JIRA expostas via MCP
- Integração com 9 agentes CrewAI
- Configuração global via `claude mcp add`
- Documentação completa

## Benefícios
- Acesso global ao JIRA em qualquer projeto
- Análise inteligente com CrewAI
- Automação de tarefas repetitivas
- Integração com Neo4j para memória

## Referência
Ver implementação: `/Users/2a/.claude/mcp-neo4j-py`''',
    'type': 'Epic',
    'priority': 'High'
}

# Tarefas organizadas por sprint/fase
tasks_by_phase = {
    "Fase 1 - Estrutura Base": [
        {
            'summary': '[MCP] Criar estrutura de diretórios do servidor MCP',
            'description': '''## Tarefas
- [ ] Criar `/src/mcp_jira/`
- [ ] Criar `__init__.py`
- [ ] Criar `server.py`
- [ ] Criar `tools.py`
- [ ] Criar `config.py`

## Estrutura esperada:
```
/Users/2a/.claude/jira-ai-crewai-mcp/
├── src/
│   └── mcp_jira/
│       ├── __init__.py
│       ├── server.py
│       ├── tools.py
│       └── config.py
└── pyproject.toml
```''',
            'type': 'Task',
            'priority': 'High'
        },
        {
            'summary': '[MCP] Implementar protocolo MCP base',
            'description': '''## Implementar
- [ ] Classe JiraMCPServer
- [ ] Handler list_tools()
- [ ] Handler call_tool()
- [ ] Handler list_resources()
- [ ] Logging com structlog

## Código base:
```python
from mcp import Server
from mcp.types import Tool, TextContent

class JiraMCPServer:
    def __init__(self):
        self.server = Server("jira-mcp")
```''',
            'type': 'Task',
            'priority': 'High'
        }
    ],

    "Fase 2 - Ferramentas JIRA": [
        {
            'summary': '[MCP] Implementar ferramenta create_issue',
            'description': '''## Ferramenta: jira_create_issue
- [ ] Validação de parâmetros
- [ ] Criação via API JIRA
- [ ] Tratamento de erros
- [ ] Retorno estruturado

## Schema:
```json
{
  "project": "string",
  "summary": "string",
  "description": "string",
  "issue_type": "Task|Bug|Story",
  "priority": "Low|Medium|High"
}
```''',
            'type': 'Task',
            'priority': 'High'
        },
        {
            'summary': '[MCP] Implementar ferramenta search_issues',
            'description': '''## Ferramenta: jira_search_issues
- [ ] Suporte JQL completo
- [ ] Paginação de resultados
- [ ] Filtros avançados
- [ ] Cache de consultas

## Exemplos JQL:
- project = SCRUM AND status = "To Do"
- assignee = currentUser()
- created >= -7d''',
            'type': 'Task',
            'priority': 'High'
        },
        {
            'summary': '[MCP] Implementar ferramentas de atualização',
            'description': '''## Ferramentas:
1. jira_update_issue - Atualizar campos
2. jira_transition_issue - Mudar status
3. jira_add_comment - Adicionar comentário
4. jira_assign_issue - Atribuir usuário

## Validações:
- [ ] Verificar permissões
- [ ] Validar transições disponíveis
- [ ] Confirmar campos editáveis''',
            'type': 'Task',
            'priority': 'Medium'
        }
    ],

    "Fase 3 - Integração CrewAI": [
        {
            'summary': '[MCP] Integrar agente Delivery Intelligence',
            'description': '''## Agente: Delivery Intelligence
- [ ] Análise de velocity
- [ ] Previsão de entrega
- [ ] Burn-down charts
- [ ] Recomendações

## Ferramenta MCP:
jira_analyze_delivery(sprint_name, metrics)''',
            'type': 'Task',
            'priority': 'Medium'
        },
        {
            'summary': '[MCP] Integrar agente Risk Assessment',
            'description': '''## Agente: Risk Assessment
- [ ] Identificar blockers
- [ ] Avaliar dependências
- [ ] Calcular impacto
- [ ] Sugerir mitigações

## Ferramenta MCP:
jira_assess_risks(project_key, threshold)''',
            'type': 'Task',
            'priority': 'Medium'
        },
        {
            'summary': '[MCP] Integrar demais 7 agentes CrewAI',
            'description': '''## Agentes restantes:
3. Team Analysis
4. Project Health
5. Blocker Detector
6. Velocity Tracker
7. Sprint Analyst
8. Process Optimizer
9. General Purpose

## Implementação:
- [ ] Uma ferramenta para cada agente
- [ ] Parâmetros específicos
- [ ] Retorno padronizado''',
            'type': 'Task',
            'priority': 'Low'
        }
    ],

    "Fase 4 - Configuração Global": [
        {
            'summary': '[MCP] Configurar servidor globalmente',
            'description': '''## Comando para executar:
```bash
claude mcp add --scope user jira-mcp \\
  /Users/2a/.claude/jira-ai-crewai-mcp/.venv/bin/python \\
  /Users/2a/.claude/jira-ai-crewai-mcp/src/mcp_jira/server.py
```

## Verificar:
- [ ] Servidor aparece em `claude mcp list`
- [ ] Funciona em qualquer diretório
- [ ] Persiste após reiniciar''',
            'type': 'Task',
            'priority': 'High'
        },
        {
            'summary': '[MCP] Criar script de instalação',
            'description': '''## Script: install_global.sh
```bash
#!/bin/bash
# Criar venv se não existir
python -m venv .venv

# Instalar dependências
.venv/bin/pip install -r requirements.txt

# Adicionar ao Claude globalmente
claude mcp add --scope user jira-mcp ...
```

## Tornar executável:
chmod +x install_global.sh''',
            'type': 'Task',
            'priority': 'Medium'
        }
    ],

    "Fase 5 - Testes e Documentação": [
        {
            'summary': '[MCP] Criar suite de testes',
            'description': '''## Testes necessários:
- [ ] test_connection.py - Conexão JIRA
- [ ] test_tools.py - Todas ferramentas
- [ ] test_agents.py - Integração CrewAI
- [ ] test_mcp_protocol.py - Protocolo MCP

## Cobertura mínima: 80%
## Framework: pytest''',
            'type': 'Task',
            'priority': 'Medium'
        },
        {
            'summary': '[MCP] Documentar configuração global',
            'description': '''## Criar docs/CONFIGURACAO_GLOBAL_MCP.md

## Conteúdo:
1. Pré-requisitos
2. Instalação passo a passo
3. Configuração global
4. Uso básico
5. Troubleshooting
6. Referência de ferramentas

## Formato: Markdown com exemplos''',
            'type': 'Task',
            'priority': 'Low'
        }
    ]
}

print("=== CRIANDO TAREFAS NO JIRA PARA MCP GLOBAL ===\n")

# Criar épico primeiro
try:
    epic = jira.create_issue(
        project='SCRUM',
        summary=epic_data['summary'],
        description=epic_data['description'],
        issuetype={'name': epic_data['type']},
        priority={'name': epic_data['priority']}
    )
    print(f"✅ ÉPICO criado: {epic.key} - {epic_data['summary']}")
    epic_key = epic.key
except Exception as e:
    print(f"❌ Erro ao criar épico: {e}")
    epic_key = None

# Criar tarefas por fase
task_counter = 0
for phase, tasks in tasks_by_phase.items():
    print(f"\n📋 {phase}")
    print("-" * 50)

    for task_data in tasks:
        try:
            # Adicionar link para o épico na descrição se existir
            if epic_key:
                task_data['description'] += f"\n\n**Épico**: {epic_key}"

            new_issue = jira.create_issue(
                project='SCRUM',
                summary=task_data['summary'],
                description=task_data['description'],
                issuetype={'name': task_data['type']},
                priority={'name': task_data['priority']}
            )

            task_counter += 1
            print(f"  ✅ {new_issue.key}: {task_data['summary'][:50]}...")

            # Adicionar link para o épico se possível
            if epic_key and hasattr(new_issue.fields, 'issuelinks'):
                try:
                    jira.create_issue_link(
                        type="relates to",
                        inwardIssue=new_issue.key,
                        outwardIssue=epic_key
                    )
                except:
                    pass  # Linking pode não estar disponível

        except Exception as e:
            print(f"  ❌ Erro: {task_data['summary'][:30]}... - {e}")

print(f"\n📊 RESUMO")
print("=" * 50)
print(f"✅ Total de tarefas criadas: {task_counter}")
print(f"📌 Épico principal: {epic_key if epic_key else 'Não criado'}")
print(f"🔗 URL do projeto: {os.getenv('JIRA_URL')}/browse/SCRUM")
print("\n🎯 Próximos passos:")
print("1. Acessar o JIRA e organizar as tarefas em sprints")
print("2. Começar pela Fase 1 - Estrutura Base")
print("3. Testar cada implementação antes de avançar")
print("4. Documentar conforme desenvolve")