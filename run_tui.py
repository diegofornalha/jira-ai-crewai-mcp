#!/usr/bin/env python3
"""
Executar TUI (Terminal User Interface) do Jayrah
Interface interativa no terminal para navegação do JIRA
"""

import os
import sys
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
from rich import print as rprint
from jira import JIRA
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

console = Console()


class JayrahTUI:
    """Interface TUI simplificada do Jayrah"""

    def __init__(self):
        self.jira_url = os.getenv('JIRA_URL')
        self.jira_username = os.getenv('JIRA_USERNAME')
        self.jira_token = os.getenv('JIRA_API_TOKEN')
        self.project_key = os.getenv('JIRA_PROJECT_KEY', 'SCRUM')
        self.jira = None
        self.current_issue = None

    def connect(self):
        """Conectar ao JIRA"""
        try:
            self.jira = JIRA(
                server=self.jira_url,
                basic_auth=(self.jira_username, self.jira_token)
            )
            return True
        except Exception as e:
            console.print(f"[red]Erro ao conectar: {e}[/red]")
            return False

    def clear_screen(self):
        """Limpar tela"""
        os.system('clear' if os.name == 'posix' else 'cls')

    def show_header(self):
        """Mostrar header da TUI"""
        self.clear_screen()
        rprint(Panel.fit(
            "[bold cyan]🖥️ Jayrah TUI - JIRA Board Navigator[/bold cyan]\n"
            f"[dim]Projeto: {self.project_key} | URL: {self.jira_url}[/dim]",
            border_style="cyan"
        ))

    def show_main_menu(self):
        """Menu principal"""
        console.print("\n[bold]Menu Principal:[/bold]")
        console.print("  1. 📋 Ver Issues do Projeto")
        console.print("  2. 🔍 Buscar Issue Específica")
        console.print("  3. ➕ Criar Nova Issue")
        console.print("  4. 📊 Estatísticas do Board")
        console.print("  5. 🏃 Gerenciar Sprint")
        console.print("  6. 🔄 Atualizar Status de Issue")
        console.print("  7. 💬 Adicionar Comentário")
        console.print("  8. 🚪 Sair")
        console.print()

    def list_issues(self):
        """Listar issues do projeto"""
        self.show_header()
        console.print("\n[bold]📋 Issues do Projeto[/bold]\n")

        with console.status("Buscando issues..."):
            issues = self.jira.search_issues(f'project={self.project_key}', maxResults=20)

        if not issues:
            console.print("[yellow]Nenhuma issue encontrada[/yellow]")
            return

        table = Table(show_header=True)
        table.add_column("Key", style="cyan", width=10)
        table.add_column("Summary", style="white", width=50)
        table.add_column("Status", style="yellow", width=20)
        table.add_column("Assignee", style="green", width=20)

        for issue in issues:
            assignee = issue.fields.assignee.displayName if issue.fields.assignee else "Não atribuído"
            table.add_row(
                issue.key,
                issue.fields.summary[:47] + "..." if len(issue.fields.summary) > 47 else issue.fields.summary,
                issue.fields.status.name,
                assignee
            )

        console.print(table)

    def view_issue_detail(self):
        """Ver detalhes de uma issue"""
        self.show_header()
        issue_key = Prompt.ask("\n[cyan]Digite o key da issue (ex: SCRUM-1)[/cyan]")

        try:
            with console.status(f"Buscando {issue_key}..."):
                issue = self.jira.issue(issue_key)

            self.current_issue = issue

            # Mostrar detalhes
            console.print(f"\n[bold]📌 {issue.key}: {issue.fields.summary}[/bold]\n")

            details = Table(show_header=False, box=None)
            details.add_column("Campo", style="cyan", width=20)
            details.add_column("Valor", style="white")

            details.add_row("Status", issue.fields.status.name)
            details.add_row("Tipo", issue.fields.issuetype.name)
            details.add_row("Prioridade", getattr(issue.fields.priority, 'name', 'Não definida') if issue.fields.priority else 'Não definida')
            details.add_row("Reporter", issue.fields.reporter.displayName if issue.fields.reporter else "N/A")
            details.add_row("Assignee", issue.fields.assignee.displayName if issue.fields.assignee else "Não atribuído")
            details.add_row("Criada", issue.fields.created[:10])
            details.add_row("Atualizada", issue.fields.updated[:10])

            console.print(details)

            if issue.fields.description:
                console.print(f"\n[bold]Descrição:[/bold]\n{issue.fields.description[:500]}")

            # Mostrar comentários
            if issue.fields.comment.comments:
                console.print(f"\n[bold]Últimos Comentários:[/bold]")
                for comment in issue.fields.comment.comments[-3:]:
                    console.print(f"  • {comment.author.displayName}: {comment.body[:100]}...")

        except Exception as e:
            console.print(f"[red]Erro ao buscar issue: {e}[/red]")

    def create_issue(self):
        """Criar nova issue"""
        self.show_header()
        console.print("\n[bold]➕ Criar Nova Issue[/bold]\n")

        summary = Prompt.ask("[cyan]Título da issue[/cyan]")
        description = Prompt.ask("[cyan]Descrição[/cyan]", default="")
        issue_type = Prompt.ask("[cyan]Tipo[/cyan]", choices=["Task", "Bug", "Story"], default="Task")

        try:
            with console.status("Criando issue..."):
                new_issue = self.jira.create_issue(
                    project=self.project_key,
                    summary=summary,
                    description=description,
                    issuetype={'name': issue_type}
                )

            console.print(f"\n[green]✅ Issue criada com sucesso: {new_issue.key}[/green]")
            console.print(f"URL: {self.jira_url}/browse/{new_issue.key}")

        except Exception as e:
            console.print(f"[red]Erro ao criar issue: {e}[/red]")

    def show_statistics(self):
        """Mostrar estatísticas do board"""
        self.show_header()
        console.print("\n[bold]📊 Estatísticas do Board[/bold]\n")

        with console.status("Calculando estatísticas..."):
            issues = self.jira.search_issues(f'project={self.project_key}', maxResults=100)

        stats = {
            "Total": len(issues),
            "To Do": 0,
            "In Progress": 0,
            "Done": 0,
            "Blocked": 0
        }

        for issue in issues:
            status = issue.fields.status.name
            if "To Do" in status or "pendente" in status.lower():
                stats["To Do"] += 1
            elif "Progress" in status:
                stats["In Progress"] += 1
            elif "Done" in status or "Conclu" in status:
                stats["Done"] += 1

            if issue.fields.labels and "blocked" in issue.fields.labels:
                stats["Blocked"] += 1

        # Mostrar estatísticas
        stat_table = Table(title="Estatísticas do Projeto", show_header=False)
        stat_table.add_column("Métrica", style="cyan", width=20)
        stat_table.add_column("Valor", style="yellow", width=10)
        stat_table.add_column("Percentual", style="green", width=15)

        total = stats["Total"] if stats["Total"] > 0 else 1

        for key, value in stats.items():
            if key == "Total":
                stat_table.add_row(key, str(value), "100%")
            else:
                percent = f"{(value/total)*100:.1f}%"
                stat_table.add_row(key, str(value), percent)

        console.print(stat_table)

        # Gráfico de barras simples
        console.print("\n[bold]Distribuição:[/bold]")
        for key, value in stats.items():
            if key != "Total" and value > 0:
                bar = "█" * int((value/total) * 40)
                console.print(f"  {key:12} {bar} {value}")

    def update_issue_status(self):
        """Atualizar status de uma issue"""
        self.show_header()
        issue_key = Prompt.ask("\n[cyan]Digite o key da issue[/cyan]")

        try:
            issue = self.jira.issue(issue_key)
            transitions = self.jira.transitions(issue)

            console.print(f"\n[bold]Transições disponíveis para {issue_key}:[/bold]")
            for i, t in enumerate(transitions, 1):
                console.print(f"  {i}. {t['name']}")

            choice = Prompt.ask("\n[cyan]Escolha a transição (número)[/cyan]", choices=[str(i) for i in range(1, len(transitions)+1)])
            selected = transitions[int(choice)-1]

            with console.status(f"Atualizando status para '{selected['name']}'..."):
                self.jira.transition_issue(issue, selected['id'])

            console.print(f"[green]✅ Status atualizado com sucesso![/green]")

        except Exception as e:
            console.print(f"[red]Erro ao atualizar status: {e}[/red]")

    def run(self):
        """Executar TUI"""
        if not self.connect():
            console.print("[red]Não foi possível conectar ao JIRA[/red]")
            return

        while True:
            self.show_header()
            self.show_main_menu()

            choice = Prompt.ask("[cyan]Escolha uma opção[/cyan]", choices=["1", "2", "3", "4", "5", "6", "7", "8"])

            if choice == "1":
                self.list_issues()
            elif choice == "2":
                self.view_issue_detail()
            elif choice == "3":
                self.create_issue()
            elif choice == "4":
                self.show_statistics()
            elif choice == "5":
                console.print("\n[yellow]Gerenciamento de Sprint em desenvolvimento[/yellow]")
            elif choice == "6":
                self.update_issue_status()
            elif choice == "7":
                console.print("\n[yellow]Adicionar comentário em desenvolvimento[/yellow]")
            elif choice == "8":
                if Confirm.ask("\n[yellow]Deseja realmente sair?[/yellow]"):
                    console.print("\n[cyan]👋 Até logo![/cyan]")
                    break

            if choice != "8":
                input("\n[dim]Pressione ENTER para continuar...[/dim]")


def main():
    """Função principal"""
    try:
        console.print("[bold cyan]Iniciando Jayrah TUI...[/bold cyan]\n")

        # Verificar se as credenciais estão configuradas
        if not os.getenv('JIRA_URL'):
            console.print("[red]❌ Credenciais JIRA não configuradas no .env[/red]")
            return

        # Iniciar TUI
        tui = JayrahTUI()
        tui.run()

    except KeyboardInterrupt:
        console.print("\n\n[yellow]TUI interrompida pelo usuário[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Erro: {e}[/red]")


if __name__ == "__main__":
    main()