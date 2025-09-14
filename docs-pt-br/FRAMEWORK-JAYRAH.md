# 🚀 Framework Jayrah - Documentação Completa

**Framework avançado para interação com Jira, incluindo API, criação de issues, UI e integrações MCP**

## 📋 Visão Geral

O Framework Jayrah é uma suite completa de ferramentas Python para interação avançada com Jira, oferecendo:

- 🔌 **API Cliente** robusto e extensível
- ➕ **Criação Inteligente** de issues com templates
- 🎨 **Interfaces Ricas** (Terminal e Web)
- 🖥️ **CLI Poderoso** para automação
- 🔗 **Integração MCP** para IA contextual

## 🔌 Jayrah API (`core/jayrah_api/`)

### Arquitetura

```
jayrah_api/
├── auth.py              # Autenticação e tokens
├── formatters.py        # Formatação de dados
├── jira_client.py       # Cliente principal
└── request_handler.py   # Gerenciamento de requisições
```

### JiraClient - Cliente Principal

```python
from core.jayrah_api import JiraClient

class JiraClient:
    """Cliente Jira avançado com funcionalidades estendidas"""

    def __init__(self, domain: str, email: str, api_token: str):
        self.auth = JiraAuth(domain, email, api_token)
        self.handler = RequestHandler(self.auth)
        self.formatter = DataFormatter()
```

#### Funcionalidades Principais

##### 1. Busca Avançada
```python
async def buscar_issues(
    self,
    jql: str = None,
    projeto: str = None,
    campos: List[str] = None,
    max_results: int = 100
) -> List[Issue]:
    """
    Busca issues com JQL avançado

    Exemplos:
        # Buscar todas issues de um projeto
        await client.buscar_issues(projeto="DKA")

        # Busca com JQL customizado
        await client.buscar_issues(
            jql="project = DKA AND status = 'In Progress'"
        )

        # Buscar campos específicos
        await client.buscar_issues(
            projeto="DKA",
            campos=["summary", "description", "assignee"]
        )
    """
```

##### 2. Operações em Lote
```python
async def atualizar_bulk(
    self,
    updates: List[Dict]
) -> BatchResult:
    """
    Atualiza múltiplas issues simultaneamente

    Exemplo:
        updates = [
            {"key": "DKA-123", "fields": {"status": "Done"}},
            {"key": "DKA-124", "fields": {"assignee": "john@example.com"}}
        ]
        result = await client.atualizar_bulk(updates)
    """
```

##### 3. Análise de Dados
```python
async def analisar_projeto(self, projeto: str) -> ProjectAnalysis:
    """
    Análise completa do projeto

    Retorna:
        - Estatísticas gerais
        - Distribuição por status
        - Velocidade
        - Tendências
    """
```

### Autenticação (`auth.py`)

```python
class JiraAuth:
    """Gerenciamento de autenticação Jira"""

    def __init__(self, domain: str, email: str, api_token: str):
        self.domain = self._validate_domain(domain)
        self.email = email
        self.api_token = api_token
        self._session = None

    @property
    def headers(self) -> Dict:
        """Headers para requisições"""
        return {
            "Authorization": f"Basic {self._get_auth_string()}",
            "Accept": "application/json",
            "Content-Type": "application/json"
        }

    async def test_connection(self) -> bool:
        """Testa conexão com Jira"""
        try:
            response = await self._session.get(
                f"{self.base_url}/rest/api/3/myself"
            )
            return response.status_code == 200
        except:
            return False
```

### Formatadores (`formatters.py`)

```python
class DataFormatter:
    """Formatação e transformação de dados Jira"""

    def format_issue(self, raw_issue: Dict) -> Issue:
        """Formata issue raw do Jira para objeto Python"""

    def format_for_display(self, issue: Issue) -> str:
        """Formata issue para exibição"""

    def to_markdown(self, issues: List[Issue]) -> str:
        """Converte issues para Markdown"""

    def to_csv(self, issues: List[Issue]) -> str:
        """Exporta issues para CSV"""

    def to_json(self, issues: List[Issue]) -> str:
        """Serializa issues para JSON"""
```

---

## ➕ Jayrah Create (`core/jayrah_create/`)

### Arquitetura

```
jayrah_create/
├── create.py           # Lógica de criação
├── defaults.py         # Valores e templates padrão
└── template_loader.py  # Carregador de templates
```

### IssueCreator - Criação Inteligente

```python
from core.jayrah_create import IssueCreator

creator = IssueCreator(jira_client)
```

#### Templates Predefinidos

```python
# defaults.py
ISSUE_TEMPLATES = {
    "bug": {
        "issuetype": "Bug",
        "priority": "High",
        "labels": ["bug", "needs-triage"],
        "components": ["Backend"],
        "description": """
        *Descrição do Bug:*
        [Descreva o comportamento incorreto]

        *Passos para Reproduzir:*
        1.
        2.
        3.

        *Comportamento Esperado:*
        [O que deveria acontecer]

        *Comportamento Atual:*
        [O que está acontecendo]

        *Ambiente:*
        - OS:
        - Browser:
        - Version:
        """
    },

    "feature": {
        "issuetype": "Story",
        "priority": "Medium",
        "labels": ["feature", "enhancement"],
        "description": """
        *User Story:*
        Como [tipo de usuário]
        Eu quero [funcionalidade]
        Para que [benefício]

        *Critérios de Aceitação:*
        - [ ] Critério 1
        - [ ] Critério 2
        - [ ] Critério 3

        *Notas Técnicas:*
        [Considerações técnicas]
        """
    },

    "task": {
        "issuetype": "Task",
        "priority": "Medium",
        "labels": ["task"],
        "description": """
        *Objetivo:*
        [Descrever o que precisa ser feito]

        *Tarefas:*
        - [ ] Subtarefa 1
        - [ ] Subtarefa 2
        - [ ] Subtarefa 3

        *Definition of Done:*
        - [ ] Código revisado
        - [ ] Testes escritos
        - [ ] Documentação atualizada
        """
    }
}
```

#### Criação com Template

```python
async def criar_issue_com_template(
    self,
    tipo: str,
    projeto: str,
    summary: str,
    **campos_extras
) -> str:
    """
    Cria issue usando template predefinido

    Exemplo:
        issue_key = await creator.criar_issue_com_template(
            tipo="bug",
            projeto="DKA",
            summary="Erro na autenticação OAuth",
            assignee="john@example.com",
            sprint="Sprint 23"
        )
    """
    # Carregar template
    template = self.templates.get(tipo)

    # Mesclar com campos extras
    fields = {**template, **campos_extras}
    fields['summary'] = summary
    fields['project'] = {'key': projeto}

    # Validar campos
    self.validar_campos(fields)

    # Criar issue
    return await self.jira_client.create_issue(fields)
```

#### Criação em Lote

```python
async def criar_multiplas_issues(
    self,
    issues_data: List[Dict]
) -> List[str]:
    """
    Cria múltiplas issues de uma vez

    Exemplo:
        issues = [
            {"tipo": "task", "summary": "Setup CI/CD"},
            {"tipo": "task", "summary": "Write tests"},
            {"tipo": "task", "summary": "Update docs"}
        ]

        keys = await creator.criar_multiplas_issues(issues)
    """
```

#### Validação Inteligente

```python
def validar_campos(self, fields: Dict) -> bool:
    """
    Valida campos antes da criação

    Verifica:
        - Campos obrigatórios
        - Tipos de dados
        - Valores permitidos
        - Regras de negócio
    """
    # Validar campos obrigatórios
    obrigatorios = ['summary', 'project', 'issuetype']
    for campo in obrigatorios:
        if campo not in fields:
            raise ValueError(f"Campo obrigatório faltando: {campo}")

    # Validar tipos
    if 'priority' in fields:
        if fields['priority'] not in ['Highest', 'High', 'Medium', 'Low', 'Lowest']:
            raise ValueError(f"Prioridade inválida: {fields['priority']}")

    return True
```

---

## 🎨 Jayrah UI (`core/jayrah_ui/`)

### Arquitetura

```
jayrah_ui/
├── boards.py          # Visualização de boards
├── issues.py          # Gestão de issues
├── shared_helpers.py  # Helpers compartilhados
├── tui/              # Terminal UI
│   ├── app.py        # App principal TUI
│   ├── components.py # Componentes Rich/Textual
│   └── themes.py     # Temas e estilos
└── web/              # Web UI
    ├── app.py        # App Streamlit principal
    ├── pages/        # Páginas da aplicação
    └── components/   # Componentes reutilizáveis
```

### Terminal UI (TUI)

#### Aplicação Rich/Textual

```python
# tui/app.py
from textual.app import App
from textual.widgets import Header, Footer, Tree
from rich.console import Console

class JayrahTUI(App):
    """Interface terminal rica para Jira"""

    async def on_mount(self) -> None:
        """Inicializa a interface"""
        await self.load_projects()
        await self.load_current_sprint()

    async def action_search(self) -> None:
        """Abre diálogo de busca"""
        query = await self.input_dialog("Buscar issues:")
        results = await self.jira.search(query)
        self.display_results(results)
```

#### Componentes TUI

```python
# tui/components.py

class IssueTree(Tree):
    """Árvore de issues organizadas"""

    def populate_tree(self, issues: List[Issue]):
        """Popula árvore com issues"""
        for issue in issues:
            node = self.root.add(f"[bold]{issue.key}[/] {issue.summary}")
            node.add(f"Status: {issue.status}")
            node.add(f"Assignee: {issue.assignee}")

class SprintBoard(Widget):
    """Visualização de board do sprint"""

    def render(self) -> Panel:
        """Renderiza board com colunas"""
        columns = ["To Do", "In Progress", "Review", "Done"]
        return self.create_columns(columns)

class MetricsDashboard(Widget):
    """Dashboard de métricas"""

    def render(self) -> Group:
        """Renderiza métricas"""
        return Group(
            self.velocity_chart(),
            self.burndown_chart(),
            self.team_stats()
        )
```

### Web UI (FastAPI)

#### Servidor Principal

```python
# web/server.py
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from jayrah.ui.tui.base import JayrahAppMixin

app = FastAPI()

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class WebAppState(JayrahAppMixin):
    """Interface web com FastAPI"""

    def __init__(self):
        self.init_session_state()
        self.setup_sidebar()

    def init_session_state(self):
        """Inicializa estado da sessão"""
        if 'jira_client' not in st.session_state:
            st.session_state.jira_client = self.create_client()

@app.get("/api/issues")
async def get_issues(q: Optional[str] = Query(None)):
    """API para buscar issues"""
    issues = state.get_issues()
    if q:
        issues = filter_issues_by_text(issues, q)
    return {"issues": issues}

@app.get("/api/board")
async def get_board(board_id: str):
    """API para obter dados do board"""
    return state.get_board_data(board_id)

@app.get("/")
async def root():
    """Página principal"""
    return FileResponse("static/index.html")
```

#### Endpoints da API

```python
# Rotas principais do FastAPI

@app.post("/api/create_issue")
async def create_issue(issue_data: dict):
    """Criar nova issue via API"""
    result = state.create_issue(issue_data)
    return {"success": True, "key": result}

@app.put("/api/update_issue/{issue_key}")
async def update_issue(issue_key: str, update_data: dict):
    """Atualizar issue existente"""
    result = state.update_issue(issue_key, update_data)
    return {"success": True, "updated": result}

@app.get("/api/search")
async def search_issues(jql: str):
    """Buscar issues com JQL"""
    results = state.search_jql(jql)
    return {"results": results, "count": len(results)}
```

#### Frontend Estático

```html
<!-- static/index.html -->
<!DOCTYPE html>
<html>
<head>
    <title>Jayrah - Jira Intelligence</title>
    <link rel="stylesheet" href="/static/styles.css">
</head>
<body>
    <div id="app">
        <!-- Interface web com JavaScript -->
        <div class="dashboard">
            <h1>🎯 Jayrah Dashboard</h1>
            <div id="issues-container"></div>
            <div id="charts-container"></div>
        </div>
    </div>
    <script src="/static/app.js"></script>
</body>
</html>
```

```javascript
// static/app.js
async function loadIssues() {
    const response = await fetch('/api/issues');
    const data = await response.json();
    renderIssues(data.issues);
}

async function searchIssues(query) {
    const response = await fetch(`/api/search?jql=${query}`);
    const data = await response.json();
    renderResults(data.results);
}
```

---

## 🖥️ Jayrah Commands (`core/jayrah_commands/`)

### CLI Principal

```python
# jayrah_commands/cli.py
import click
from rich.console import Console

console = Console()

@click.group()
def cli():
    """Jayrah CLI - Ferramenta de linha de comando para Jira"""
    pass

@cli.command()
@click.option('--projeto', '-p', required=True)
@click.option('--jql', '-q', default=None)
@click.option('--format', '-f', type=click.Choice(['table', 'json', 'csv']))
def buscar(projeto, jql, format):
    """Busca issues no Jira"""

    with console.status("[bold green]Buscando issues..."):
        client = get_jira_client()
        issues = client.buscar_issues(projeto=projeto, jql=jql)

    if format == 'table':
        exibir_tabela(issues)
    elif format == 'json':
        print(json.dumps(issues, indent=2))
    elif format == 'csv':
        exportar_csv(issues)

@cli.command()
@click.option('--tipo', '-t', type=click.Choice(['bug', 'feature', 'task']))
@click.option('--projeto', '-p', required=True)
@click.option('--summary', '-s', prompt=True)
def criar(tipo, projeto, summary):
    """Cria nova issue"""

    creator = IssueCreator(get_jira_client())

    with console.status("[bold green]Criando issue..."):
        key = creator.criar_issue_com_template(
            tipo=tipo,
            projeto=projeto,
            summary=summary
        )

    console.print(f"[green]✓ Issue criada: {key}[/]")

@cli.command()
def monitor():
    """Monitora atividades em tempo real"""

    from jayrah_commands.monitor import ActivityMonitor

    monitor = ActivityMonitor()
    monitor.start()
```

### Comandos Avançados

```python
# jayrah_commands/advanced.py

@cli.group()
def analise():
    """Comandos de análise"""
    pass

@analise.command()
@click.argument('projeto')
def velocidade(projeto):
    """Analisa velocidade do projeto"""
    analyzer = VelocityAnalyzer()
    result = analyzer.analyze(projeto)
    display_velocity_report(result)

@analise.command()
@click.argument('sprint_id')
def burndown(sprint_id):
    """Gera burndown do sprint"""
    generator = BurndownGenerator()
    chart = generator.generate(sprint_id)
    chart.show()

@analise.command()
@click.argument('projeto')
@click.option('--export', '-e', type=click.Path())
def riscos(projeto, export):
    """Analisa riscos do projeto"""
    analyzer = RiskAnalyzer()
    risks = analyzer.analyze(projeto)

    if export:
        save_report(risks, export)
    else:
        display_risks(risks)
```

---

## 🔗 Jayrah MCP (`core/jayrah_mcp/`)

### Integração com Model Context Protocol

```python
# jayrah_mcp/integration.py

class JayrahMCPServer:
    """Servidor MCP para expor funcionalidades Jayrah"""

    def __init__(self):
        self.jira_client = JiraClient()
        self.tools = self._register_tools()

    def _register_tools(self) -> List[Tool]:
        """Registra ferramentas MCP"""
        return [
            Tool(
                name="jira_search",
                description="Busca issues no Jira",
                parameters={
                    "jql": "string",
                    "max_results": "integer"
                },
                handler=self.handle_search
            ),
            Tool(
                name="jira_create",
                description="Cria nova issue",
                parameters={
                    "tipo": "string",
                    "summary": "string",
                    "description": "string"
                },
                handler=self.handle_create
            ),
            Tool(
                name="jira_analyze",
                description="Analisa projeto",
                parameters={
                    "projeto": "string",
                    "tipo_analise": "string"
                },
                handler=self.handle_analyze
            )
        ]

    async def handle_search(self, params: Dict) -> Dict:
        """Processa busca via MCP"""
        issues = await self.jira_client.buscar_issues(
            jql=params.get('jql'),
            max_results=params.get('max_results', 50)
        )
        return {"issues": issues}

    async def handle_create(self, params: Dict) -> Dict:
        """Processa criação via MCP"""
        creator = IssueCreator(self.jira_client)
        key = await creator.criar_issue_com_template(**params)
        return {"created": key}

    async def handle_analyze(self, params: Dict) -> Dict:
        """Processa análise via MCP"""
        analyzer = ProjectAnalyzer(self.jira_client)
        result = await analyzer.analyze(
            params['projeto'],
            params.get('tipo_analise', 'completa')
        )
        return {"analysis": result}
```

### Cliente MCP

```python
# jayrah_mcp/client.py

class JayrahMCPClient:
    """Cliente para consumir ferramentas Jayrah via MCP"""

    def __init__(self, server_url: str):
        self.server_url = server_url
        self.session = aiohttp.ClientSession()

    async def buscar_issues(self, jql: str) -> List[Issue]:
        """Busca issues via MCP"""
        response = await self.call_tool(
            "jira_search",
            {"jql": jql}
        )
        return response['issues']

    async def criar_issue(self, **kwargs) -> str:
        """Cria issue via MCP"""
        response = await self.call_tool(
            "jira_create",
            kwargs
        )
        return response['created']

    async def analisar_projeto(
        self,
        projeto: str,
        tipo: str = "completa"
    ) -> Dict:
        """Analisa projeto via MCP"""
        response = await self.call_tool(
            "jira_analyze",
            {"projeto": projeto, "tipo_analise": tipo}
        )
        return response['analysis']

    async def call_tool(self, tool_name: str, params: Dict) -> Dict:
        """Chama ferramenta MCP"""
        async with self.session.post(
            f"{self.server_url}/tools/{tool_name}",
            json=params
        ) as response:
            return await response.json()
```

---

## 📊 Casos de Uso Práticos

### 1. Automação de Sprint Planning

```python
async def planejar_sprint(projeto: str, sprint_name: str):
    """Automatiza planning do sprint"""

    # Buscar backlog
    backlog = await client.buscar_issues(
        jql=f"project = {projeto} AND status = 'Backlog' ORDER BY priority DESC"
    )

    # Analisar capacidade
    capacidade = await analyzer.calcular_capacidade_equipe()

    # Selecionar issues
    issues_selecionadas = selector.selecionar_para_sprint(
        backlog,
        capacidade
    )

    # Criar sprint
    sprint_id = await client.criar_sprint(sprint_name)

    # Mover issues
    await client.mover_para_sprint(issues_selecionadas, sprint_id)

    return {
        "sprint_id": sprint_id,
        "issues": len(issues_selecionadas),
        "pontos": sum(i.story_points for i in issues_selecionadas)
    }
```

### 2. Relatório Automático

```python
async def gerar_relatorio_semanal(projeto: str):
    """Gera relatório semanal automático"""

    relatorio = {
        "periodo": "última semana",
        "projeto": projeto,
        "metricas": {}
    }

    # Coletar métricas
    relatorio["metricas"]["issues_criadas"] = await contar_issues_criadas()
    relatorio["metricas"]["issues_fechadas"] = await contar_issues_fechadas()
    relatorio["metricas"]["velocidade"] = await calcular_velocidade()
    relatorio["metricas"]["bugs"] = await contar_bugs()

    # Análise de riscos
    relatorio["riscos"] = await analyzer.identificar_riscos()

    # Gerar visualizações
    graficos = await gerar_graficos(relatorio)

    # Enviar por email
    await enviar_relatorio(relatorio, graficos)

    return relatorio
```

### 3. Integração com CI/CD

```python
async def criar_release_notes(version: str):
    """Cria release notes automáticas"""

    # Buscar issues da versão
    issues = await client.buscar_issues(
        jql=f"fixVersion = {version}"
    )

    # Categorizar
    features = [i for i in issues if i.type == "Story"]
    bugs = [i for i in issues if i.type == "Bug"]
    improvements = [i for i in issues if i.type == "Improvement"]

    # Gerar markdown
    release_notes = gerar_markdown_release_notes(
        version,
        features,
        bugs,
        improvements
    )

    # Criar página Confluence
    await confluence.criar_pagina(
        title=f"Release Notes - {version}",
        content=release_notes
    )

    return release_notes
```

---

**O Framework Jayrah oferece uma solução completa e extensível para interação avançada com Jira, desde APIs robustas até interfaces ricas e automação inteligente.**