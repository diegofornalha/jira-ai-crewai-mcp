#!/usr/bin/env python3
"""
Criação de Cronograma Inteligente para Projeto SCRUM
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

def create_project_schedule():
    """Criar cronograma detalhado do projeto"""

    print("=" * 80)
    print("📅 CRONOGRAMA DO PROJETO SCRUM - JIRA AI CREWAI MCP")
    print("=" * 80)

    # Buscar issues existentes
    jql = 'project = SCRUM ORDER BY created ASC'
    result = jira.jql(jql, limit=20)
    issues = result.get('issues', [])

    if not issues:
        print("Nenhuma issue encontrada!")
        return

    # Data de início (hoje)
    start_date = datetime.now()
    current_date = start_date

    # Definir cronograma baseado nas issues
    schedule = {
        "project": "SCRUM - Sistema JIRA AI CrewAI MCP",
        "start_date": start_date.strftime("%Y-%m-%d"),
        "sprints": [],
        "milestones": [],
        "team_velocity": 20,  # Story points por sprint
        "sprint_duration": 14,  # dias
    }

    # SPRINT 1: Fundação (Semanas 1-2)
    sprint1 = {
        "name": "Sprint 1 - Fundação",
        "start": current_date.strftime("%Y-%m-%d"),
        "end": (current_date + timedelta(days=13)).strftime("%Y-%m-%d"),
        "goals": [
            "Configurar ambiente completo de desenvolvimento",
            "Estabelecer padrões e arquitetura",
            "Configurar CI/CD pipeline"
        ],
        "issues": [],
        "story_points": 0
    }

    # SPRINT 2: Core Features (Semanas 3-4)
    current_date += timedelta(days=14)
    sprint2 = {
        "name": "Sprint 2 - Core Features",
        "start": current_date.strftime("%Y-%m-%d"),
        "end": (current_date + timedelta(days=13)).strftime("%Y-%m-%d"),
        "goals": [
            "Implementar autenticação completa",
            "Criar estrutura base da aplicação",
            "Integrar com JIRA API"
        ],
        "issues": [],
        "story_points": 0
    }

    # SPRINT 3: Quality & Testing (Semanas 5-6)
    current_date += timedelta(days=14)
    sprint3 = {
        "name": "Sprint 3 - Quality & Testing",
        "start": current_date.strftime("%Y-%m-%d"),
        "end": (current_date + timedelta(days=13)).strftime("%Y-%m-%d"),
        "goals": [
            "Resolver bugs críticos",
            "Implementar testes unitários e integração",
            "Garantir cobertura de 80%+"
        ],
        "issues": [],
        "story_points": 0
    }

    # SPRINT 4: Documentation & Polish (Semanas 7-8)
    current_date += timedelta(days=14)
    sprint4 = {
        "name": "Sprint 4 - Documentation & Polish",
        "start": current_date.strftime("%Y-%m-%d"),
        "end": (current_date + timedelta(days=13)).strftime("%Y-%m-%d"),
        "goals": [
            "Documentar API completa",
            "Criar guias de usuário",
            "Preparar para produção"
        ],
        "issues": [],
        "story_points": 0
    }

    # Alocar issues aos sprints
    issue_allocation = {
        'SCRUM-1': {'sprint': 1, 'points': 5, 'priority': 1},  # Config ambiente
        'SCRUM-2': {'sprint': 2, 'points': 8, 'priority': 1},  # Autenticação
        'SCRUM-3': {'sprint': 3, 'points': 3, 'priority': 1},  # Bug cadastro
        'SCRUM-4': {'sprint': 3, 'points': 5, 'priority': 2},  # Testes
        'SCRUM-5': {'sprint': 4, 'points': 3, 'priority': 3},  # Documentação
    }

    # Processar issues e alocar aos sprints
    for issue in issues:
        key = issue['key']
        summary = issue['fields']['summary']
        issue_type = issue['fields']['issuetype']['name']
        status = issue['fields']['status']['name']

        if key in issue_allocation:
            allocation = issue_allocation[key]
            sprint_num = allocation['sprint']
            points = allocation['points']

            issue_info = {
                'key': key,
                'summary': summary,
                'type': issue_type,
                'status': status,
                'story_points': points,
                'priority': allocation['priority']
            }

            if sprint_num == 1:
                sprint1['issues'].append(issue_info)
                sprint1['story_points'] += points
            elif sprint_num == 2:
                sprint2['issues'].append(issue_info)
                sprint2['story_points'] += points
            elif sprint_num == 3:
                sprint3['issues'].append(issue_info)
                sprint3['story_points'] += points
            elif sprint_num == 4:
                sprint4['issues'].append(issue_info)
                sprint4['story_points'] += points

    # Adicionar sprints ao cronograma
    schedule['sprints'] = [sprint1, sprint2, sprint3, sprint4]

    # Definir milestones
    schedule['milestones'] = [
        {
            "name": "MVP Ready",
            "date": (start_date + timedelta(days=28)).strftime("%Y-%m-%d"),
            "description": "Minimum Viable Product com autenticação funcionando"
        },
        {
            "name": "Beta Release",
            "date": (start_date + timedelta(days=42)).strftime("%Y-%m-%d"),
            "description": "Versão beta com todos os bugs críticos resolvidos"
        },
        {
            "name": "Production Release",
            "date": (start_date + timedelta(days=56)).strftime("%Y-%m-%d"),
            "description": "Lançamento em produção com documentação completa"
        }
    ]

    # Exibir cronograma
    print(f"\n📊 RESUMO DO PROJETO")
    print(f"Início: {schedule['start_date']}")
    print(f"Duração: 8 semanas (4 sprints)")
    print(f"Velocity do Time: {schedule['team_velocity']} story points/sprint")

    print(f"\n🏃 SPRINTS PLANEJADOS:")
    for i, sprint in enumerate(schedule['sprints'], 1):
        print(f"\n{sprint['name']}")
        print(f"  Período: {sprint['start']} até {sprint['end']}")
        print(f"  Story Points: {sprint['story_points']}")
        print(f"  Objetivos:")
        for goal in sprint['goals']:
            print(f"    • {goal}")
        if sprint['issues']:
            print(f"  Issues alocadas:")
            for issue in sprint['issues']:
                print(f"    [{issue['key']}] {issue['summary']} ({issue['story_points']} pts)")

    print(f"\n🎯 MILESTONES:")
    for milestone in schedule['milestones']:
        print(f"  📍 {milestone['name']} - {milestone['date']}")
        print(f"     {milestone['description']}")

    # Análise de capacidade
    total_points = sum(s['story_points'] for s in schedule['sprints'])
    avg_velocity = total_points / len(schedule['sprints'])

    print(f"\n📈 ANÁLISE DE CAPACIDADE:")
    print(f"  Total de Story Points: {total_points}")
    print(f"  Média por Sprint: {avg_velocity:.1f}")
    print(f"  Capacidade do Time: {'✅ Adequada' if avg_velocity <= schedule['team_velocity'] else '⚠️ Acima da capacidade'}")

    # Riscos e recomendações
    print(f"\n⚠️ RISCOS IDENTIFICADOS:")
    print("  • Sprint 2 com alta carga (autenticação é complexa)")
    print("  • Dependência entre issues pode causar bloqueios")
    print("  • Testes podem revelar mais bugs não previstos")

    print(f"\n💡 RECOMENDAÇÕES:")
    print("  1. Fazer daily standups para identificar bloqueios cedo")
    print("  2. Alocar buffer de 20% para imprevistos")
    print("  3. Priorizar testes desde o Sprint 1")
    print("  4. Documentar incrementalmente, não deixar para o final")
    print("  5. Revisar velocity após Sprint 1 e ajustar planejamento")

    # Salvar cronograma em arquivo
    with open('project_schedule.json', 'w') as f:
        json.dump(schedule, f, indent=2)

    print(f"\n✅ Cronograma salvo em 'project_schedule.json'")
    print("=" * 80)

    return schedule

if __name__ == "__main__":
    schedule = create_project_schedule()

    # Sugestão de próximos passos
    print("\n🚀 PRÓXIMOS PASSOS:")
    print("1. Criar o Sprint 1 no JIRA")
    print("2. Mover SCRUM-1 para 'In Progress'")
    print("3. Configurar board Kanban/Scrum")
    print("4. Definir Definition of Done")
    print("5. Agendar reunião de planning")