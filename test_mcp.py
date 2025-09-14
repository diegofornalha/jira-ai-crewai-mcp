#!/usr/bin/env python3
"""
Script de teste para verificar ferramentas MCP JIRA
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from mcp_jira.server import (
    create_issue,
    search_issues,
    update_issue,
    transition_issue,
    add_comment,
    get_project_info,
    get_sprint_issues,
    bulk_update_issues,
    # Agentes CrewAI
    analyze_delivery_intelligence,
    assess_project_risks,
    analyze_team_performance,
    check_project_health,
    detect_blockers,
    track_velocity,
    analyze_sprint,
    optimize_process,
    general_jira_analysis
)

def test_tools():
    """Testar disponibilidade das ferramentas"""

    print("=" * 60)
    print("TESTE DO SERVIDOR MCP JIRA")
    print("=" * 60)

    # Ferramentas básicas JIRA
    basic_tools = [
        ("create_issue", create_issue),
        ("search_issues", search_issues),
        ("update_issue", update_issue),
        ("transition_issue", transition_issue),
        ("add_comment", add_comment),
        ("get_project_info", get_project_info),
        ("get_sprint_issues", get_sprint_issues),
        ("bulk_update_issues", bulk_update_issues)
    ]

    # Ferramentas dos agentes CrewAI
    agent_tools = [
        ("analyze_delivery_intelligence", analyze_delivery_intelligence),
        ("assess_project_risks", assess_project_risks),
        ("analyze_team_performance", analyze_team_performance),
        ("check_project_health", check_project_health),
        ("detect_blockers", detect_blockers),
        ("track_velocity", track_velocity),
        ("analyze_sprint", analyze_sprint),
        ("optimize_process", optimize_process),
        ("general_jira_analysis", general_jira_analysis)
    ]

    print("\n📌 FERRAMENTAS BÁSICAS JIRA:")
    print("-" * 40)
    for name, func in basic_tools:
        doc = func.__doc__.split('\n')[1].strip() if func.__doc__ else "Sem descrição"
        print(f"  ✅ {name}: {doc}")

    print("\n🤖 FERRAMENTAS CREWAI AGENTS:")
    print("-" * 40)
    for name, func in agent_tools:
        doc = func.__doc__.split('\n')[1].strip() if func.__doc__ else "Sem descrição"
        print(f"  ✅ {name}: {doc}")

    print("\n📊 RESUMO:")
    print("-" * 40)
    print(f"  Total de ferramentas básicas: {len(basic_tools)}")
    print(f"  Total de ferramentas CrewAI: {len(agent_tools)}")
    print(f"  TOTAL GERAL: {len(basic_tools) + len(agent_tools)} ferramentas")

    # Testar uma ferramenta simples
    print("\n🧪 TESTE DE FUNCIONALIDADE:")
    print("-" * 40)
    try:
        result = get_project_info("SCRUM")
        if result.get("success"):
            print(f"  ✅ Projeto SCRUM encontrado")
            print(f"     - Nome: {result['project']['name']}")
            print(f"     - Total de issues: {result['statistics']['total_issues']}")
        else:
            print(f"  ❌ Erro: {result.get('error')}")
    except Exception as e:
        print(f"  ❌ Erro ao testar: {e}")

    # Testar análise de saúde
    print("\n🏥 TESTE DE HEALTH CHECK:")
    print("-" * 40)
    try:
        health = check_project_health("SCRUM")
        if health.get("success"):
            print(f"  ✅ Health Score: {health['health_score']}/100")
            print(f"     - Status: {health['health_status']}")
            for rec in health.get('recommendations', [])[:2]:
                print(f"     - {rec}")
        else:
            print(f"  ❌ Erro: {health.get('error')}")
    except Exception as e:
        print(f"  ❌ Erro ao testar: {e}")

    print("\n✨ Teste concluído!")
    print("=" * 60)

if __name__ == "__main__":
    test_tools()