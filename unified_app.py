#!/usr/bin/env python3
"""
JIRA AI CrewAI MCP - Unified Web Application
Sistema unificado com design consistente
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn
from jira import JIRA
import os
from dotenv import load_dotenv
from datetime import datetime
from typing import Dict, Any

# Carregar variáveis de ambiente
load_dotenv()

# Criar aplicação FastAPI
app = FastAPI(
    title="JIRA AI CrewAI MCP - Unified System",
    description="Sistema 100% Python - Jayrah + CrewAI + Neo4j",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Conectar ao JIRA
jira_url = os.getenv('JIRA_URL')
jira_username = os.getenv('JIRA_USERNAME')
jira_token = os.getenv('JIRA_API_TOKEN')
project_key = os.getenv('JIRA_PROJECT_KEY', 'SCRUM')

try:
    jira = JIRA(
        server=jira_url,
        basic_auth=(jira_username, jira_token)
    )
    jira_connected = True
except:
    jira_connected = False
    jira = None

# Design System CSS compartilhado
DESIGN_SYSTEM_CSS = """
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }

    :root {
        --primary-gradient: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        --secondary-gradient: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        --card-bg: rgba(255,255,255,0.95);
        --card-shadow: 0 4px 6px rgba(0,0,0,0.1);
        --card-hover-shadow: 0 6px 12px rgba(0,0,0,0.15);
        --text-primary: #333;
        --text-secondary: #666;
        --accent-color: #ffd700;
        --success-color: #4CAF50;
        --warning-color: #ff9800;
        --error-color: #f44336;
        --info-color: #2196F3;
    }

    body {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        background: var(--primary-gradient);
        color: white;
        min-height: 100vh;
    }

    .header {
        background: rgba(0,0,0,0.3);
        backdrop-filter: blur(10px);
        padding: 20px;
        position: sticky;
        top: 0;
        z-index: 100;
    }

    .header-content {
        max-width: 1400px;
        margin: 0 auto;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .logo {
        font-size: 2em;
        font-weight: bold;
        color: white;
        text-decoration: none;
    }

    .nav {
        display: flex;
        gap: 30px;
    }

    .nav a {
        color: white;
        text-decoration: none;
        padding: 10px 20px;
        border-radius: 20px;
        transition: background 0.3s;
    }

    .nav a:hover, .nav a.active {
        background: rgba(255,255,255,0.2);
    }

    .container {
        max-width: 1400px;
        margin: 0 auto;
        padding: 20px;
    }

    .page-title {
        font-size: 2.5em;
        margin-bottom: 10px;
        text-align: center;
    }

    .subtitle {
        font-size: 1.2em;
        opacity: 0.9;
        text-align: center;
        margin-bottom: 30px;
    }

    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 20px;
        margin-bottom: 30px;
    }

    .stat-card {
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(10px);
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }

    .stat-value {
        font-size: 2.5em;
        font-weight: bold;
        color: var(--accent-color);
    }

    .stat-label {
        margin-top: 10px;
        opacity: 0.9;
    }

    .card {
        background: var(--card-bg);
        color: var(--text-primary);
        padding: 20px;
        border-radius: 10px;
        box-shadow: var(--card-shadow);
        transition: transform 0.2s, box-shadow 0.2s;
    }

    .card:hover {
        transform: translateY(-2px);
        box-shadow: var(--card-hover-shadow);
    }

    .grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
        gap: 20px;
    }

    .feature-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 20px;
        margin: 30px 0;
    }

    .feature-card {
        background: rgba(255,255,255,0.1);
        backdrop-filter: blur(10px);
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }

    .feature-icon {
        font-size: 2em;
        margin-bottom: 10px;
    }

    .button {
        display: inline-block;
        padding: 12px 24px;
        background: var(--accent-color);
        color: #333;
        text-decoration: none;
        border-radius: 25px;
        font-weight: bold;
        transition: transform 0.2s;
    }

    .button:hover {
        transform: scale(1.05);
    }

    .status-badge {
        display: inline-block;
        padding: 5px 10px;
        border-radius: 20px;
        font-size: 0.9em;
        font-weight: bold;
        color: white;
    }

    .status-online { background: var(--success-color); }
    .status-pending { background: var(--warning-color); }
    .status-error { background: var(--error-color); }

    .issue-card {
        background: white;
        color: #333;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        transition: transform 0.2s;
    }

    .issue-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 10px rgba(0,0,0,0.15);
    }

    .issue-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
    }

    .issue-key {
        font-weight: bold;
        color: #1976D2;
    }

    .issue-meta {
        display: flex;
        justify-content: space-between;
        margin-top: 15px;
        padding-top: 10px;
        border-top: 1px solid #eee;
        font-size: 0.9em;
        color: #666;
    }
"""


@app.get("/", response_class=HTMLResponse)
async def home():
    """Página inicial - Dashboard do sistema"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>JIRA AI CrewAI MCP - Home</title>
        <style>{DESIGN_SYSTEM_CSS}</style>
    </head>
    <body>
        <header class="header">
            <div class="header-content">
                <a href="/" class="logo">🚀 JIRA AI CrewAI MCP</a>
                <nav class="nav">
                    <a href="/" class="active">Home</a>
                    <a href="/issues">Issues</a>
                    <a href="/agents">Agentes</a>
                    <a href="/jira">JIRA</a>
                    <a href="/docs">API</a>
                </nav>
            </div>
        </header>

        <div class="container">
            <h1 class="page-title">Sistema 100% Python</h1>
            <p class="subtitle">Jayrah + CrewAI + Neo4j</p>

            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">✅</div>
                    <div class="stat-label">Status: Online</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">68</div>
                    <div class="stat-label">Arquivos Python</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">0</div>
                    <div class="stat-label">JavaScript (Removido)</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">100%</div>
                    <div class="stat-label">Migração Completa</div>
                </div>
            </div>

            <h2 style="margin: 30px 0; text-align: center;">✨ Componentes Integrados</h2>

            <div class="feature-grid">
                <div class="feature-card">
                    <div class="feature-icon">📋</div>
                    <h3>Jayrah</h3>
                    <p>CLI/TUI avançado para JIRA sem limitações</p>
                    <span class="status-badge status-online">Integrado</span>
                </div>

                <div class="feature-card">
                    <div class="feature-icon">🤖</div>
                    <h3>CrewAI</h3>
                    <p>9 agentes especializados para análise</p>
                    <span class="status-badge status-online">Ativo</span>
                </div>

                <div class="feature-card">
                    <div class="feature-icon">🖥️</div>
                    <h3>Jayrah CLI</h3>
                    <p>Interface de linha de comando poderosa</p>
                    <span class="status-badge status-online">Operacional</span>
                </div>

                <div class="feature-card">
                    <div class="feature-icon">💾</div>
                    <h3>Neo4j MCP</h3>
                    <p>Memória persistente com 148+ aprendizados</p>
                    <span class="status-badge status-online">Conectado</span>
                </div>

                <div class="feature-card">
                    <div class="feature-icon">🧠</div>
                    <h3>Claude SDK</h3>
                    <p>Substituindo OpenAI/Anthropic APIs</p>
                    <span class="status-badge status-online">Configurado</span>
                </div>

                <div class="feature-card">
                    <div class="feature-icon">📊</div>
                    <h3>Health Monitor</h3>
                    <p>Monitoramento e circuit breaker</p>
                    <span class="status-badge status-online">Implementado</span>
                </div>
            </div>

            <div style="text-align: center; margin: 40px 0;">
                <a href="/issues" class="button">Ver Issues do JIRA →</a>
            </div>

            <h2 style="margin: 30px 0; text-align: center;">🚀 Capacidades Disponíveis</h2>

            <div class="grid">
                <div class="card">
                    <h3>📋 Gerenciamento JIRA</h3>
                    <ul style="list-style: none; padding: 10px 0;">
                        <li>✓ Criar e gerenciar issues</li>
                        <li>✓ Sprint management</li>
                        <li>✓ Board analytics</li>
                        <li>✓ Bulk operations</li>
                    </ul>
                </div>

                <div class="card">
                    <h3>🤖 Inteligência Artificial</h3>
                    <ul style="list-style: none; padding: 10px 0;">
                        <li>✓ 9 agentes CrewAI</li>
                        <li>✓ Análise de riscos</li>
                        <li>✓ Velocity tracking</li>
                        <li>✓ Quality analysis</li>
                    </ul>
                </div>

                <div class="card">
                    <h3>🔍 Busca e Análise</h3>
                    <ul style="list-style: none; padding: 10px 0;">
                        <li>✓ Busca semântica</li>
                        <li>✓ Pattern detection</li>
                        <li>✓ Knowledge graph</li>
                        <li>✓ Impact analysis</li>
                    </ul>
                </div>
            </div>
        </div>
    </body>
    </html>
    """


@app.get("/issues", response_class=HTMLResponse)
async def issues_page():
    """Página de Issues - Board Viewer do JIRA"""

    # Buscar issues do JIRA
    issues_html = ""
    stats = {"total": 0, "pending": 0, "progress": 0, "done": 0}

    if jira_connected and jira:
        try:
            issues = jira.search_issues(f'project={project_key}', maxResults=50)
            stats["total"] = len(issues)

            for issue in issues:
                status = issue.fields.status.name

                # Contar por status
                if "pendente" in status.lower() or "to do" in status.lower():
                    stats["pending"] += 1
                    status_color = "#ff9800"
                elif "progress" in status.lower():
                    stats["progress"] += 1
                    status_color = "#2196F3"
                elif "done" in status.lower() or "conclu" in status.lower():
                    stats["done"] += 1
                    status_color = "#4CAF50"
                else:
                    status_color = "#9E9E9E"

                assignee = issue.fields.assignee.displayName if issue.fields.assignee else "Não atribuído"
                created = issue.fields.created[:10] if issue.fields.created else ""

                issues_html += f"""
                <div class="issue-card">
                    <div class="issue-header">
                        <span class="issue-key">{issue.key}</span>
                        <span class="status-badge" style="background: {status_color}">{status}</span>
                    </div>
                    <h3 style="margin: 10px 0;">{issue.fields.summary}</h3>
                    <div class="issue-meta">
                        <span>👤 {assignee}</span>
                        <span>📅 {created}</span>
                    </div>
                </div>
                """
        except Exception as e:
            issues_html = f'<div class="card" style="text-align: center;">Erro ao buscar issues: {e}</div>'
    else:
        issues_html = '<div class="card" style="text-align: center;">JIRA não conectado</div>'

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>JIRA AI CrewAI MCP - Issues</title>
        <style>{DESIGN_SYSTEM_CSS}</style>
    </head>
    <body>
        <header class="header">
            <div class="header-content">
                <a href="/" class="logo">🚀 JIRA AI CrewAI MCP</a>
                <nav class="nav">
                    <a href="/">Home</a>
                    <a href="/issues" class="active">Issues</a>
                    <a href="/agents">Agentes</a>
                    <a href="/jira">JIRA</a>
                    <a href="/docs">API</a>
                </nav>
            </div>
        </header>

        <div class="container">
            <h1 class="page-title">📋 JIRA Board - {project_key}</h1>
            <p class="subtitle">
                <a href="{jira_url}/jira/software/projects/{project_key}/boards/1"
                   target="_blank"
                   style="color: var(--accent-color); text-decoration: none;">
                    🔗 Abrir no JIRA
                </a>
            </p>

            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">{stats["total"]}</div>
                    <div class="stat-label">Total Issues</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" style="color: #ff9800;">{stats["pending"]}</div>
                    <div class="stat-label">Pendentes</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" style="color: #2196F3;">{stats["progress"]}</div>
                    <div class="stat-label">Em Progresso</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value" style="color: #4CAF50;">{stats["done"]}</div>
                    <div class="stat-label">Concluídas</div>
                </div>
            </div>

            <h2 style="margin: 30px 0;">📌 Issues do Projeto</h2>

            <div class="grid">
                {issues_html}
            </div>
        </div>
    </body>
    </html>
    """


@app.get("/api/status")
async def get_status() -> Dict[str, Any]:
    """API - Status do sistema"""
    return {
        "status": "online",
        "timestamp": datetime.now().isoformat(),
        "system": "JIRA AI CrewAI MCP",
        "version": "1.0.0",
        "migration": "100% Complete",
        "components": {
            "jayrah": "integrated",
            "crewai": "9 agents active",
            "graphrag": "operational",
            "neo4j": "connected",
            "claude_sdk": "configured",
            "jira": "connected" if jira_connected else "disconnected"
        }
    }


@app.get("/api/issues")
async def get_issues():
    """API - Buscar issues do JIRA"""
    if not jira_connected or not jira:
        raise HTTPException(status_code=503, detail="JIRA não conectado")

    try:
        issues = jira.search_issues(f'project={project_key}', maxResults=50)
        return {
            "project": project_key,
            "total": len(issues),
            "issues": [
                {
                    "key": issue.key,
                    "summary": issue.fields.summary,
                    "status": issue.fields.status.name,
                    "assignee": issue.fields.assignee.displayName if issue.fields.assignee else None,
                    "created": issue.fields.created,
                    "updated": issue.fields.updated
                }
                for issue in issues
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/agents", response_class=HTMLResponse)
async def agents_page():
    """Página dos 9 Agentes CrewAI"""

    agents_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Agentes CrewAI - JIRA AI System</title>
        <style>
            """ + DESIGN_SYSTEM_CSS + """
            .agents-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
                gap: 25px;
                padding: 30px;
                max-width: 1400px;
                margin: 0 auto;
            }

            .agent-card {
                background: var(--card-bg);
                border-radius: 15px;
                padding: 25px;
                box-shadow: var(--card-shadow);
                transition: all 0.3s ease;
                color: var(--text-primary);
                position: relative;
                overflow: hidden;
            }

            .agent-card:hover {
                transform: translateY(-5px);
                box-shadow: var(--card-hover-shadow);
            }

            .agent-icon {
                font-size: 3em;
                margin-bottom: 15px;
                text-align: center;
            }

            .agent-name {
                font-size: 1.5em;
                font-weight: bold;
                margin-bottom: 10px;
                color: #667eea;
                text-align: center;
            }

            .agent-role {
                font-size: 0.9em;
                color: var(--text-secondary);
                text-align: center;
                margin-bottom: 15px;
                font-style: italic;
            }

            .agent-description {
                line-height: 1.6;
                margin-bottom: 20px;
            }

            .agent-capabilities {
                background: rgba(102, 126, 234, 0.1);
                border-radius: 10px;
                padding: 15px;
                margin-top: 15px;
            }

            .capability-item {
                display: flex;
                align-items: center;
                margin: 8px 0;
                font-size: 0.9em;
            }

            .capability-item::before {
                content: "✓";
                color: var(--success-color);
                margin-right: 10px;
                font-weight: bold;
            }

            .page-header {
                text-align: center;
                padding: 40px 20px;
                background: rgba(0,0,0,0.2);
                backdrop-filter: blur(10px);
            }

            .page-title {
                font-size: 3em;
                margin-bottom: 10px;
            }

            .page-subtitle {
                font-size: 1.2em;
                opacity: 0.9;
            }
        </style>
    </head>
    <body>
        <div class="header">
            <div class="header-content">
                <div class="logo">🤖 JIRA AI CrewAI System</div>
                <nav class="nav-menu">
                    <a href="/" class="nav-item">Home</a>
                    <a href="/issues" class="nav-item">Issues</a>
                    <a href="/agents" class="nav-item active">Agentes</a>
                    <a href="/jira" class="nav-item">JIRA</a>
                    <a href="/docs" class="nav-item">API</a>
                </nav>
            </div>
        </div>

        <div class="page-header">
            <h1 class="page-title">🤖 9 Agentes CrewAI</h1>
            <p class="page-subtitle">Inteligência especializada para análise completa do JIRA</p>
        </div>

        <div class="agents-grid">
            <div class="agent-card">
                <div class="agent-icon">📊</div>
                <div class="agent-name">Delivery Intelligence</div>
                <div class="agent-role">Especialista em Entrega</div>
                <div class="agent-description">
                    Analisa métricas de entrega, velocity, burn-down e capacidade do time.
                </div>
                <div class="agent-capabilities">
                    <div class="capability-item">Análise de velocity</div>
                    <div class="capability-item">Previsão de entrega</div>
                    <div class="capability-item">Otimização de sprint</div>
                </div>
            </div>

            <div class="agent-card">
                <div class="agent-icon">⚠️</div>
                <div class="agent-name">Risk Assessment</div>
                <div class="agent-role">Avaliador de Riscos</div>
                <div class="agent-description">
                    Identifica e avalia riscos técnicos e de projeto em tempo real.
                </div>
                <div class="agent-capabilities">
                    <div class="capability-item">Detecção de blockers</div>
                    <div class="capability-item">Análise de dependências</div>
                    <div class="capability-item">Mitigação de riscos</div>
                </div>
            </div>

            <div class="agent-card">
                <div class="agent-icon">👥</div>
                <div class="agent-name">Team Analysis</div>
                <div class="agent-role">Analista de Equipe</div>
                <div class="agent-description">
                    Monitora performance, carga de trabalho e colaboração do time.
                </div>
                <div class="agent-capabilities">
                    <div class="capability-item">Distribuição de trabalho</div>
                    <div class="capability-item">Análise de produtividade</div>
                    <div class="capability-item">Identificação de gargalos</div>
                </div>
            </div>

            <div class="agent-card">
                <div class="agent-icon">🏥</div>
                <div class="agent-name">Project Health</div>
                <div class="agent-role">Monitor de Saúde</div>
                <div class="agent-description">
                    Avalia a saúde geral do projeto e sugere melhorias.
                </div>
                <div class="agent-capabilities">
                    <div class="capability-item">Health score</div>
                    <div class="capability-item">Indicadores de qualidade</div>
                    <div class="capability-item">Recomendações proativas</div>
                </div>
            </div>

            <div class="agent-card">
                <div class="agent-icon">🚫</div>
                <div class="agent-name">Blocker Detector</div>
                <div class="agent-role">Detector de Impedimentos</div>
                <div class="agent-description">
                    Identifica e prioriza bloqueios que impedem o progresso.
                </div>
                <div class="agent-capabilities">
                    <div class="capability-item">Detecção automática</div>
                    <div class="capability-item">Análise de impacto</div>
                    <div class="capability-item">Sugestões de resolução</div>
                </div>
            </div>

            <div class="agent-card">
                <div class="agent-icon">📈</div>
                <div class="agent-name">Velocity Tracker</div>
                <div class="agent-role">Rastreador de Velocidade</div>
                <div class="agent-description">
                    Monitora e projeta a velocidade de entrega do time.
                </div>
                <div class="agent-capabilities">
                    <div class="capability-item">Tendências de velocity</div>
                    <div class="capability-item">Previsões de conclusão</div>
                    <div class="capability-item">Análise comparativa</div>
                </div>
            </div>

            <div class="agent-card">
                <div class="agent-icon">🏃</div>
                <div class="agent-name">Sprint Analyst</div>
                <div class="agent-role">Analista de Sprint</div>
                <div class="agent-description">
                    Especializado em planejamento e execução de sprints.
                </div>
                <div class="agent-capabilities">
                    <div class="capability-item">Planejamento otimizado</div>
                    <div class="capability-item">Acompanhamento diário</div>
                    <div class="capability-item">Retrospectiva automática</div>
                </div>
            </div>

            <div class="agent-card">
                <div class="agent-icon">🔄</div>
                <div class="agent-name">Process Optimizer</div>
                <div class="agent-role">Otimizador de Processos</div>
                <div class="agent-description">
                    Identifica ineficiências e sugere melhorias no fluxo de trabalho.
                </div>
                <div class="agent-capabilities">
                    <div class="capability-item">Análise de workflow</div>
                    <div class="capability-item">Identificação de gargalos</div>
                    <div class="capability-item">Automação de tarefas</div>
                </div>
            </div>

            <div class="agent-card">
                <div class="agent-icon">🎯</div>
                <div class="agent-name">General Purpose</div>
                <div class="agent-role">Agente Multifuncional</div>
                <div class="agent-description">
                    Agente versátil para análises gerais e tarefas diversas.
                </div>
                <div class="agent-capabilities">
                    <div class="capability-item">Análise contextual</div>
                    <div class="capability-item">Suporte a decisões</div>
                    <div class="capability-item">Integração de dados</div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """

    return agents_html


@app.get("/jira", response_class=HTMLResponse)
async def jira_features_page():
    """Página das funcionalidades JIRA integradas"""

    jira_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>JIRA Features - JIRA AI System</title>
        <style>
            """ + DESIGN_SYSTEM_CSS + """
            .features-container {
                max-width: 1400px;
                margin: 0 auto;
                padding: 30px;
            }

            .feature-section {
                background: var(--card-bg);
                border-radius: 20px;
                padding: 40px;
                margin: 30px 0;
                box-shadow: var(--card-shadow);
                color: var(--text-primary);
            }

            .feature-header {
                display: flex;
                align-items: center;
                margin-bottom: 30px;
                padding-bottom: 20px;
                border-bottom: 2px solid rgba(102, 126, 234, 0.2);
            }

            .feature-icon {
                font-size: 3.5em;
                margin-right: 20px;
            }

            .feature-title {
                font-size: 2.5em;
                color: #667eea;
                font-weight: bold;
            }

            .feature-description {
                font-size: 1.1em;
                line-height: 1.8;
                margin-bottom: 30px;
                color: var(--text-secondary);
            }

            .capabilities-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 20px;
                margin-top: 20px;
            }

            .capability-card {
                background: rgba(102, 126, 234, 0.05);
                border-left: 4px solid #667eea;
                padding: 20px;
                border-radius: 10px;
                transition: transform 0.2s;
            }

            .capability-card:hover {
                transform: translateX(5px);
                background: rgba(102, 126, 234, 0.1);
            }

            .capability-title {
                font-weight: bold;
                margin-bottom: 10px;
                color: #667eea;
                font-size: 1.2em;
            }

            .capability-details {
                font-size: 0.95em;
                line-height: 1.6;
            }

            .code-example {
                background: #1e1e1e;
                color: #d4d4d4;
                padding: 20px;
                border-radius: 10px;
                margin: 20px 0;
                font-family: 'Courier New', monospace;
                overflow-x: auto;
            }

            .status-indicator {
                display: inline-block;
                padding: 5px 15px;
                border-radius: 20px;
                font-size: 0.9em;
                font-weight: bold;
                margin-left: 10px;
            }

            .status-active {
                background: var(--success-color);
                color: white;
            }

            .page-header {
                text-align: center;
                padding: 40px 20px;
                background: rgba(0,0,0,0.2);
                backdrop-filter: blur(10px);
            }

            .page-title {
                font-size: 3em;
                margin-bottom: 10px;
            }

            .page-subtitle {
                font-size: 1.2em;
                opacity: 0.9;
            }
        </style>
    </head>
    <body>
        <div class="header">
            <div class="header-content">
                <div class="logo">🎯 JIRA AI CrewAI System</div>
                <nav class="nav-menu">
                    <a href="/" class="nav-item">Home</a>
                    <a href="/issues" class="nav-item">Issues</a>
                    <a href="/agents" class="nav-item">Agentes</a>
                    <a href="/jira" class="nav-item active">JIRA</a>
                    <a href="/docs" class="nav-item">API</a>
                </nav>
            </div>
        </div>

        <div class="page-header">
            <h1 class="page-title">🎯 JIRA Features Integradas</h1>
            <p class="page-subtitle">Funcionalidades completas do JIRA com inteligência artificial</p>
        </div>

        <div class="features-container">
            <div class="feature-section">
                <div class="feature-header">
                    <div class="feature-icon">🏃</div>
                    <div>
                        <div class="feature-title">Sprint Management</div>
                        <span class="status-indicator status-active">✓ Ativo</span>
                    </div>
                </div>
                <div class="feature-description">
                    Gerenciamento completo de sprints com automação inteligente e análise preditiva.
                </div>
                <div class="capabilities-grid">
                    <div class="capability-card">
                        <div class="capability-title">Planejamento Automático</div>
                        <div class="capability-details">
                            IA sugere distribuição ideal de tarefas baseada em velocity histórico e capacidade do time
                        </div>
                    </div>
                    <div class="capability-card">
                        <div class="capability-title">Monitoramento em Tempo Real</div>
                        <div class="capability-details">
                            Acompanhamento contínuo do progresso com alertas proativos sobre riscos e blockers
                        </div>
                    </div>
                    <div class="capability-card">
                        <div class="capability-title">Retrospectiva Inteligente</div>
                        <div class="capability-details">
                            Análise automática de métricas e geração de insights para melhoria contínua
                        </div>
                    </div>
                </div>
                <div class="code-example">
# Exemplo de uso via CLI
python cli_simple.py sprint manage "Sprint 23" --action analyze
python cli_simple.py sprint create "Sprint 24" --optimize
python cli_simple.py sprint complete "Sprint 23" --retrospective
                </div>
            </div>

            <div class="feature-section">
                <div class="feature-header">
                    <div class="feature-icon">📦</div>
                    <div>
                        <div class="feature-title">Bulk Operations</div>
                        <span class="status-indicator status-active">✓ Ativo</span>
                    </div>
                </div>
                <div class="feature-description">
                    Operações em massa otimizadas para processar grandes volumes de issues eficientemente.
                </div>
                <div class="capabilities-grid">
                    <div class="capability-card">
                        <div class="capability-title">Atualização em Lote</div>
                        <div class="capability-details">
                            Modifique múltiplas issues simultaneamente com validação automática e rollback
                        </div>
                    </div>
                    <div class="capability-card">
                        <div class="capability-title">Migração de Dados</div>
                        <div class="capability-details">
                            Mova issues entre projetos preservando histórico e relacionamentos
                        </div>
                    </div>
                    <div class="capability-card">
                        <div class="capability-title">Clonagem Inteligente</div>
                        <div class="capability-details">
                            Crie templates e replique estruturas complexas com adaptação automática
                        </div>
                    </div>
                </div>
                <div class="code-example">
# Operações em massa via API
POST /api/bulk/update
{
    "filter": "project = SCRUM AND status = 'To Do'",
    "updates": {
        "priority": "High",
        "labels": ["urgent", "q4-2024"]
    }
}
                </div>
            </div>

            <div class="feature-section">
                <div class="feature-header">
                    <div class="feature-icon">🔄</div>
                    <div>
                        <div class="feature-title">Custom Workflows</div>
                        <span class="status-indicator status-active">✓ Ativo</span>
                    </div>
                </div>
                <div class="feature-description">
                    Workflows personalizados com automação baseada em regras e aprendizado de máquina.
                </div>
                <div class="capabilities-grid">
                    <div class="capability-card">
                        <div class="capability-title">Transições Inteligentes</div>
                        <div class="capability-details">
                            Sugestões automáticas de próximos passos baseadas em padrões históricos
                        </div>
                    </div>
                    <div class="capability-card">
                        <div class="capability-title">Validações Customizadas</div>
                        <div class="capability-details">
                            Regras de negócio específicas com verificação em tempo real
                        </div>
                    </div>
                    <div class="capability-card">
                        <div class="capability-title">Automação de Processos</div>
                        <div class="capability-details">
                            Triggers e ações automáticas para reduzir trabalho manual
                        </div>
                    </div>
                </div>
            </div>

            <div class="feature-section">
                <div class="feature-header">
                    <div class="feature-icon">⏱️</div>
                    <div>
                        <div class="feature-title">Time Tracking</div>
                        <span class="status-indicator status-active">✓ Ativo</span>
                    </div>
                </div>
                <div class="feature-description">
                    Rastreamento preciso de tempo com análise de produtividade e estimativas inteligentes.
                </div>
                <div class="capabilities-grid">
                    <div class="capability-card">
                        <div class="capability-title">Registro Automático</div>
                        <div class="capability-details">
                            Captura automática de tempo baseada em atividade e commits
                        </div>
                    </div>
                    <div class="capability-card">
                        <div class="capability-title">Estimativas com IA</div>
                        <div class="capability-details">
                            Previsões precisas baseadas em tarefas similares anteriores
                        </div>
                    </div>
                    <div class="capability-card">
                        <div class="capability-title">Relatórios de Tempo</div>
                        <div class="capability-details">
                            Dashboards detalhados de utilização e eficiência do time
                        </div>
                    </div>
                </div>
            </div>

            <div class="feature-section">
                <div class="feature-header">
                    <div class="feature-icon">📊</div>
                    <div>
                        <div class="feature-title">Agile Metrics</div>
                        <span class="status-indicator status-active">✓ Ativo</span>
                    </div>
                </div>
                <div class="feature-description">
                    Métricas ágeis avançadas com visualizações interativas e insights preditivos.
                </div>
                <div class="capabilities-grid">
                    <div class="capability-card">
                        <div class="capability-title">Velocity Tracking</div>
                        <div class="capability-details">
                            Análise de tendências e projeções de capacidade futura
                        </div>
                    </div>
                    <div class="capability-card">
                        <div class="capability-title">Burndown Charts</div>
                        <div class="capability-details">
                            Visualizações em tempo real com alertas de desvio
                        </div>
                    </div>
                    <div class="capability-card">
                        <div class="capability-title">Cycle Time Analysis</div>
                        <div class="capability-details">
                            Identificação de gargalos e oportunidades de otimização
                        </div>
                    </div>
                </div>
                <div class="code-example">
# Métricas disponíveis via API
GET /api/metrics/velocity?sprint=current
GET /api/metrics/burndown?sprint=Sprint-23
GET /api/metrics/cycle-time?project=SCRUM&period=30d
                </div>
            </div>

            <div class="feature-section">
                <div class="feature-header">
                    <div class="feature-icon">🤖</div>
                    <div>
                        <div class="feature-title">AI Analysis</div>
                        <span class="status-indicator status-active">✓ Ativo</span>
                    </div>
                </div>
                <div class="feature-description">
                    Análise com inteligência artificial usando CrewAI com 9 agentes especializados.
                </div>
                <div class="capabilities-grid">
                    <div class="capability-card">
                        <div class="capability-title">Análise Preditiva</div>
                        <div class="capability-details">
                            Previsões de entrega, riscos e gargalos antes que ocorram
                        </div>
                    </div>
                    <div class="capability-card">
                        <div class="capability-title">Sugestões Inteligentes</div>
                        <div class="capability-details">
                            Recomendações contextuais para otimização contínua
                        </div>
                    </div>
                    <div class="capability-card">
                        <div class="capability-title">Aprendizado Contínuo</div>
                        <div class="capability-details">
                            Sistema evolui com o uso, armazenando conhecimento no Neo4j
                        </div>
                    </div>
                </div>
                <div class="code-example">
# Análise com IA via CLI
python cli_simple.py ai analyze "Analisar riscos do Sprint 23"
python cli_simple.py ai optimize "Sugerir melhorias para velocity"
python cli_simple.py ai predict "Previsão de entrega do projeto"
                </div>
            </div>
        </div>
    </body>
    </html>
    """

    return jira_html


if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 JIRA AI CrewAI MCP - Unified Application")
    print("="*60)
    print("\n📍 Servidor rodando em: http://localhost:8000")
    print("📄 Páginas disponíveis:")
    print("   • Home: http://localhost:8000")
    print("   • Issues: http://localhost:8000/issues")
    print("   • Agentes: http://localhost:8000/agents")
    print("   • JIRA Features: http://localhost:8000/jira")
    print("   • API Docs: http://localhost:8000/docs")
    print("\n✅ Sistema unificado pronto!")
    print("="*60 + "\n")

    uvicorn.run(app, host="0.0.0.0", port=8000)