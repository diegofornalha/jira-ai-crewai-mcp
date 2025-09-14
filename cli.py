#!/usr/bin/env python3
"""
CLI Unificado - JIRA AI CrewAI MCP com Jayrah
Interface de linha de comando completa integrando todas as funcionalidades
"""

import click
import asyncio
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint
from rich.progress import Progress, SpinnerColumn, TextColumn
import json
from datetime import datetime

from core.enhanced_jira_service import EnhancedJiraService
from config import Settings

console = Console()


@click.group()
@click.pass_context
def cli(ctx):
    """🚀 JIRA AI CrewAI MCP - Sistema Inteligente Completo"""
    ctx.ensure_object(dict)
    ctx.obj['settings'] = Settings()
    ctx.obj['service'] = EnhancedJiraService(ctx.obj['settings'])

    rprint(Panel.fit(
        "[bold cyan]JIRA AI CrewAI MCP[/bold cyan]\n"
        "[dim]Sistema inteligente com Jayrah + CrewAI + GraphRAG[/dim]",
        border_style="cyan"
    ))


# ==================== Comandos JIRA ====================

@cli.group()
def jira():
    """📋 Operações JIRA avançadas"""
    pass


@jira.command()
@click.option('--project', '-p', required=True, help='Projeto JIRA')
@click.option('--summary', '-s', required=True, help='Resumo da issue')
@click.option('--description', '-d', help='Descrição')
@click.option('--type', '-t', default='Task', help='Tipo da issue')
@click.option('--priority', help='Prioridade')
@click.option('--ai-enrich', is_flag=True, help='Enriquecer com IA')
@click.pass_context
def create_issue(ctx, project, summary, description, type, priority, ai_enrich):
    """Criar nova issue no JIRA"""
    service = ctx.obj['service']

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task(f"Criando issue em {project}...", total=None)

        result = asyncio.run(service.create_issue(
            project_key=project,
            summary=summary,
            description=description or "",
            issue_type=type,
            priority=priority
        ))

        progress.update(task, completed=True)

    console.print(f"✅ Issue criada: [bold green]{result['key']}[/bold green]")
    console.print(f"   URL: {ctx.obj['settings'].jira_url}/browse/{result['key']}")


@jira.command()
@click.argument('issue_key')
@click.argument('transition')
@click.option('--comment', '-c', help='Comentário')
@click.option('--analyze', is_flag=True, help='Analisar impacto com IA')
@click.pass_context
def transition(ctx, issue_key, transition, comment, analyze):
    """Transicionar issue para novo status"""
    service = ctx.obj['service']

    result = asyncio.run(service.transition_issue(
        issue_key=issue_key,
        transition_name=transition,
        comment=comment
    ))

    console.print(f"✅ {issue_key} transicionada para [bold]{transition}[/bold]")

    if analyze and 'impact' in result:
        console.print("\n[bold]Análise de Impacto:[/bold]")
        console.print(result['impact'])


@jira.command()
@click.argument('query')
@click.option('--ai', is_flag=True, help='Usar IA para análise')
@click.option('--graphrag', is_flag=True, help='Incluir busca GraphRAG')
@click.option('--limit', '-l', default=10, help='Limite de resultados')
@click.pass_context
def search(ctx, query, ai, graphrag, limit):
    """Buscar issues com inteligência"""
    service = ctx.obj['service']

    with console.status("Buscando..."):
        result = asyncio.run(service.intelligent_search(
            query=query,
            use_ai=ai,
            use_graphrag=graphrag
        ))

    # Exibir resultados em tabela
    table = Table(title=f"Resultados para: {query}")
    table.add_column("Fonte", style="cyan")
    table.add_column("Tipo", style="magenta")
    table.add_column("Resultado", style="white")

    for item in result['results'][:limit]:
        table.add_row(
            item['source'],
            item['type'],
            str(item['data'])[:100] + "..."
        )

    console.print(table)

    if ai and 'ai_insights' in result:
        console.print("\n[bold]Insights da IA:[/bold]")
        console.print(result['ai_insights'])


# ==================== Comandos Sprint ====================

@cli.group()
def sprint():
    """🏃 Gerenciamento inteligente de sprints"""
    pass


@sprint.command()
@click.argument('sprint_name')
@click.option('--action', '-a',
              type=click.Choice(['analyze', 'create', 'start', 'complete']),
              default='analyze',
              help='Ação a executar')
@click.pass_context
def manage(ctx, sprint_name, action):
    """Gerenciar sprint com IA"""
    service = ctx.obj['service']

    with console.status(f"Executando {action} no sprint {sprint_name}..."):
        result = asyncio.run(service.smart_sprint_management(
            sprint_name=sprint_name,
            action=action
        ))

    if action == 'analyze':
        console.print(Panel(
            f"[bold]Análise do Sprint {sprint_name}[/bold]\n\n"
            f"Status: {result.get('status', 'N/A')}\n"
            f"Velocity: {result.get('velocity', 'N/A')}\n"
            f"Riscos: {len(result.get('risks', []))}\n",
            title="📊 Análise",
            border_style="green"
        ))

        if 'recommendations' in result:
            console.print("\n[bold]Recomendações:[/bold]")
            for rec in result['recommendations']:
                console.print(f"  • {rec}")

    elif action == 'create':
        console.print(f"✅ Sprint {sprint_name} criado com sucesso")

    elif action == 'start':
        if result.get('started'):
            console.print(f"🚀 Sprint {sprint_name} iniciado!")
        else:
            console.print(f"⚠️ Sprint não pode ser iniciado. Blockers:")
            for blocker in result.get('blockers', []):
                console.print(f"  • {blocker}")

    elif action == 'complete':
        console.print(f"✅ Sprint {sprint_name} completado!")
        if 'retrospective' in result:
            console.print("\n[bold]Retrospectiva:[/bold]")
            console.print(result['retrospective'])


# ==================== Comandos Board ====================

@cli.group()
def board():
    """📊 Análise inteligente de boards"""
    pass


@board.command()
@click.argument('board_name')
@click.option('--type', '-t',
              type=click.Choice(['comprehensive', 'risks', 'velocity']),
              default='comprehensive',
              help='Tipo de análise')
@click.pass_context
def analyze(ctx, board_name, type):
    """Analisar board com múltiplos agentes"""
    service = ctx.obj['service']

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task(f"Analisando board {board_name}...", total=None)

        result = asyncio.run(service.board_intelligence(
            board_name=board_name,
            analysis_type=type
        ))

        progress.update(task, completed=True)

    # Exibir dashboard
    console.print(Panel(
        f"[bold]Board: {board_name}[/bold]\n"
        f"Total Issues: {result['total_issues']}\n"
        f"Health Score: {result['metrics']['health_score']:.1f}%\n"
        f"Completion Rate: {result['metrics']['completion_rate']:.1f}%\n"
        f"Blocked: {result['metrics']['blocked']}",
        title="📊 Dashboard",
        border_style="blue"
    ))

    if 'recommendations' in result:
        console.print("\n[bold]Recomendações:[/bold]")
        for i, rec in enumerate(result['recommendations'], 1):
            console.print(f"  {i}. {rec}")


# ==================== Comandos IA ====================

@cli.group()
def ai():
    """🤖 Operações de IA e análise"""
    pass


@ai.command()
@click.argument('query')
@click.option('--project', '-p', help='Contexto do projeto')
@click.option('--agent', '-a',
              type=click.Choice([
                  'delivery_intelligence',
                  'risk_assessment',
                  'team_analysis',
                  'project_health'
              ]),
              help='Agente específico')
@click.pass_context
def analyze(ctx, query, project, agent):
    """Análise com agentes CrewAI"""
    service = ctx.obj['service']

    console.print(f"🤖 Analisando: [italic]{query}[/italic]")

    with console.status("Processando com IA..."):
        result = asyncio.run(service.crew.analyze_with_crew(
            query=query,
            context={'project_key': project} if project else None,
            agent_role=agent
        ))

    console.print(Panel(
        result.get('analysis', 'Sem análise disponível'),
        title=f"Análise por {agent or 'IA'}",
        border_style="yellow"
    ))


@ai.command()
@click.argument('query')
@click.option('--limit', '-l', default=10, help='Limite de resultados')
@click.pass_context
def search_knowledge(ctx, query, limit):
    """Buscar no conhecimento com GraphRAG"""
    service = ctx.obj['service']

    with console.status("Buscando conhecimento..."):
        result = asyncio.run(service.graphrag.hybrid_search(
            query=query,
            max_results=limit
        ))

    console.print(f"\n[bold]Resultados para: {query}[/bold]")
    for i, item in enumerate(result[:limit], 1):
        console.print(f"\n{i}. {item.get('title', 'Sem título')}")
        console.print(f"   {item.get('summary', '')[:200]}...")


# ==================== Comandos TUI ====================

@cli.command()
@click.option('--board', '-b', help='Board específico')
@click.pass_context
def tui(ctx, board):
    """🖥️ Interface TUI interativa (Jayrah)"""
    # Usar a TUI simplificada que já funciona
    from run_tui import JayrahTUI

    try:
        console.print("[bold cyan]Iniciando Jayrah TUI...[/bold cyan]\n")

        # Iniciar TUI
        tui_app = JayrahTUI()
        tui_app.run()

    except KeyboardInterrupt:
        console.print("\n\n[yellow]TUI interrompida pelo usuário[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Erro: {e}[/red]")


# ==================== Comandos Sistema ====================

@cli.command()
@click.pass_context
def status(ctx):
    """📊 Status do sistema"""
    service = ctx.obj['service']

    health = asyncio.run(service.health_check())

    table = Table(title="Status do Sistema")
    table.add_column("Componente", style="cyan")
    table.add_column("Status", style="green")

    for component, status in health['components'].items():
        table.add_row(component, status)

    console.print(table)

    console.print("\n[bold]Capacidades:[/bold]")
    for cap in health['capabilities']:
        console.print(f"  ✓ {cap}")


@cli.command()
@click.pass_context
def interactive(ctx):
    """💬 Modo interativo"""
    console.print("[bold cyan]Modo Interativo[/bold cyan]")
    console.print("Digite 'help' para comandos ou 'exit' para sair\n")

    service = ctx.obj['service']

    while True:
        try:
            query = console.input("[bold]> [/bold]")

            if query.lower() in ['exit', 'quit', 'q']:
                break

            if query.lower() == 'help':
                console.print("""
Comandos disponíveis:
  search <query>     - Buscar issues
  analyze <query>    - Analisar com IA
  create <summary>   - Criar issue
  sprint <name>      - Analisar sprint
  board <name>       - Analisar board
  exit               - Sair
                """)
                continue

            # Processar query com IA
            with console.status("Processando..."):
                result = asyncio.run(service.crew.analyze_with_crew(query))

            console.print(result.get('analysis', 'Sem resposta'))

        except KeyboardInterrupt:
            break
        except Exception as e:
            console.print(f"[red]Erro: {e}[/red]")

    console.print("\n👋 Até logo!")


if __name__ == '__main__':
    cli()