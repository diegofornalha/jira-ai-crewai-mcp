# 🏗️ Arquitetura Python - Jira AI CrewAI MCP

**Versão**: 2.0.0 - Edição Python
**Status**: 🟢 Produção
**Última Atualização**: Setembro 2025

## 📋 Visão Geral

O **Jira AI CrewAI MCP** é um sistema inteligente de análise e gestão de projetos Jira, construído inteiramente em Python, integrando:

- **🤖 Claude Code SDK** com memória Neo4j MCP
- **🧠 CrewAI** para orquestração de agentes IA
- **📊 Neo4j GraphRAG** para inteligência de conhecimento
- **🎯 Framework Jayrah** para interação avançada com Jira
- **🚀 FastAPI** para APIs REST e interface web de alta performance

## 🗂️ Estrutura do Projeto

```
jira-ai-crewai-mcp/
├── core/                           # 💡 Núcleo do Sistema
│   ├── claude_service.py          # Serviço Claude com MCP Neo4j
│   ├── crew_service.py            # Orquestração CrewAI
│   ├── enhanced_jira_service.py   # Serviço Jira aprimorado
│   ├── graphrag_service.py        # GraphRAG e embeddings
│   ├── neo4j_service.py           # Gestão do grafo Neo4j
│   ├── health_monitor.py          # Monitoramento de saúde
│   └── utils.py                   # Utilitários compartilhados
│
├── core/jayrah_api/               # 🔌 API Jira
│   ├── auth.py                    # Autenticação Jira
│   ├── formatters.py              # Formatadores de dados
│   ├── jira_client.py             # Cliente Jira principal
│   └── request_handler.py         # Gerenciador de requisições
│
├── core/jayrah_create/            # ➕ Criação de Issues
│   ├── create.py                  # Lógica de criação
│   ├── defaults.py                # Valores padrão
│   └── template_loader.py         # Carregador de templates
│
├── core/jayrah_ui/                # 🎨 Interface de Usuário
│   ├── boards.py                  # Visualização de boards
│   ├── issues.py                  # Gestão de issues
│   ├── shared_helpers.py          # Helpers compartilhados
│   ├── tui/                       # Terminal UI (Rich/Textual)
│   └── web/                       # Web UI (FastAPI)
│       ├── server.py              # Servidor FastAPI
│       ├── static/                # Arquivos estáticos
│       └── templates/             # Templates HTML
│
├── core/jayrah_commands/          # 🖥️ CLI Commands
│   └── [comandos CLI]             # Comandos de terminal
│
├── core/jayrah_mcp/               # 🔗 Integração MCP
│   └── [integrações MCP]          # Model Context Protocol
│
├── crewai-service/                # 🤖 Serviço CrewAI
│   ├── agents/                    # Definições de agentes
│   ├── tasks/                     # Tarefas automatizadas
│   └── workflows/                 # Fluxos de trabalho
│
├── tests/                         # 🧪 Testes
│   ├── test_*.py                  # Arquivos de teste
│   └── conftest.py                # Configuração pytest
│
├── tests/                         # 🧪 Testes
│   ├── unit/                      # Testes unitários
│   ├── integration/               # Testes de integração
│   └── e2e/                       # Testes end-to-end
│
├── config/                        # ⚙️ Configurações
│   ├── settings.py                # Configurações centralizadas
│   └── .env.example               # Exemplo de variáveis
│
└── docs-pt-br/                    # 📚 Documentação
    └── [esta documentação]
```

## 🔧 Componentes Principais

### 1. Claude Service (claude_service.py)
**Integração com Claude Code SDK + MCP Neo4j**

```python
class ClaudeService:
    """Serviço Claude com memória Neo4j MCP"""

    def __init__(self, settings: Settings):
        # Inicializa com ferramentas MCP
        self.options = ClaudeCodeOptions(
            allowed_tools=settings.get_mcp_tools(),
            streaming=True
        )

    async def query_with_memory(self, prompt: str) -> str:
        """Consulta com contexto de memória"""
        # 1. Busca contexto no Neo4j
        # 2. Enriquece prompt
        # 3. Processa com Claude
        # 4. Salva na memória
```

**Características:**
- ✅ Memória persistente via Neo4j MCP
- ✅ Contexto de conversação mantido
- ✅ Ferramentas MCP integradas
- ✅ Streaming de respostas

### 2. CrewAI Service (crew_service.py)
**Orquestração de Agentes Inteligentes**

```python
class CrewService:
    """Orquestração de agentes CrewAI"""

    agents = {
        "analista": Agent(role="Analista de Dados"),
        "desenvolvedor": Agent(role="Desenvolvedor"),
        "gerente": Agent(role="Gerente de Projetos"),
        "qa": Agent(role="Engenheiro de QA")
    }

    async def executar_analise(self, projeto: str):
        """Executa análise multi-agente"""
        crew = Crew(
            agents=[self.agents["analista"], self.agents["qa"]],
            tasks=self.criar_tarefas(projeto)
        )
        return await crew.kickoff()
```

**Agentes Disponíveis:**
- 📊 **Analista de Dados**: Análise de métricas e tendências
- 💻 **Desenvolvedor**: Análise técnica e sugestões de código
- 📋 **Gerente de Projetos**: Planejamento e riscos
- 🔍 **Engenheiro de QA**: Qualidade e testes

### 3. GraphRAG Service (graphrag_service.py)
**Inteligência de Grafo com Embeddings**

```python
class GraphRAGService:
    """Busca semântica e análise de grafo"""

    async def buscar_semantico(self, query: str, top_k: int = 10):
        """Busca por similaridade vetorial"""
        embedding = self.gerar_embedding(query)
        return self.neo4j.buscar_similares(embedding, top_k)

    async def analisar_padroes(self, projeto: str):
        """Detecta padrões no grafo"""
        return self.neo4j.detectar_padroes(projeto)
```

**Capacidades:**
- 🔍 Busca semântica com embeddings
- 🕸️ Análise de relacionamentos
- 📈 Detecção de padrões
- 🎯 Recomendações baseadas em grafo

### 4. Framework Jayrah
**Suite Completa para Interação com Jira**

#### Jayrah API (`jayrah_api/`)
```python
class JiraClient:
    """Cliente Jira aprimorado"""

    async def buscar_issues(self, jql: str):
        """Busca avançada com JQL"""

    async def criar_issue(self, dados: dict):
        """Criação inteligente de issues"""

    async def atualizar_bulk(self, issues: list):
        """Atualização em massa"""
```

#### Jayrah Create (`jayrah_create/`)
```python
class IssueCreator:
    """Criador inteligente de issues"""

    def aplicar_template(self, tipo: str):
        """Aplica templates predefinidos"""

    def validar_campos(self, dados: dict):
        """Validação inteligente"""
```

#### Jayrah UI (`jayrah_ui/`)
- **Terminal UI**: Interface rica no terminal com Rich/Textual
- **Web UI**: Dashboard interativo com Streamlit
- **Visualizações**: Gráficos e métricas em tempo real

### 5. Enhanced Jira Service
**Serviço Jira com Inteligência Adicional**

```python
class EnhancedJiraService:
    """Jira com análise avançada"""

    async def analisar_velocidade(self, sprint_id: str):
        """Análise de velocidade do sprint"""

    async def prever_riscos(self, projeto: str):
        """Predição de riscos com ML"""

    async def sugerir_prioridades(self):
        """Sugestões inteligentes de priorização"""
```

## 🚀 APIs e Endpoints

### FastAPI REST API

```python
# Endpoints principais
POST   /api/query              # Consulta inteligente
GET    /api/health             # Status do sistema
POST   /api/analyze/{project}  # Análise de projeto
POST   /api/crew/execute       # Executar crew
GET    /api/graph/visualize    # Visualizar grafo

# WebSocket
WS     /ws/chat                # Chat em tempo real
WS     /ws/updates             # Atualizações ao vivo
```

### Exemplo de Uso

```python
import httpx

# Consulta inteligente
response = httpx.post(
    "http://localhost:8000/api/query",
    json={
        "query": "Analise os riscos do projeto DKA",
        "use_memory": True,
        "agents": ["analista", "gerente"]
    }
)

resultado = response.json()
print(resultado["analise"])
print(resultado["recomendacoes"])
```

## 💾 Integração Neo4j MCP

### Configuração do MCP

```python
# config/mcp_config.py
MCP_SERVERS = {
    "neo4j-memory": {
        "command": "npx",
        "args": ["-y", "@neo4j-labs/mcp-server-neo4j"],
        "env": {
            "NEO4J_URI": os.getenv("NEO4J_URI"),
            "NEO4J_USERNAME": "neo4j",
            "NEO4J_PASSWORD": os.getenv("NEO4J_PASSWORD")
        }
    }
}
```

### Uso da Memória

```python
# Salvando contexto
await neo4j_mcp.salvar_memoria(
    tipo="analise",
    conteudo=resultado,
    metadados={"projeto": "DKA", "timestamp": now}
)

# Recuperando contexto
contexto = await neo4j_mcp.buscar_memorias(
    query="análises anteriores do DKA",
    limite=5
)
```

## 🔧 Instalação e Configuração

### 1. Requisitos
- Python 3.9+
- Neo4j 5.0+
- Redis (opcional, para cache)
- Node.js (para MCP servers)

### 2. Instalação

```bash
# Clonar repositório
git clone https://github.com/seu-usuario/jira-ai-crewai-mcp.git
cd jira-ai-crewai-mcp

# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp config/.env.example .env
# Editar .env com suas credenciais
```

### 3. Configuração do Neo4j

```bash
# Inicializar schema
python -m core.neo4j_service init

# Criar índices
python -m core.neo4j_service create-indexes

# Verificar conexão
python -m core.neo4j_service health
```

### 4. Executar o Sistema

```bash
# API Backend
uvicorn api.main:app --reload --port 8000

# Interface Streamlit
streamlit run core/jayrah_ui/web/app.py

# CLI
python -m core.jayrah_commands --help
```

## 📊 Monitoramento e Observabilidade

### Health Monitor

```python
# core/health_monitor.py
class HealthMonitor:
    """Monitoramento de saúde do sistema"""

    async def check_all(self):
        return {
            "neo4j": await self.check_neo4j(),
            "jira": await self.check_jira(),
            "claude": await self.check_claude(),
            "redis": await self.check_redis()
        }
```

### Métricas Prometheus

```python
# Métricas expostas em /metrics
request_duration_seconds
query_processing_time
neo4j_query_duration
crew_execution_time
memory_usage_bytes
```

### Logs Estruturados

```python
import structlog

logger = structlog.get_logger()

logger.info(
    "analise_completada",
    projeto="DKA",
    duracao=3.5,
    agentes_usados=["analista", "qa"],
    sucesso=True
)
```

## 🧪 Testes

```bash
# Testes unitários
pytest tests/unit -v

# Testes de integração
pytest tests/integration --cov

# Testes end-to-end
pytest tests/e2e --slow

# Coverage completo
pytest --cov=core --cov-report=html
```

## 🚀 Deploy

### Docker

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - NEO4J_URI=${NEO4J_URI}
    depends_on:
      - redis

  redis:
    image: redis:alpine
    ports:
      - "6379:6379"

  streamlit:
    build: .
    command: streamlit run core/jayrah_ui/web/app.py
    ports:
      - "8501:8501"
```

## 📈 Roadmap

### ✅ Implementado
- Arquitetura Python completa
- Integração Claude + Neo4j MCP
- Framework Jayrah para Jira
- CrewAI multi-agente
- GraphRAG com embeddings

### 🔄 Em Desenvolvimento
- Dashboard analytics avançado
- Mais agentes especializados
- Integração com Confluence
- Webhooks Jira em tempo real

### 📋 Planejado
- ML para predição de riscos
- Automação de workflows
- Integração Slack/Teams
- Mobile app

## 🤝 Contribuindo

1. Fork o projeto
2. Crie sua branch (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Licença

MIT License - veja [LICENSE](LICENSE) para detalhes.

---

**Documentação criada para a arquitetura Python do Jira AI CrewAI MCP**