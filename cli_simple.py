#!/usr/bin/env python3
"""
CLI Simplificado - JIRA TUI
Interface de linha de comando para TUI do JIRA
"""

import click
from rich.console import Console
from rich.panel import Panel
from rich import print as rprint

console = Console()


@click.group()
def cli():
    """🚀 JIRA TUI - Interface Simplificada"""
    rprint(Panel.fit(
        "[bold cyan]JIRA TUI[/bold cyan]\n"
        "[dim]Interface Terminal para JIRA[/dim]",
        border_style="cyan"
    ))


@cli.command()
def tui():
    """🖥️ Interface TUI interativa"""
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


@cli.command()
def test():
    """🔧 Testar conexão com JIRA"""
    import os
    from dotenv import load_dotenv
    from jira import JIRA

    load_dotenv()

    try:
        jira = JIRA(
            server=os.getenv('JIRA_URL'),
            basic_auth=(os.getenv('JIRA_USERNAME'), os.getenv('JIRA_API_TOKEN'))
        )

        # Testar conexão
        myself = jira.myself()
        console.print(f"[green]✅ Conectado como: {myself['displayName']}[/green]")
        console.print(f"   Email: {myself['emailAddress']}")

        # Listar projetos
        projects = jira.projects()
        console.print(f"\n[bold]Projetos disponíveis:[/bold]")
        for proj in projects[:5]:
            console.print(f"  • {proj.key}: {proj.name}")

    except Exception as e:
        console.print(f"[red]❌ Erro ao conectar: {e}[/red]")


@cli.command()
def status():
    """📊 Status do sistema"""
    import os
    from dotenv import load_dotenv

    load_dotenv()

    console.print("\n[bold]Configuração:[/bold]")
    console.print(f"  JIRA URL: {os.getenv('JIRA_URL', 'Não configurado')}")
    console.print(f"  Username: {os.getenv('JIRA_USERNAME', 'Não configurado')}")
    console.print(f"  API Token: {'***' if os.getenv('JIRA_API_TOKEN') else 'Não configurado'}")
    console.print(f"  Projeto: {os.getenv('JIRA_PROJECT_KEY', 'SCRUM')}")

    console.print("\n[bold]Comandos disponíveis:[/bold]")
    console.print("  • cli_simple.py tui    - Interface TUI interativa")
    console.print("  • cli_simple.py test   - Testar conexão")
    console.print("  • cli_simple.py status - Ver status")


if __name__ == '__main__':
    cli()