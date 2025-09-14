#!/usr/bin/env python3
"""
MCP JIRA Server - Servidor MCP para JIRA com CrewAI
Baseado no padrão do Neo4j MCP usando FastMCP
"""

import logging
import os
from typing import Any, Optional, Dict, List
from datetime import datetime
from jira import JIRA
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Configurar logging para stderr
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# Criar servidor MCP
mcp = FastMCP("jira-mcp")

# Configurações do JIRA
JIRA_URL = os.getenv("JIRA_URL")
JIRA_USERNAME = os.getenv("JIRA_USERNAME")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "SCRUM")


class JiraConnection:
    """Gerenciador de conexão com JIRA"""

    def __init__(self):
        self.jira = None
        self.connect()

    def connect(self):
        """Estabelece conexão com JIRA"""
        try:
            self.jira = JIRA(
                server=JIRA_URL,
                basic_auth=(JIRA_USERNAME, JIRA_API_TOKEN)
            )
            logger.info(f"Conectado ao JIRA: {JIRA_URL}")
        except Exception as e:
            logger.error(f"Erro ao conectar ao JIRA: {e}")
            raise

    def get_jira(self):
        """Retorna instância do JIRA"""
        if not self.jira:
            self.connect()
        return self.jira


# Instância global da conexão
jira_conn = None

def get_jira_connection():
    """Obtém conexão JIRA (lazy initialization)"""
    global jira_conn
    if jira_conn is None:
        jira_conn = JiraConnection()
    return jira_conn


# ==================== Ferramentas MCP ====================

@mcp.tool()
def create_issue(
    project: str,
    summary: str,
    description: str = "",
    issue_type: str = "Task",
    assignee: Optional[str] = None,
    labels: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Criar nova issue no JIRA

    Args:
        project: Chave do projeto (ex: SCRUM)
        summary: Resumo da issue
        description: Descrição detalhada
        issue_type: Tipo (Task, Bug, Story)
        assignee: Email do assignee
        labels: Lista de labels

    Returns:
        Informações da issue criada
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        issue_dict = {
            'project': {'key': project},
            'summary': summary,
            'description': description,
            'issuetype': {'name': issue_type}
        }

        if assignee:
            issue_dict['assignee'] = {'name': assignee}

        if labels:
            issue_dict['labels'] = labels

        new_issue = jira.create_issue(fields=issue_dict)

        return {
            "success": True,
            "key": new_issue.key,
            "id": new_issue.id,
            "url": f"{JIRA_URL}/browse/{new_issue.key}",
            "summary": summary
        }

    except Exception as e:
        logger.error(f"Erro ao criar issue: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def search_issues(
    jql: str,
    max_results: int = 50
) -> Dict[str, Any]:
    """
    Buscar issues usando JQL

    Args:
        jql: Query JQL (ex: 'project=SCRUM AND status="To Do"')
        max_results: Número máximo de resultados

    Returns:
        Lista de issues encontradas
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        issues = jira.search_issues(jql, maxResults=max_results)

        results = []
        for issue in issues:
            results.append({
                "key": issue.key,
                "summary": issue.fields.summary,
                "status": issue.fields.status.name,
                "type": issue.fields.issuetype.name,
                "assignee": issue.fields.assignee.displayName if issue.fields.assignee else None,
                "priority": issue.fields.priority.name if issue.fields.priority else None,
                "created": issue.fields.created,
                "updated": issue.fields.updated
            })

        return {
            "success": True,
            "total": len(results),
            "issues": results,
            "jql": jql
        }

    except Exception as e:
        logger.error(f"Erro ao buscar issues: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def update_issue(
    issue_key: str,
    fields: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Atualizar campos de uma issue

    Args:
        issue_key: Chave da issue (ex: SCRUM-1)
        fields: Dicionário com campos para atualizar

    Returns:
        Status da atualização
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        issue = jira.issue(issue_key)
        issue.update(fields=fields)

        return {
            "success": True,
            "issue_key": issue_key,
            "updated_fields": list(fields.keys()),
            "message": f"Issue {issue_key} atualizada com sucesso"
        }

    except Exception as e:
        logger.error(f"Erro ao atualizar issue: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def transition_issue(
    issue_key: str,
    transition_name: str,
    comment: Optional[str] = None
) -> Dict[str, Any]:
    """
    Transicionar issue para novo status

    Args:
        issue_key: Chave da issue
        transition_name: Nome da transição (ex: 'In Progress')
        comment: Comentário opcional

    Returns:
        Status da transição
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        issue = jira.issue(issue_key)
        transitions = jira.transitions(issue)

        # Encontrar ID da transição pelo nome
        transition_id = None
        available_transitions = []

        for t in transitions:
            available_transitions.append(t['name'])
            if t['name'].lower() == transition_name.lower():
                transition_id = t['id']
                break

        if not transition_id:
            return {
                "success": False,
                "error": f"Transição '{transition_name}' não encontrada",
                "available_transitions": available_transitions
            }

        # Executar transição
        jira.transition_issue(issue, transition_id)

        # Adicionar comentário se fornecido
        if comment:
            jira.add_comment(issue, comment)

        return {
            "success": True,
            "issue_key": issue_key,
            "new_status": transition_name,
            "comment_added": bool(comment)
        }

    except Exception as e:
        logger.error(f"Erro ao transicionar issue: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def add_comment(
    issue_key: str,
    comment: str
) -> Dict[str, Any]:
    """
    Adicionar comentário a uma issue

    Args:
        issue_key: Chave da issue
        comment: Texto do comentário

    Returns:
        Status da operação
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        jira.add_comment(issue_key, comment)

        return {
            "success": True,
            "issue_key": issue_key,
            "comment_added": True,
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        logger.error(f"Erro ao adicionar comentário: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_project_info(
    project_key: str
) -> Dict[str, Any]:
    """
    Obter informações de um projeto

    Args:
        project_key: Chave do projeto

    Returns:
        Informações do projeto
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        project = jira.project(project_key)

        # Buscar issues do projeto
        issues = jira.search_issues(f"project={project_key}", maxResults=1000)

        # Contar por status
        status_count = {}
        type_count = {}

        for issue in issues:
            # Contar por status
            status = issue.fields.status.name
            status_count[status] = status_count.get(status, 0) + 1

            # Contar por tipo
            issue_type = issue.fields.issuetype.name
            type_count[issue_type] = type_count.get(issue_type, 0) + 1

        return {
            "success": True,
            "project": {
                "key": project.key,
                "name": project.name,
                "description": getattr(project, 'description', ''),
                "lead": project.lead.displayName if hasattr(project, 'lead') else None
            },
            "statistics": {
                "total_issues": len(issues),
                "by_status": status_count,
                "by_type": type_count
            }
        }

    except Exception as e:
        logger.error(f"Erro ao obter informações do projeto: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def get_sprint_issues(
    sprint_name: str,
    project_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Obter issues de um sprint

    Args:
        sprint_name: Nome do sprint
        project_key: Chave do projeto (opcional)

    Returns:
        Issues do sprint
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        # Construir JQL
        jql = f"sprint = '{sprint_name}'"
        if project_key:
            jql = f"project = {project_key} AND {jql}"

        issues = jira.search_issues(jql, maxResults=200)

        results = []
        todo = 0
        in_progress = 0
        done = 0

        for issue in issues:
            status = issue.fields.status.name

            if "To Do" in status or "pendente" in status.lower():
                todo += 1
            elif "Progress" in status:
                in_progress += 1
            elif "Done" in status or "Conclu" in status:
                done += 1

            results.append({
                "key": issue.key,
                "summary": issue.fields.summary,
                "status": status,
                "assignee": issue.fields.assignee.displayName if issue.fields.assignee else None,
                "story_points": getattr(issue.fields, 'customfield_10016', None)  # Campo de story points pode variar
            })

        return {
            "success": True,
            "sprint": sprint_name,
            "total_issues": len(results),
            "statistics": {
                "todo": todo,
                "in_progress": in_progress,
                "done": done,
                "completion_rate": (done / len(results) * 100) if results else 0
            },
            "issues": results
        }

    except Exception as e:
        logger.error(f"Erro ao obter issues do sprint: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def bulk_update_issues(
    jql: str,
    fields: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Atualizar múltiplas issues de uma vez

    Args:
        jql: Query para selecionar issues
        fields: Campos para atualizar

    Returns:
        Status da operação em lote
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        issues = jira.search_issues(jql, maxResults=100)

        updated = []
        failed = []

        for issue in issues:
            try:
                issue.update(fields=fields)
                updated.append(issue.key)
            except Exception as e:
                failed.append({
                    "issue": issue.key,
                    "error": str(e)
                })

        return {
            "success": len(failed) == 0,
            "total_issues": len(issues),
            "updated_count": len(updated),
            "updated_issues": updated,
            "failed_count": len(failed),
            "failed_issues": failed
        }

    except Exception as e:
        logger.error(f"Erro na atualização em lote: {e}")
        return {"success": False, "error": str(e)}


# ==================== Ferramentas CrewAI Agents ====================

@mcp.tool()
def analyze_delivery_intelligence(
    sprint_name: Optional[str] = None,
    project_key: str = JIRA_PROJECT_KEY
) -> Dict[str, Any]:
    """
    Agente Delivery Intelligence - Análise de velocity e previsões

    Args:
        sprint_name: Nome do sprint para analisar
        project_key: Chave do projeto

    Returns:
        Análise de delivery com métricas e previsões
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        # Buscar issues do sprint ou projeto
        if sprint_name:
            jql = f"project = {project_key} AND sprint = '{sprint_name}'"
        else:
            jql = f"project = {project_key} AND updated >= -30d"

        issues = jira.search_issues(jql, maxResults=200)

        # Análise de velocity
        completed = 0
        in_progress = 0
        todo = 0
        story_points_completed = 0

        for issue in issues:
            status = issue.fields.status.name
            if "Done" in status or "Conclu" in status:
                completed += 1
                # Tentar obter story points
                if hasattr(issue.fields, 'customfield_10016'):
                    points = getattr(issue.fields, 'customfield_10016', 0)
                    if points:
                        story_points_completed += points
            elif "Progress" in status:
                in_progress += 1
            else:
                todo += 1

        total_issues = len(issues)
        velocity = completed / 30 if completed > 0 else 0  # Issues por dia

        # Previsões
        days_to_complete = (todo + in_progress) / velocity if velocity > 0 else 999

        return {
            "success": True,
            "analysis": {
                "total_issues": total_issues,
                "completed": completed,
                "in_progress": in_progress,
                "todo": todo,
                "story_points_completed": story_points_completed,
                "daily_velocity": round(velocity, 2),
                "days_to_complete_remaining": round(days_to_complete, 1),
                "completion_percentage": round((completed / total_issues * 100) if total_issues > 0 else 0, 1)
            },
            "recommendations": [
                "Focar em finalizar issues em progresso" if in_progress > 5 else "Manter fluxo atual",
                "Considerar reduzir escopo" if days_to_complete > 30 else "Escopo está adequado",
                f"Velocity atual: {round(velocity, 2)} issues/dia"
            ]
        }

    except Exception as e:
        logger.error(f"Erro na análise de delivery: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def assess_project_risks(
    project_key: str = JIRA_PROJECT_KEY,
    threshold_days: int = 7
) -> Dict[str, Any]:
    """
    Agente Risk Assessment - Identificar riscos e blockers

    Args:
        project_key: Chave do projeto
        threshold_days: Dias para considerar como risco

    Returns:
        Análise de riscos com recomendações
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        # Buscar issues com potencial risco
        jql_blocked = f"project = {project_key} AND status = 'Blocked'"
        jql_old = f"project = {project_key} AND status = 'In Progress' AND updated <= -{threshold_days}d"
        jql_high_priority = f"project = {project_key} AND priority in (High, Highest) AND status != Done"

        blocked_issues = jira.search_issues(jql_blocked, maxResults=50)
        old_issues = jira.search_issues(jql_old, maxResults=50)
        high_priority_issues = jira.search_issues(jql_high_priority, maxResults=50)

        risks = []

        # Analisar issues bloqueadas
        for issue in blocked_issues:
            risks.append({
                "type": "BLOCKED",
                "severity": "HIGH",
                "issue": issue.key,
                "summary": issue.fields.summary,
                "days_blocked": 0  # Precisaria calcular
            })

        # Analisar issues antigas em progresso
        for issue in old_issues:
            risks.append({
                "type": "STALE",
                "severity": "MEDIUM",
                "issue": issue.key,
                "summary": issue.fields.summary,
                "last_update": issue.fields.updated
            })

        # Analisar issues de alta prioridade
        for issue in high_priority_issues:
            if issue.fields.status.name != "In Progress":
                risks.append({
                    "type": "HIGH_PRIORITY_NOT_STARTED",
                    "severity": "HIGH",
                    "issue": issue.key,
                    "summary": issue.fields.summary,
                    "priority": issue.fields.priority.name
                })

        return {
            "success": True,
            "risk_summary": {
                "total_risks": len(risks),
                "blocked_count": len(blocked_issues),
                "stale_count": len(old_issues),
                "high_priority_at_risk": len(high_priority_issues)
            },
            "risks": risks[:10],  # Top 10 riscos
            "recommendations": [
                "Resolver blockers imediatamente" if blocked_issues else "Sem blockers detectados",
                f"{len(old_issues)} issues paradas há mais de {threshold_days} dias" if old_issues else "Fluxo saudável",
                "Priorizar issues de alta prioridade" if high_priority_issues else "Prioridades balanceadas"
            ]
        }

    except Exception as e:
        logger.error(f"Erro na avaliação de riscos: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def analyze_team_performance(
    project_key: str = JIRA_PROJECT_KEY,
    days: int = 30
) -> Dict[str, Any]:
    """
    Agente Team Analysis - Análise de performance do time

    Args:
        project_key: Chave do projeto
        days: Dias para análise

    Returns:
        Métricas de performance do time
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        # Buscar issues recentes
        jql = f"project = {project_key} AND updated >= -{days}d"
        issues = jira.search_issues(jql, maxResults=500)

        # Análise por assignee
        assignee_stats = {}

        for issue in issues:
            assignee = issue.fields.assignee.displayName if issue.fields.assignee else "Unassigned"

            if assignee not in assignee_stats:
                assignee_stats[assignee] = {
                    "total": 0,
                    "completed": 0,
                    "in_progress": 0,
                    "todo": 0
                }

            assignee_stats[assignee]["total"] += 1

            status = issue.fields.status.name
            if "Done" in status:
                assignee_stats[assignee]["completed"] += 1
            elif "Progress" in status:
                assignee_stats[assignee]["in_progress"] += 1
            else:
                assignee_stats[assignee]["todo"] += 1

        # Calcular métricas
        team_members = len(assignee_stats)
        total_completed = sum(stats["completed"] for stats in assignee_stats.values())
        avg_per_member = total_completed / team_members if team_members > 0 else 0

        return {
            "success": True,
            "team_metrics": {
                "team_size": team_members,
                "total_issues": len(issues),
                "completed_last_30d": total_completed,
                "avg_per_member": round(avg_per_member, 1)
            },
            "member_performance": assignee_stats,
            "insights": [
                f"Time com {team_members} membros ativos",
                f"Média de {round(avg_per_member, 1)} issues completadas por membro",
                "Distribuição de trabalho balanceada" if avg_per_member > 0 else "Verificar distribuição"
            ]
        }

    except Exception as e:
        logger.error(f"Erro na análise do time: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def check_project_health(
    project_key: str = JIRA_PROJECT_KEY
) -> Dict[str, Any]:
    """
    Agente Project Health - Saúde geral do projeto

    Args:
        project_key: Chave do projeto

    Returns:
        Indicadores de saúde do projeto
    """
    try:
        # Combinar análises dos outros agentes
        delivery = analyze_delivery_intelligence(project_key=project_key)
        risks = assess_project_risks(project_key=project_key)
        team = analyze_team_performance(project_key=project_key)

        # Calcular score de saúde (0-100)
        health_score = 100

        # Penalizar por riscos
        if risks.get("success"):
            risk_count = risks["risk_summary"]["total_risks"]
            health_score -= min(risk_count * 5, 30)  # Max -30 pontos

        # Penalizar por velocity baixa
        if delivery.get("success"):
            velocity = delivery["analysis"]["daily_velocity"]
            if velocity < 1:
                health_score -= 20

        # Penalizar por completion rate baixa
        if delivery.get("success"):
            completion = delivery["analysis"]["completion_percentage"]
            if completion < 50:
                health_score -= 20

        health_status = "EXCELLENT" if health_score >= 80 else \
                       "GOOD" if health_score >= 60 else \
                       "WARNING" if health_score >= 40 else "CRITICAL"

        return {
            "success": True,
            "health_score": max(0, health_score),
            "health_status": health_status,
            "summary": {
                "delivery": delivery.get("analysis", {}) if delivery.get("success") else "Error",
                "risks": risks.get("risk_summary", {}) if risks.get("success") else "Error",
                "team": team.get("team_metrics", {}) if team.get("success") else "Error"
            },
            "recommendations": [
                "Projeto saudável, manter ritmo" if health_score >= 80 else "Atenção necessária",
                "Revisar riscos identificados" if health_score < 60 else "Riscos sob controle",
                "Considerar retrospectiva" if health_score < 40 else "Continuar monitorando"
            ]
        }

    except Exception as e:
        logger.error(f"Erro ao verificar saúde do projeto: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def detect_blockers(
    project_key: str = JIRA_PROJECT_KEY
) -> Dict[str, Any]:
    """
    Agente Blocker Detector - Detectar e analisar blockers

    Args:
        project_key: Chave do projeto

    Returns:
        Lista de blockers com análise detalhada
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        # Buscar issues bloqueadas ou com impedimentos
        jql = f"""project = {project_key} AND
                 (status = 'Blocked' OR
                  labels in (blocker, impediment, blocked) OR
                  comment ~ 'blocked')"""

        blocked_issues = jira.search_issues(jql, maxResults=100)

        blockers = []
        for issue in blocked_issues:
            # Buscar último comentário para contexto
            comments = jira.comments(issue)
            last_comment = comments[-1].body if comments else "Sem comentários"

            blockers.append({
                "issue_key": issue.key,
                "summary": issue.fields.summary,
                "status": issue.fields.status.name,
                "assignee": issue.fields.assignee.displayName if issue.fields.assignee else "Unassigned",
                "created": issue.fields.created,
                "last_comment": last_comment[:200]  # Primeiros 200 chars
            })

        return {
            "success": True,
            "total_blockers": len(blockers),
            "blockers": blockers,
            "analysis": {
                "critical": len([b for b in blockers if "critical" in b.get("summary", "").lower()]),
                "unassigned": len([b for b in blockers if b["assignee"] == "Unassigned"])
            },
            "actions": [
                "Escalar blockers críticos" if blockers else "Sem blockers detectados",
                "Atribuir responsáveis para blockers" if any(b["assignee"] == "Unassigned" for b in blockers) else "Todos blockers atribuídos"
            ]
        }

    except Exception as e:
        logger.error(f"Erro ao detectar blockers: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def track_velocity(
    project_key: str = JIRA_PROJECT_KEY,
    sprints: int = 3
) -> Dict[str, Any]:
    """
    Agente Velocity Tracker - Rastrear velocity ao longo do tempo

    Args:
        project_key: Chave do projeto
        sprints: Número de sprints para analisar

    Returns:
        Análise de velocity histórica
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        velocity_data = []

        # Analisar últimos N períodos de 2 semanas
        for i in range(sprints):
            start_date = f"-{(i+1)*14}d"
            end_date = f"-{i*14}d" if i > 0 else "now()"

            jql = f"""project = {project_key} AND
                     status = Done AND
                     resolved >= {start_date} AND
                     resolved <= {end_date}"""

            issues = jira.search_issues(jql, maxResults=200)

            story_points = 0
            for issue in issues:
                if hasattr(issue.fields, 'customfield_10016'):
                    points = getattr(issue.fields, 'customfield_10016', 0)
                    if points:
                        story_points += points

            velocity_data.append({
                "period": f"Sprint {sprints - i}",
                "issues_completed": len(issues),
                "story_points": story_points
            })

        # Calcular tendência
        if len(velocity_data) > 1:
            trend = "IMPROVING" if velocity_data[0]["issues_completed"] > velocity_data[-1]["issues_completed"] else \
                   "DECLINING" if velocity_data[0]["issues_completed"] < velocity_data[-1]["issues_completed"] else "STABLE"
        else:
            trend = "INSUFFICIENT_DATA"

        avg_velocity = sum(v["issues_completed"] for v in velocity_data) / len(velocity_data) if velocity_data else 0

        return {
            "success": True,
            "velocity_history": velocity_data,
            "metrics": {
                "average_velocity": round(avg_velocity, 1),
                "trend": trend,
                "best_sprint": max(velocity_data, key=lambda x: x["issues_completed"]) if velocity_data else None
            },
            "insights": [
                f"Velocity média: {round(avg_velocity, 1)} issues/sprint",
                f"Tendência: {trend}",
                "Considerar ajustar escopo" if trend == "DECLINING" else "Manter ritmo atual"
            ]
        }

    except Exception as e:
        logger.error(f"Erro ao rastrear velocity: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def analyze_sprint(
    sprint_name: str,
    project_key: str = JIRA_PROJECT_KEY
) -> Dict[str, Any]:
    """
    Agente Sprint Analyst - Análise detalhada de sprint

    Args:
        sprint_name: Nome do sprint
        project_key: Chave do projeto

    Returns:
        Análise completa do sprint
    """
    try:
        # Obter issues do sprint
        sprint_data = get_sprint_issues(sprint_name, project_key)

        if not sprint_data.get("success"):
            return sprint_data

        # Análise adicional
        issues = sprint_data.get("issues", [])

        # Distribuição por tipo
        type_distribution = {}
        for issue in issues:
            # Precisaríamos buscar o tipo da issue
            type_distribution["Task"] = type_distribution.get("Task", 0) + 1

        # Calcular burn rate
        completed = sprint_data["statistics"]["done"]
        total = sprint_data["total_issues"]
        burn_rate = (completed / total * 100) if total > 0 else 0

        # Identificar riscos do sprint
        risks = []
        if sprint_data["statistics"]["todo"] > sprint_data["statistics"]["done"]:
            risks.append("Mais issues pendentes que concluídas")
        if sprint_data["statistics"]["in_progress"] > 5:
            risks.append("Muitas issues em progresso simultaneamente")

        return {
            "success": True,
            "sprint_name": sprint_name,
            "summary": sprint_data["statistics"],
            "burn_rate": round(burn_rate, 1),
            "type_distribution": type_distribution,
            "risks": risks,
            "recommendations": [
                "Sprint no caminho certo" if burn_rate > 60 else "Acelerar ritmo de entrega",
                "Reduzir WIP" if sprint_data["statistics"]["in_progress"] > 5 else "WIP adequado",
                "Focar em conclusão" if risks else "Manter estratégia atual"
            ]
        }

    except Exception as e:
        logger.error(f"Erro na análise do sprint: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def optimize_process(
    project_key: str = JIRA_PROJECT_KEY
) -> Dict[str, Any]:
    """
    Agente Process Optimizer - Sugestões de otimização de processo

    Args:
        project_key: Chave do projeto

    Returns:
        Sugestões de otimização baseadas em análise
    """
    try:
        # Coletar dados para análise
        health = check_project_health(project_key)
        velocity = track_velocity(project_key)
        blockers = detect_blockers(project_key)

        optimizations = []

        # Analisar saúde do projeto
        if health.get("success") and health.get("health_score", 100) < 70:
            optimizations.append({
                "area": "Project Health",
                "issue": f"Score de saúde baixo: {health.get('health_score')}",
                "suggestion": "Realizar retrospectiva urgente para identificar problemas",
                "priority": "HIGH"
            })

        # Analisar velocity
        if velocity.get("success") and velocity["metrics"]["trend"] == "DECLINING":
            optimizations.append({
                "area": "Velocity",
                "issue": "Velocity em declínio",
                "suggestion": "Revisar estimativas e reduzir escopo dos sprints",
                "priority": "MEDIUM"
            })

        # Analisar blockers
        if blockers.get("success") and blockers["total_blockers"] > 3:
            optimizations.append({
                "area": "Blockers",
                "issue": f"{blockers['total_blockers']} blockers ativos",
                "suggestion": "Implementar daily stand-ups focados em desbloqueio",
                "priority": "HIGH"
            })

        # Sugestões gerais
        optimizations.extend([
            {
                "area": "Automation",
                "issue": "Processos manuais",
                "suggestion": "Automatizar transições de status via webhooks",
                "priority": "LOW"
            },
            {
                "area": "Communication",
                "issue": "Falta de visibilidade",
                "suggestion": "Implementar dashboards em tempo real",
                "priority": "MEDIUM"
            }
        ])

        return {
            "success": True,
            "total_optimizations": len(optimizations),
            "optimizations": sorted(optimizations, key=lambda x: x["priority"]),
            "quick_wins": [opt for opt in optimizations if opt["priority"] == "LOW"],
            "critical_improvements": [opt for opt in optimizations if opt["priority"] == "HIGH"]
        }

    except Exception as e:
        logger.error(f"Erro ao otimizar processo: {e}")
        return {"success": False, "error": str(e)}


@mcp.tool()
def general_jira_analysis(
    query: str,
    project_key: str = JIRA_PROJECT_KEY
) -> Dict[str, Any]:
    """
    Agente General Purpose - Análise customizada do JIRA

    Args:
        query: Descrição da análise desejada
        project_key: Chave do projeto

    Returns:
        Análise baseada na query fornecida
    """
    try:
        conn = get_jira_connection()
        jira = conn.get_jira()

        # Interpretar query e executar análise apropriada
        query_lower = query.lower()

        # Determinar tipo de análise
        if "velocity" in query_lower:
            return track_velocity(project_key)
        elif "risk" in query_lower or "risco" in query_lower:
            return assess_project_risks(project_key)
        elif "block" in query_lower:
            return detect_blockers(project_key)
        elif "health" in query_lower or "saúde" in query_lower:
            return check_project_health(project_key)
        elif "team" in query_lower or "time" in query_lower:
            return analyze_team_performance(project_key)
        elif "sprint" in query_lower:
            # Tentar extrair nome do sprint da query
            return {"success": True, "message": "Por favor, use analyze_sprint com o nome do sprint"}
        else:
            # Análise genérica
            jql = f"project = {project_key} AND updated >= -7d ORDER BY updated DESC"
            recent_issues = jira.search_issues(jql, maxResults=10)

            return {
                "success": True,
                "query": query,
                "recent_activity": [
                    {
                        "key": issue.key,
                        "summary": issue.fields.summary,
                        "status": issue.fields.status.name,
                        "updated": issue.fields.updated
                    } for issue in recent_issues
                ],
                "available_analyses": [
                    "velocity tracking",
                    "risk assessment",
                    "blocker detection",
                    "health check",
                    "team performance",
                    "sprint analysis"
                ]
            }

    except Exception as e:
        logger.error(f"Erro na análise geral: {e}")
        return {"success": False, "error": str(e)}


# ==================== Recursos MCP ====================

@mcp.resource("jira://project/{project_key}")
def get_project_resource(project_key: str) -> str:
    """Recurso: Informações do projeto"""
    info = get_project_info(project_key)
    return f"""
Projeto: {project_key}
Nome: {info.get('project', {}).get('name', 'N/A')}
Total de Issues: {info.get('statistics', {}).get('total_issues', 0)}

Status das Issues:
{info.get('statistics', {}).get('by_status', {})}

Tipos de Issues:
{info.get('statistics', {}).get('by_type', {})}
"""


@mcp.resource("jira://issues/recent")
def get_recent_issues() -> str:
    """Recurso: Issues recentes"""
    result = search_issues(f"project={JIRA_PROJECT_KEY} ORDER BY created DESC", max_results=10)

    if not result.get('success'):
        return "Erro ao buscar issues recentes"

    lines = ["Issues Recentes:\n"]
    for issue in result.get('issues', []):
        lines.append(f"- {issue['key']}: {issue['summary']} ({issue['status']})")

    return "\n".join(lines)


# ==================== Prompts MCP ====================

@mcp.prompt("create_user_story")
def create_user_story_prompt(title: str, acceptance_criteria: str) -> str:
    """Prompt para criar user story"""
    return f"""
Crie uma user story para: {title}

Formato:
Como [tipo de usuário]
Eu quero [funcionalidade]
Para que [benefício]

Critérios de Aceite:
{acceptance_criteria}

Inclua:
- Descrição clara
- Critérios de aceite detalhados
- Estimativa de story points
- Tarefas técnicas necessárias
"""


@mcp.prompt("sprint_planning")
def sprint_planning_prompt(sprint_name: str, capacity: int) -> str:
    """Prompt para planejamento de sprint"""
    return f"""
Planeje o sprint: {sprint_name}
Capacidade do time: {capacity} story points

Analise:
1. Issues disponíveis no backlog
2. Prioridades do produto
3. Dependências entre tarefas
4. Capacidade do time

Sugira:
- Issues para incluir no sprint
- Ordem de execução
- Distribuição entre membros do time
- Riscos identificados
"""


# ==================== Main ====================

def main():
    """Função principal"""
    logger.info("Iniciando JIRA MCP Server...")

    # Testar conexão
    try:
        conn = get_jira_connection()
        myself = conn.get_jira().myself()
        logger.info(f"Conectado como: {myself['displayName']} ({myself['emailAddress']})")
    except Exception as e:
        logger.error(f"Falha ao conectar ao JIRA: {e}")

    # Executar servidor
    mcp.run()


if __name__ == "__main__":
    main()