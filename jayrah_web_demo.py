#!/usr/bin/env python3
"""
Jayrah Web Interface Demo - JIRA Board Viewer
Interface web para visualizar o board SCRUM
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import uvicorn
from jira import JIRA
import os
from dotenv import load_dotenv
from datetime import datetime

# Carregar variáveis de ambiente
load_dotenv()

app = FastAPI(title="Jayrah Web - JIRA Board Viewer")

# CORS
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
    connected = True
except:
    connected = False
    jira = None


@app.get("/", response_class=HTMLResponse)
async def root():
    """Interface principal do Jayrah Web"""

    # Buscar issues do JIRA
    issues_html = ""
    if connected and jira:
        try:
            issues = jira.search_issues(f'project={project_key}', maxResults=20)
            for issue in issues:
                status_color = {
                    'Tarefas pendentes': '#ff9800',
                    'In Progress': '#2196F3',
                    'Done': '#4CAF50'
                }.get(issue.fields.status.name, '#9E9E9E')

                assignee = issue.fields.assignee.displayName if issue.fields.assignee else "Não atribuído"

                issues_html += f"""
                <div class="issue-card">
                    <div class="issue-header">
                        <span class="issue-key">{issue.key}</span>
                        <span class="issue-status" style="background: {status_color}">{issue.fields.status.name}</span>
                    </div>
                    <h3>{issue.fields.summary}</h3>
                    <div class="issue-meta">
                        <span>👤 {assignee}</span>
                        <span>📅 {issue.fields.created[:10]}</span>
                    </div>
                </div>
                """
        except Exception as e:
            issues_html = f'<div class="error">Erro ao buscar issues: {e}</div>'
    else:
        issues_html = '<div class="error">Não conectado ao JIRA</div>'

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Jayrah Web - JIRA Board Viewer</title>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
                color: #fff;
                min-height: 100vh;
            }}
            .header {{
                background: rgba(0,0,0,0.3);
                padding: 20px;
                text-align: center;
                backdrop-filter: blur(10px);
            }}
            .header h1 {{
                font-size: 2.5em;
                margin-bottom: 10px;
            }}
            .header .subtitle {{
                opacity: 0.9;
                font-size: 1.1em;
            }}
            .stats {{
                display: flex;
                justify-content: center;
                gap: 30px;
                padding: 20px;
                background: rgba(255,255,255,0.1);
            }}
            .stat {{
                text-align: center;
            }}
            .stat-value {{
                font-size: 2em;
                font-weight: bold;
                color: #ffd700;
            }}
            .stat-label {{
                opacity: 0.8;
                margin-top: 5px;
            }}
            .container {{
                max-width: 1400px;
                margin: 0 auto;
                padding: 20px;
            }}
            .board-header {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 20px;
                padding: 15px;
                background: rgba(255,255,255,0.1);
                border-radius: 10px;
            }}
            .issues-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
                gap: 20px;
            }}
            .issue-card {{
                background: rgba(255,255,255,0.95);
                color: #333;
                padding: 20px;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                transition: transform 0.2s, box-shadow 0.2s;
            }}
            .issue-card:hover {{
                transform: translateY(-2px);
                box-shadow: 0 6px 12px rgba(0,0,0,0.15);
            }}
            .issue-header {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 10px;
            }}
            .issue-key {{
                font-weight: bold;
                color: #1976D2;
                font-size: 0.9em;
            }}
            .issue-status {{
                padding: 4px 8px;
                border-radius: 4px;
                color: white;
                font-size: 0.8em;
                font-weight: bold;
            }}
            .issue-card h3 {{
                margin-bottom: 15px;
                font-size: 1.1em;
                line-height: 1.4;
            }}
            .issue-meta {{
                display: flex;
                justify-content: space-between;
                font-size: 0.9em;
                color: #666;
                padding-top: 10px;
                border-top: 1px solid #eee;
            }}
            .connection-status {{
                position: fixed;
                top: 20px;
                right: 20px;
                padding: 10px 20px;
                background: {'#4CAF50' if connected else '#f44336'};
                color: white;
                border-radius: 20px;
                font-weight: bold;
                box-shadow: 0 2px 5px rgba(0,0,0,0.2);
            }}
            .error {{
                background: #f44336;
                color: white;
                padding: 20px;
                border-radius: 10px;
                text-align: center;
            }}
            .features {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin: 20px 0;
                padding: 20px;
                background: rgba(0,0,0,0.2);
                border-radius: 10px;
            }}
            .feature {{
                padding: 15px;
                background: rgba(255,255,255,0.1);
                border-radius: 5px;
                text-align: center;
            }}
        </style>
    </head>
    <body>
        <div class="connection-status">
            {'✅ JIRA Conectado' if connected else '❌ JIRA Desconectado'}
        </div>

        <div class="header">
            <h1>🚀 Jayrah Web Interface</h1>
            <div class="subtitle">JIRA Board Viewer - Projeto {project_key}</div>
        </div>

        <div class="stats">
            <div class="stat">
                <div class="stat-value">{'✅' if connected else '❌'}</div>
                <div class="stat-label">Status</div>
            </div>
            <div class="stat">
                <div class="stat-value">{project_key}</div>
                <div class="stat-label">Projeto</div>
            </div>
            <div class="stat">
                <div class="stat-value">{len(issues) if connected and jira else 0}</div>
                <div class="stat-label">Issues</div>
            </div>
            <div class="stat">
                <div class="stat-value">8001</div>
                <div class="stat-label">Porta</div>
            </div>
        </div>

        <div class="container">
            <div class="board-header">
                <h2>📋 Board: {project_key}</h2>
                <div>
                    <a href="{jira_url}/jira/software/projects/{project_key}/boards/1"
                       target="_blank"
                       style="color: #ffd700; text-decoration: none;">
                        🔗 Abrir no JIRA
                    </a>
                </div>
            </div>

            <div class="features">
                <div class="feature">✅ Sprint Management</div>
                <div class="feature">✅ Bulk Operations</div>
                <div class="feature">✅ Custom Workflows</div>
                <div class="feature">✅ Time Tracking</div>
                <div class="feature">✅ Agile Metrics</div>
                <div class="feature">✅ AI Analysis</div>
            </div>

            <h2 style="margin: 20px 0;">📌 Issues Recentes</h2>
            <div class="issues-grid">
                {issues_html}
            </div>
        </div>
    </body>
    </html>
    """


@app.get("/api/board/{board_id}")
async def get_board(board_id: int):
    """API para buscar dados do board"""
    if not connected or not jira:
        raise HTTPException(status_code=503, detail="JIRA não conectado")

    try:
        board = jira.boards()[board_id - 1] if board_id <= len(jira.boards()) else None
        if not board:
            raise HTTPException(status_code=404, detail="Board não encontrado")

        issues = jira.search_issues(f'project={project_key}', maxResults=50)

        return {
            "board": {
                "id": board.id,
                "name": board.name,
                "type": board.type
            },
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
            ],
            "stats": {
                "total": len(issues),
                "todo": sum(1 for i in issues if i.fields.status.name == "Tarefas pendentes"),
                "in_progress": sum(1 for i in issues if i.fields.status.name == "In Progress"),
                "done": sum(1 for i in issues if i.fields.status.name == "Done")
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 Jayrah Web Interface - JIRA Board Viewer")
    print("="*60)
    print(f"\n📍 Servidor rodando em: http://localhost:8001")
    print(f"📋 Projeto JIRA: {project_key}")
    print(f"🔗 JIRA URL: {jira_url}")
    print("\n✅ Interface pronta!")
    print("="*60 + "\n")

    uvicorn.run(app, host="0.0.0.0", port=8001)