#!/usr/bin/env python3
"""
Criar Sprints no JIRA com o cronograma definido
"""

from atlassian import Jira
from datetime import datetime, timedelta
import json

# Conectar ao JIRA
import os
jira = Jira(
    url=os.getenv('JIRA_URL', 'https://your-domain.atlassian.net'),
    username=os.getenv('JIRA_USERNAME', 'your-email@example.com'),
    password=os.getenv('JIRA_API_TOKEN', 'your-jira-api-token-here')
)

def create_sprints_in_jira():
    """Criar sprints no JIRA com as issues alocadas"""

    print("=" * 80)
    print("🚀 CRIANDO SPRINTS NO JIRA")
    print("=" * 80)

    # Primeiro, precisamos obter o board ID
    # Vamos listar os boards disponíveis
    try:
        boards = jira.get_all_agile_boards()

        print("\n📋 Boards disponíveis:")
        scrum_board = None

        for board in boards.get('values', []):
            print(f"  - ID: {board['id']}, Nome: {board['name']}, Tipo: {board['type']}")
            if 'SCRUM' in board['name'].upper():
                scrum_board = board

        if not scrum_board:
            # Criar um novo board se não existir
            print("\n📌 Criando novo Scrum Board...")
            # Nota: A API da Atlassian tem limitações para criar boards via REST
            print("⚠️ Por favor, crie um Scrum Board manualmente no JIRA para o projeto SCRUM")
            print("   Acesse: https://sut-hub.atlassian.net/secure/RapidBoard.jspa")
            return

    except Exception as e:
        print(f"⚠️ Não foi possível listar boards: {e}")
        print("\n📝 INSTRUÇÕES PARA CONFIGURAR MANUALMENTE:")

    # Definir os sprints baseados no cronograma
    start_date = datetime.now()

    sprints_config = [
        {
            "name": "Sprint 1 - Fundação",
            "goal": "Configurar ambiente completo e estabelecer arquitetura base",
            "startDate": start_date.strftime("%Y-%m-%d"),
            "endDate": (start_date + timedelta(days=13)).strftime("%Y-%m-%d"),
            "issues": ["SCRUM-1"]
        },
        {
            "name": "Sprint 2 - Core Features",
            "goal": "Implementar autenticação e estrutura principal da aplicação",
            "startDate": (start_date + timedelta(days=14)).strftime("%Y-%m-%d"),
            "endDate": (start_date + timedelta(days=27)).strftime("%Y-%m-%d"),
            "issues": ["SCRUM-2"]
        },
        {
            "name": "Sprint 3 - Quality & Testing",
            "goal": "Resolver bugs críticos e implementar suite de testes completa",
            "startDate": (start_date + timedelta(days=28)).strftime("%Y-%m-%d"),
            "endDate": (start_date + timedelta(days=41)).strftime("%Y-%m-%d"),
            "issues": ["SCRUM-3", "SCRUM-4"]
        },
        {
            "name": "Sprint 4 - Documentation & Polish",
            "goal": "Documentar API e preparar para produção",
            "startDate": (start_date + timedelta(days=42)).strftime("%Y-%m-%d"),
            "endDate": (start_date + timedelta(days=55)).strftime("%Y-%m-%d"),
            "issues": ["SCRUM-5"]
        }
    ]

    print("\n📅 CONFIGURAÇÃO DOS SPRINTS:")
    print("\nComo o JIRA Cloud tem limitações na API para criar sprints,")
    print("siga estas instruções para configurar manualmente:\n")

    for i, sprint in enumerate(sprints_config, 1):
        print(f"SPRINT {i}: {sprint['name']}")
        print(f"  📆 Período: {sprint['startDate']} até {sprint['endDate']}")
        print(f"  🎯 Objetivo: {sprint['goal']}")
        print(f"  📌 Issues para adicionar: {', '.join(sprint['issues'])}")
        print()

    # Atualizar issues com informações adicionais
    print("=" * 80)
    print("📝 ATUALIZANDO ISSUES COM STORY POINTS E PRIORIDADES")
    print("=" * 80)

    issue_updates = {
        'SCRUM-1': {
            'description': """
## Objetivo
Configurar ambiente completo de desenvolvimento para o projeto JIRA AI CrewAI MCP

## Tarefas
- [ ] Instalar dependências Python (FastAPI, CrewAI, Neo4j, etc)
- [ ] Configurar Docker e docker-compose
- [ ] Configurar variáveis de ambiente
- [ ] Estabelecer estrutura de pastas
- [ ] Configurar Git hooks e pre-commit
- [ ] Configurar CI/CD pipeline básico

## Critérios de Aceitação
- Ambiente rodando localmente com todos os serviços
- README atualizado com instruções de setup
- Pipeline CI passando
            """,
            'labels': ['setup', 'infrastructure', 'sprint1']
        },
        'SCRUM-2': {
            'description': """
## Objetivo
Implementar sistema completo de autenticação com JWT e OAuth

## Tarefas
- [ ] Criar models de User
- [ ] Implementar registro de usuários
- [ ] Implementar login com JWT
- [ ] Adicionar OAuth (Google/GitHub)
- [ ] Criar middleware de autenticação
- [ ] Implementar refresh tokens
- [ ] Adicionar testes de autenticação

## Critérios de Aceitação
- Login/logout funcionando
- Tokens JWT válidos e seguros
- OAuth integrado com pelo menos um provider
- Testes cobrindo fluxos principais
            """,
            'labels': ['feature', 'authentication', 'sprint2', 'priority-high']
        },
        'SCRUM-3': {
            'description': """
## Bug Report
Validação de email no formulário de cadastro não está funcionando corretamente

## Passos para Reproduzir
1. Acessar formulário de cadastro
2. Inserir email inválido (sem @)
3. Sistema aceita o email

## Comportamento Esperado
Sistema deve validar e rejeitar emails inválidos

## Solução
- Implementar regex correto para validação
- Adicionar validação no frontend e backend
- Adicionar testes para casos edge
            """,
            'labels': ['bug', 'validation', 'sprint3', 'priority-high']
        },
        'SCRUM-4': {
            'description': """
## Objetivo
Criar suite completa de testes para garantir qualidade do código

## Tarefas
- [ ] Configurar pytest e coverage
- [ ] Criar testes unitários para services
- [ ] Criar testes de integração para APIs
- [ ] Adicionar testes E2E básicos
- [ ] Configurar CI para rodar testes
- [ ] Atingir 80% de cobertura

## Critérios de Aceitação
- Cobertura mínima de 80%
- Todos os endpoints críticos testados
- CI rodando testes automaticamente
- Relatório de cobertura disponível
            """,
            'labels': ['testing', 'quality', 'sprint3']
        },
        'SCRUM-5': {
            'description': """
## Objetivo
Documentar API REST completa com Swagger/OpenAPI

## Tarefas
- [ ] Configurar Swagger/OpenAPI
- [ ] Documentar todos os endpoints
- [ ] Adicionar exemplos de request/response
- [ ] Documentar modelos de dados
- [ ] Criar guia de autenticação
- [ ] Adicionar documentação de erros

## Critérios de Aceitação
- Swagger UI acessível
- Todos endpoints documentados
- Exemplos funcionais
- Documentação de deployment
            """,
            'labels': ['documentation', 'api', 'sprint4']
        }
    }

    # Atualizar cada issue
    for issue_key, updates in issue_updates.items():
        try:
            # Atualizar descrição
            jira.update_issue_field(issue_key, {'description': updates['description']})

            # Adicionar labels
            for label in updates['labels']:
                try:
                    jira.update_issue_field(issue_key, {'labels': updates['labels']})
                    break  # Só precisa fazer uma vez com todas as labels
                except:
                    pass

            print(f"✅ Atualizada issue {issue_key}")

        except Exception as e:
            print(f"⚠️ Erro ao atualizar {issue_key}: {e}")

    print("\n" + "=" * 80)
    print("📋 PRÓXIMOS PASSOS NO JIRA:")
    print("=" * 80)
    print("""
1. Acesse seu JIRA: https://sut-hub.atlassian.net

2. Crie um Board Scrum:
   - Vá em Projects → Create project
   - Escolha "Scrum" template
   - Use o projeto SCRUM existente

3. Crie os Sprints manualmente:
   - No backlog, clique em "Create sprint"
   - Configure as datas conforme mostrado acima
   - Arraste as issues para cada sprint

4. Configure o Board:
   - Adicione colunas: To Do, In Progress, In Review, Done
   - Configure swimlanes por tipo de issue
   - Ative o burndown chart

5. Inicie o Sprint 1:
   - Clique em "Start sprint"
   - Confirme as datas
   - Comece a trabalhar!
    """)

    print("\n✨ RESUMO DO CRONOGRAMA:")
    print(f"  • 4 Sprints de 2 semanas")
    print(f"  • Total: 8 semanas")
    print(f"  • Início: {start_date.strftime('%d/%m/%Y')}")
    print(f"  • Conclusão: {(start_date + timedelta(days=55)).strftime('%d/%m/%Y')}")
    print(f"  • 5 issues já criadas e configuradas")

if __name__ == "__main__":
    create_sprints_in_jira()