#!/usr/bin/env python3
"""
Acessar o Board SCRUM do JIRA usando as credenciais do projeto
"""

import os
from jira import JIRA
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

# Carregar variáveis de ambiente
load_dotenv()

console = Console()

def access_scrum_board():
    """Acessa o board SCRUM com as credenciais do .env"""

    # Credenciais do .env
    jira_url = os.getenv('JIRA_URL')
    jira_username = os.getenv('JIRA_USERNAME')
    jira_token = os.getenv('JIRA_API_TOKEN')
    project_key = os.getenv('JIRA_PROJECT_KEY')

    console.print(Panel.fit(
        f"[bold cyan]Conectando ao JIRA[/bold cyan]\n"
        f"URL: {jira_url}\n"
        f"Projeto: {project_key}\n"
        f"Board ID: 1",
        border_style="cyan"
    ))

    try:
        # Conectar ao JIRA
        jira = JIRA(
            server=jira_url,
            basic_auth=(jira_username, jira_token)
        )

        console.print("[green]✅ Conectado com sucesso![/green]\n")

        # Buscar informações do board
        board = jira.boards(projectKeyOrID=project_key)[0] if jira.boards(projectKeyOrID=project_key) else None

        if board:
            console.print(f"[bold]Board encontrado:[/bold] {board.name} (ID: {board.id})")

            # Buscar issues do projeto SCRUM
            issues = jira.search_issues(f'project={project_key}', maxResults=10)

            # Criar tabela de issues
            table = Table(title=f"Issues do Projeto {project_key}")
            table.add_column("Key", style="cyan")
            table.add_column("Summary", style="white")
            table.add_column("Status", style="yellow")
            table.add_column("Assignee", style="green")

            for issue in issues:
                assignee = issue.fields.assignee.displayName if issue.fields.assignee else "Unassigned"
                table.add_row(
                    issue.key,
                    issue.fields.summary[:50] + "..." if len(issue.fields.summary) > 50 else issue.fields.summary,
                    issue.fields.status.name,
                    assignee
                )

            console.print("\n", table)

            # Estatísticas
            console.print(f"\n[bold]📊 Estatísticas:[/bold]")
            console.print(f"Total de issues: {len(issues)}")

            # Contar por status
            status_count = {}
            for issue in issues:
                status = issue.fields.status.name
                status_count[status] = status_count.get(status, 0) + 1

            for status, count in status_count.items():
                console.print(f"  • {status}: {count}")

            # Link direto
            board_url = f"{jira_url}/jira/software/projects/{project_key}/boards/1"
            console.print(f"\n[bold]🔗 Link do Board:[/bold] [link]{board_url}[/link]")

        else:
            # Buscar todos os boards
            all_boards = jira.boards()
            console.print(f"\n[yellow]Board ID 1 não encontrado. Boards disponíveis:[/yellow]")
            for b in all_boards[:5]:
                console.print(f"  • {b.name} (ID: {b.id})")

        # Verificar as 5 issues criadas anteriormente (SCRUM-1 a SCRUM-5)
        console.print("\n[bold]📝 Issues criadas na migração:[/bold]")
        for i in range(1, 6):
            try:
                issue = jira.issue(f'SCRUM-{i}')
                console.print(f"  ✅ {issue.key}: {issue.fields.summary}")
            except:
                console.print(f"  ❌ SCRUM-{i}: Não encontrada")

        return True

    except Exception as e:
        console.print(f"[red]Erro ao conectar: {e}[/red]")
        return False


if __name__ == "__main__":
    console.print("[bold]🔍 Acessando Board SCRUM no JIRA[/bold]\n")

    if access_scrum_board():
        console.print("\n[bold green]✅ Acesso ao board confirmado![/bold green]")
        console.print("O sistema tem acesso total ao seu JIRA!")
    else:
        console.print("\n[bold red]❌ Falha ao acessar o board[/bold red]")