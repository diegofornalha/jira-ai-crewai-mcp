#!/usr/bin/env python3
"""
Integração MCP para JIRA AI CrewAI
Expõe as funcionalidades como ferramentas MCP que o Claude pode usar
"""

import asyncio
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

# Importar nossos serviços
from core.jira_service import JiraService
from core.crew_service import CrewService
from core.graphrag_service import GraphRAGService
from core.neo4j_service import Neo4jService
from core.claude_service import ClaudeService
from config import Settings

# Inicializar serviços
settings = Settings()
neo4j_service = Neo4jService(settings)
claude_service = ClaudeService(settings)
jira_service = JiraService(settings)
crew_service = CrewService(claude_service, settings)
graphrag_service = GraphRAGService(neo4j_service, claude_service, settings)


class JiraAICrewAIMCP:
    """
    Classe que expõe todas as funcionalidades como métodos MCP
    Pode ser chamada diretamente pelo Claude através de ferramentas customizadas
    """

    # ==================== JIRA Operations ====================

    @staticmethod
    async def jira_get_issues(
        project_key: Optional[str] = None,
        jql: Optional[str] = None,
        max_results: int = 50
    ) -> Dict[str, Any]:
        """Busca issues do JIRA"""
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
            return {"status": "error", "message": str(e)}

    @staticmethod
    async def jira_get_sprint(sprint_id: str) -> Dict[str, Any]:
        """Busca dados de um sprint específico"""
        try:
            sprint_data = await jira_service.get_sprint_data(sprint_id)
            return {
                "status": "success",
                "sprint": sprint_data
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @staticmethod
    async def jira_create_issue(
        project_key: str,
        summary: str,
        description: str,
        issue_type: str = "Task",
        priority: str = "Medium"
    ) -> Dict[str, Any]:
        """Cria uma nova issue no JIRA"""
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
            return {"status": "error", "message": str(e)}

    # ==================== CrewAI Intelligence ====================

    @staticmethod
    async def crew_analyze_sprint(
        sprint_name: str,
        sprint_id: Optional[str] = None,
        issues: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """Analisa um sprint usando CrewAI agents"""
        try:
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
            return {"status": "error", "message": str(e)}

    @staticmethod
    async def crew_detect_patterns(issues: List[Dict]) -> Dict[str, Any]:
        """Detecta padrões em issues usando CrewAI"""
        try:
            patterns = await crew_service.detect_patterns(issues)
            return {
                "status": "success",
                "patterns": patterns
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}

    @staticmethod
    async def crew_mastra_orchestration(
        task: str,
        context: Dict[str, Any],
        agents: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Orquestração estilo Mastra (migrado para CrewAI)"""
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
            return {"status": "error", "message": str(e)}

    # ==================== GraphRAG Search ====================

    @staticmethod
    async def graphrag_search(
        question: str,
        search_type: str = "local",
        max_results: int = 10
    ) -> Dict[str, Any]:
        """Busca usando GraphRAG"""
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
            return {"status": "error", "message": str(e)}

    @staticmethod
    async def graphrag_add_entity(
        name: str,
        entity_type: str,
        properties: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Adiciona entidade ao grafo"""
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
            return {"status": "error", "message": str(e)}

    # ==================== Combined Intelligence ====================

    @staticmethod
    async def analyze_project_health(
        project_key: str,
        include_patterns: bool = True,
        include_risks: bool = True,
        include_recommendations: bool = True
    ) -> Dict[str, Any]:
        """Análise completa da saúde do projeto"""
        try:
            # Buscar issues do projeto
            issues = await jira_service.get_issues(
                jql=f"project = {project_key}",
                max_results=100
            )

            result = {
                "project_key": project_key,
                "total_issues": len(issues),
                "timestamp": datetime.now().isoformat()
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
            return {"status": "error", "message": str(e)}

    @staticmethod
    async def smart_sprint_planning(
        project_key: str,
        team_velocity: int,
        sprint_duration_days: int = 14
    ) -> Dict[str, Any]:
        """Planejamento inteligente de sprint"""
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
            return {"status": "error", "message": str(e)}


# Função auxiliar para executar métodos async
def run_mcp_function(func_name: str, **kwargs) -> Dict[str, Any]:
    """
    Função auxiliar para executar métodos MCP de forma síncrona
    Útil para integração com ferramentas que não suportam async
    """
    mcp = JiraAICrewAIMCP()
    func = getattr(mcp, func_name)

    # Criar novo event loop se necessário
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    # Executar função async
    result = loop.run_until_complete(func(**kwargs))
    return result


# Lista de todas as ferramentas disponíveis
MCP_TOOLS = {
    "jira_get_issues": "Busca issues do JIRA",
    "jira_get_sprint": "Busca dados de um sprint",
    "jira_create_issue": "Cria nova issue no JIRA",
    "crew_analyze_sprint": "Analisa sprint com CrewAI",
    "crew_detect_patterns": "Detecta padrões em issues",
    "crew_mastra_orchestration": "Orquestração Mastra/CrewAI",
    "graphrag_search": "Busca usando GraphRAG",
    "graphrag_add_entity": "Adiciona entidade ao grafo",
    "analyze_project_health": "Análise completa de saúde do projeto",
    "smart_sprint_planning": "Planejamento inteligente de sprint"
}


if __name__ == "__main__":
    # Teste básico
    print("🚀 JIRA AI CrewAI MCP Integration")
    print("\n📋 Ferramentas disponíveis:")
    for tool, desc in MCP_TOOLS.items():
        print(f"  • {tool}: {desc}")

    print("\n✅ Integração MCP pronta para uso!")
    print("Use run_mcp_function() para executar qualquer ferramenta.")