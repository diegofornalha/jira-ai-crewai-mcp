#!/usr/bin/env python3
"""
MCP JIRA AI CrewAI Server
Servidor MCP completo para JIRA com IA, CrewAI e GraphRAG
"""

import logging
import os
import asyncio
from typing import Any, Optional, Dict, List
from datetime import datetime
from mcp.server.fastmcp import FastMCP
import json

# Importar nossos serviços
from core.jira_service import JiraService
from core.crew_service import CrewService
from core.graphrag_service import GraphRAGService
from core.neo4j_service import Neo4jService
from core.claude_service import ClaudeService
from config import Settings

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# Criar servidor MCP
mcp = FastMCP("jira-ai-crewai")

# Inicializar serviços
settings = Settings()
neo4j_service = Neo4jService(settings)
claude_service = ClaudeService(settings)
jira_service = JiraService(settings)
crew_service = CrewService(claude_service, settings)
graphrag_service = GraphRAGService(neo4j_service, claude_service, settings)


# ==================== JIRA Tools ====================

@mcp.tool()
async def jira_get_issues(
    project_key: Optional[str] = None,
    jql: Optional[str] = None,
    max_results: int = 50
) -> Dict[str, Any]:
    """
    Busca issues do JIRA

    Args:
        project_key: Chave do projeto JIRA
        jql: Query JQL customizada
        max_results: Máximo de resultados

    Returns:
        Lista de issues do JIRA
    """
    try:
        if jql:
            issues = await jira_service.get_issues(jql=jql, max_results=max_results)
        elif project_key:
            issues = await jira_service.get_issues(
                jql=f"project = {project_key}",
                max_results=max_results
            )
        else:
            issues = await jira_service.get_issues(max_results=max_results)

        return {
            "status": "success",
            "count": len(issues),
            "issues": issues
        }
    except Exception as e:
        logger.error(f"Erro ao buscar issues: {e}")
        return {"status": "error", "message": str(e)}


@mcp.tool()
async def jira_get_sprint(sprint_id: str) -> Dict[str, Any]:
    """
    Busca dados de um sprint específico

    Args:
        sprint_id: ID do sprint

    Returns:
        Dados do sprint incluindo issues e métricas
    """
    try:
        sprint_data = await jira_service.get_sprint_data(sprint_id)
        return {
            "status": "success",
            "sprint": sprint_data
        }
    except Exception as e:
        logger.error(f"Erro ao buscar sprint: {e}")
        return {"status": "error", "message": str(e)}


@mcp.tool()
async def jira_create_issue(
    project_key: str,
    summary: str,
    description: str,
    issue_type: str = "Task",
    priority: str = "Medium"
) -> Dict[str, Any]:
    """
    Cria uma nova issue no JIRA

    Args:
        project_key: Chave do projeto
        summary: Resumo da issue
        description: Descrição detalhada
        issue_type: Tipo da issue (Task, Bug, Story, etc)
        priority: Prioridade (Highest, High, Medium, Low, Lowest)

    Returns:
        Issue criada
    """
    try:
        issue = await jira_service.create_issue(
            project_key=project_key,
            summary=summary,
            description=description,
            issue_type=issue_type,
            priority=priority
        )
        return {
            "status": "success",
            "issue": issue
        }
    except Exception as e:
        logger.error(f"Erro ao criar issue: {e}")
        return {"status": "error", "message": str(e)}


# ==================== CrewAI Tools ====================

@mcp.tool()
async def crew_analyze_sprint(
    sprint_name: str,
    sprint_id: Optional[str] = None,
    issues: Optional[List[Dict]] = None
) -> Dict[str, Any]:
    """
    Analisa um sprint usando CrewAI agents

    Args:
        sprint_name: Nome do sprint
        sprint_id: ID do sprint (opcional)
        issues: Lista de issues (opcional)

    Returns:
        Análise completa do sprint com insights e recomendações
    """
    try:
        # Se não tiver issues, buscar do JIRA
        if not issues and sprint_id:
            sprint_data = await jira_service.get_sprint_data(sprint_id)
            issues = sprint_data.get("issues", [])

        sprint_data = {
            "name": sprint_name,
            "id": sprint_id,
            "issues": issues or []
        }

        analysis = await crew_service.analyze_sprint(sprint_data)

        return {
            "status": "success",
            "analysis": analysis
        }
    except Exception as e:
        logger.error(f"Erro na análise do sprint: {e}")
        return {"status": "error", "message": str(e)}


@mcp.tool()
async def crew_detect_patterns(issues: List[Dict]) -> Dict[str, Any]:
    """
    Detecta padrões em issues usando CrewAI

    Args:
        issues: Lista de issues para análise

    Returns:
        Padrões detectados e anomalias
    """
    try:
        patterns = await crew_service.detect_patterns(issues)
        return {
            "status": "success",
            "patterns": patterns
        }
    except Exception as e:
        logger.error(f"Erro na detecção de padrões: {e}")
        return {"status": "error", "message": str(e)}


@mcp.tool()
async def crew_mastra_orchestration(
    task: str,
    context: Dict[str, Any],
    agents: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Orquestração estilo Mastra (migrado para CrewAI)

    Args:
        task: Tarefa a ser executada
        context: Contexto para os agentes
        agents: Lista de agentes a usar (jira, delivery, graph)

    Returns:
        Resultado da orquestração com síntese
    """
    try:
        result = await crew_service.mastra_style_orchestration(
            task=task,
            context=context,
            agent_names=agents
        )
        return {
            "status": "success",
            "result": result
        }
    except Exception as e:
        logger.error(f"Erro na orquestração: {e}")
        return {"status": "error", "message": str(e)}


@mcp.tool()
async def crew_delivery_intelligence(
    sprint_id: str,
    remaining_points: int
) -> Dict[str, Any]:
    """
    Análise de inteligência de entrega

    Args:
        sprint_id: ID do sprint
        remaining_points: Pontos restantes

    Returns:
        Análise de velocidade e previsões
    """
    try:
        result = await crew_service.delivery_intelligence(
            sprint_id=sprint_id,
            remaining_points=remaining_points
        )
        return {
            "status": "success",
            "intelligence": result
        }
    except Exception as e:
        logger.error(f"Erro na inteligência de entrega: {e}")
        return {"status": "error", "message": str(e)}


# ==================== GraphRAG Tools ====================

@mcp.tool()
async def graphrag_search(
    question: str,
    search_type: str = "local",
    max_results: int = 10
) -> Dict[str, Any]:
    """
    Busca usando GraphRAG

    Args:
        question: Pergunta ou consulta
        search_type: Tipo de busca (local, global, hybrid)
        max_results: Máximo de resultados

    Returns:
        Resultados da busca com contexto enriquecido
    """
    try:
        if search_type == "local":
            results = await graphrag_service.local_search(question, max_results)
        elif search_type == "global":
            results = await graphrag_service.global_search(question)
        else:
            results = await graphrag_service.hybrid_search(question, max_results)

        return {
            "status": "success",
            "results": results
        }
    except Exception as e:
        logger.error(f"Erro na busca GraphRAG: {e}")
        return {"status": "error", "message": str(e)}


@mcp.tool()
async def graphrag_add_entity(
    name: str,
    entity_type: str,
    properties: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Adiciona entidade ao grafo

    Args:
        name: Nome da entidade
        entity_type: Tipo da entidade
        properties: Propriedades adicionais

    Returns:
        Entidade criada
    """
    try:
        entity = await graphrag_service.add_entity(
            name=name,
            entity_type=entity_type,
            properties=properties
        )
        return {
            "status": "success",
            "entity": entity
        }
    except Exception as e:
        logger.error(f"Erro ao adicionar entidade: {e}")
        return {"status": "error", "message": str(e)}


@mcp.tool()
async def graphrag_find_communities() -> Dict[str, Any]:
    """
    Encontra comunidades no grafo

    Returns:
        Comunidades detectadas com suas conexões
    """
    try:
        communities = await graphrag_service.find_communities()
        return {
            "status": "success",
            "communities": communities
        }
    except Exception as e:
        logger.error(f"Erro ao encontrar comunidades: {e}")
        return {"status": "error", "message": str(e)}


# ==================== Combined Intelligence Tools ====================

@mcp.tool()
async def analyze_project_health(
    project_key: str,
    include_patterns: bool = True,
    include_risks: bool = True,
    include_recommendations: bool = True
) -> Dict[str, Any]:
    """
    Análise completa da saúde do projeto

    Args:
        project_key: Chave do projeto JIRA
        include_patterns: Incluir detecção de padrões
        include_risks: Incluir avaliação de riscos
        include_recommendations: Incluir recomendações

    Returns:
        Análise completa da saúde do projeto
    """
    try:
        # Buscar issues do projeto
        issues = await jira_service.get_issues(
            jql=f"project = {project_key}",
            max_results=100
        )

        result = {
            "project_key": project_key,
            "total_issues": len(issues)
        }

        # Detectar padrões
        if include_patterns:
            patterns = await crew_service.detect_patterns(issues)
            result["patterns"] = patterns

        # Avaliar riscos
        if include_risks:
            risks = await crew_service.risk_assessment({
                "project_key": project_key,
                "issues": issues
            })
            result["risks"] = risks

        # Gerar recomendações
        if include_recommendations:
            recommendations = await crew_service.generate_recommendations({
                "project_key": project_key,
                "issues": issues,
                "patterns": result.get("patterns"),
                "risks": result.get("risks")
            })
            result["recommendations"] = recommendations

        # Buscar insights do GraphRAG
        graph_insights = await graphrag_service.hybrid_search(
            f"Project {project_key} insights and improvements",
            max_results=5
        )
        result["graph_insights"] = graph_insights

        # Salvar análise na memória
        await claude_service.save_to_memory(
            f"Project health analysis for {project_key}",
            json.dumps(result),
            success=True
        )

        return {
            "status": "success",
            "analysis": result
        }

    except Exception as e:
        logger.error(f"Erro na análise de saúde do projeto: {e}")
        return {"status": "error", "message": str(e)}


@mcp.tool()
async def smart_sprint_planning(
    project_key: str,
    team_velocity: int,
    sprint_duration_days: int = 14
) -> Dict[str, Any]:
    """
    Planejamento inteligente de sprint

    Args:
        project_key: Chave do projeto
        team_velocity: Velocidade média do time
        sprint_duration_days: Duração do sprint em dias

    Returns:
        Plano de sprint otimizado com sugestões
    """
    try:
        # Buscar backlog
        backlog = await jira_service.get_issues(
            jql=f"project = {project_key} AND status = 'To Do' ORDER BY priority DESC",
            max_results=50
        )

        # Usar CrewAI para planejar
        planning_context = {
            "project_key": project_key,
            "backlog": backlog,
            "team_velocity": team_velocity,
            "sprint_duration": sprint_duration_days
        }

        # Orquestração com agentes especializados
        plan = await crew_service.mastra_style_orchestration(
            task="Plan optimal sprint based on velocity and priorities",
            context=planning_context,
            agent_names=["planning", "delivery", "jira"]
        )

        # Buscar contexto histórico
        historical_context = await graphrag_service.local_search(
            f"Sprint planning best practices for {project_key}",
            max_results=3
        )

        result = {
            "sprint_plan": plan,
            "historical_insights": historical_context,
            "estimated_completion": f"{sprint_duration_days} days",
            "recommended_issues": backlog[:team_velocity]
        }

        return {
            "status": "success",
            "planning": result
        }

    except Exception as e:
        logger.error(f"Erro no planejamento de sprint: {e}")
        return {"status": "error", "message": str(e)}


# ==================== Server Lifecycle ====================

@mcp.init()
async def initialize():
    """Inicializa o servidor MCP"""
    logger.info("🚀 Iniciando MCP JIRA AI CrewAI Server...")

    try:
        # Verificar conexões
        neo4j_health = await neo4j_service.health_check()
        crew_health = await crew_service.health_check()

        logger.info(f"✅ Neo4j: {neo4j_health}")
        logger.info(f"✅ CrewAI: {crew_health}")
        logger.info("✅ MCP Server iniciado com sucesso!")

    except Exception as e:
        logger.error(f"❌ Erro na inicialização: {e}")
        raise


if __name__ == "__main__":
    # Executar servidor MCP
    import sys

    logger.info("MCP JIRA AI CrewAI Server - 100% Python")
    logger.info("Servidor MCP com JIRA, CrewAI, GraphRAG e Neo4j")

    # O FastMCP cuida do loop de eventos
    mcp.run()