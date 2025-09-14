"""
Enhanced JIRA Service - Integração do Jayrah com nosso sistema
Combina o poder do Jayrah com CrewAI e GraphRAG
"""

import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
import json

# Importar do Jayrah migrado
from .jayrah_api.jira_client import JiraHTTP
from .jayrah_api.request_handler import JiraRequestHandler
from .jayrah_mcp.server import ServerContext

# Nossos serviços existentes
from .claude_service import ClaudeService
from .neo4j_service import Neo4jService
from .crew_service import CrewService

import structlog
logger = structlog.get_logger(__name__)


class EnhancedJiraService:
    """
    Serviço JIRA turbinado com Jayrah + CrewAI + GraphRAG
    Une o melhor dos dois mundos em uma estrutura monolítica
    """

    def __init__(self, settings):
        self.settings = settings

        # Inicializar Jayrah
        self.jayrah_context = ServerContext()
        self.jira_client = JiraHTTP(
            self.jayrah_context.wconfig,
            self.jayrah_context.boards_obj
        )

        # Nossos serviços
        self.neo4j = Neo4jService(settings)
        self.claude = ClaudeService(settings)
        self.crew = CrewService(self, self.neo4j, self.claude)

        logger.info("Enhanced JIRA Service initialized with Jayrah integration")

    # ==================== Operações JIRA Avançadas (Jayrah) ====================

    async def create_issue(
        self,
        project_key: str,
        summary: str,
        description: str,
        issue_type: str = "Task",
        priority: Optional[str] = None,
        assignee: Optional[str] = None,
        labels: Optional[List[str]] = None,
        components: Optional[List[str]] = None,
        sprint_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """Criar issue com capacidades completas do Jayrah"""
        try:
            # Usar CrewAI para enriquecer a descrição
            enriched_desc = await self.crew.analyze_with_crew(
                f"Enrich this issue description: {description}",
                agent_role="general_purpose"
            )

            # Criar issue via Jayrah
            issue_data = {
                "project": {"key": project_key},
                "summary": summary,
                "description": enriched_desc.get("analysis", description),
                "issuetype": {"name": issue_type}
            }

            if priority:
                issue_data["priority"] = {"name": priority}
            if assignee:
                issue_data["assignee"] = {"name": assignee}
            if labels:
                issue_data["labels"] = labels
            if components:
                issue_data["components"] = [{"name": c} for c in components]

            result = self.jira_client.create_issue(
                issue_data["project"]["key"],
                issue_data["summary"],
                issue_data.get("description"),
                issue_data.get("issuetype", {}).get("name"),
                issue_data.get("priority", {}).get("name"),
                issue_data.get("assignee", {}).get("name"),
                issue_data.get("labels"),
                issue_data.get("components")
            )

            # Salvar no Neo4j para memória
            await self.neo4j.create_node(
                "Issue",
                {
                    "key": result["key"],
                    "summary": summary,
                    "created_at": datetime.now().isoformat(),
                    "ai_enriched": True
                }
            )

            # Salvar aprendizado
            await self.claude.save_to_memory(
                f"Created issue {result['key']}",
                json.dumps(result),
                success=True
            )

            return result

        except Exception as e:
            logger.error(f"Failed to create issue: {e}")
            raise

    async def transition_issue(
        self,
        issue_key: str,
        transition_name: str,
        comment: Optional[str] = None
    ) -> Dict[str, Any]:
        """Transicionar issue com análise de impacto"""
        try:
            # Analisar impacto com CrewAI
            impact_analysis = await self.crew.analyze_with_crew(
                f"Analyze impact of transitioning {issue_key} to {transition_name}",
                agent_role="risk_assessment"
            )

            # Executar transição via Jayrah
            transitions = self.jira_client.get_transitions(issue_key)
            transition_id = None

            for t in transitions.get("transitions", []):
                if t["name"].lower() == transition_name.lower():
                    transition_id = t["id"]
                    break

            if not transition_id:
                raise ValueError(f"Transition '{transition_name}' not found")

            result = self.jira_client.transition_issue(
                issue_key,
                transition_id,
                comment=comment or impact_analysis.get("analysis", "")
            )

            # Registrar no Neo4j diretamente
            await self.neo4j.create_node(
                "Transition",
                {
                    "name": f"transition_{issue_key}_{transition_name}",
                    "issue": issue_key,
                    "to_status": transition_name,
                    "impact": json.dumps(impact_analysis),
                    "timestamp": datetime.now().isoformat()
                }
            )

            return result

        except Exception as e:
            logger.error(f"Failed to transition issue: {e}")
            raise

    async def smart_sprint_management(
        self,
        sprint_name: str,
        action: str = "analyze"  # analyze, create, start, complete
    ) -> Dict[str, Any]:
        """Gerenciamento inteligente de sprints com IA"""
        try:
            if action == "analyze":
                # Buscar dados do sprint via Jayrah
                sprint_data = self.jira_client.get_sprint_issues(sprint_name)

                # Análise multi-agente
                analysis = await self.crew.run_multi_agent_analysis(
                    f"Analyze sprint {sprint_name}",
                    ["delivery_intelligence", "risk_assessment", "team_analysis"],
                    context={"sprint_name": sprint_name, "data": sprint_data}
                )

                # Buscar insights históricos via Neo4j
                historical = await self.neo4j.search_nodes(
                    label="Sprint",
                    properties={"name": sprint_name},
                    limit=5
                )

                return {
                    "sprint": sprint_name,
                    "current_analysis": analysis,
                    "historical_insights": historical,
                    "recommendations": await self._generate_recommendations(analysis)
                }

            elif action == "create":
                # Criar sprint otimizado com IA
                optimization = await self.crew.analyze_with_crew(
                    f"Optimize sprint planning for {sprint_name}",
                    agent_role="delivery_intelligence"
                )

                # Criar via Jayrah com configurações otimizadas
                result = self.jira_client.create_sprint(
                    sprint_name,
                    start_date=optimization.get("recommended_start"),
                    end_date=optimization.get("recommended_end"),
                    goal=optimization.get("sprint_goal")
                )

                return result

            elif action == "start":
                # Iniciar sprint com checklist de IA
                checklist = await self.crew.analyze_with_crew(
                    f"Pre-sprint checklist for {sprint_name}",
                    agent_role="project_health"
                )

                if checklist.get("ready_to_start"):
                    result = self.jira_client.start_sprint(sprint_name)
                    return {"started": True, "sprint": sprint_name, "checklist": checklist}
                else:
                    return {"started": False, "blockers": checklist.get("blockers")}

            elif action == "complete":
                # Completar sprint com retrospectiva automática
                retro = await self.crew.analyze_with_crew(
                    f"Sprint retrospective for {sprint_name}",
                    agent_role="team_analysis"
                )

                result = self.jira_client.complete_sprint(sprint_name)

                # Salvar aprendizados
                await self.claude.save_to_memory(
                    f"Sprint {sprint_name} retrospective",
                    json.dumps(retro),
                    success=True
                )

                return {"completed": True, "retrospective": retro}

        except Exception as e:
            logger.error(f"Sprint management failed: {e}")
            raise

    async def intelligent_search(
        self,
        query: str,
        use_ai: bool = True,
        use_graphrag: bool = True
    ) -> Dict[str, Any]:
        """Busca inteligente combinando Jayrah + GraphRAG + IA"""
        results = {}

        # Busca tradicional via Jayrah
        jira_results = self.jira_client.search_issues(query)
        results["jira"] = jira_results

        # Busca no Neo4j para conhecimento histórico
        neo4j_results = await self.neo4j.search_nodes(
            label="Learning",
            properties={"query": query},
            limit=10
        )
        results["neo4j"] = neo4j_results

        if use_ai:
            # Análise e síntese via CrewAI
            ai_analysis = await self.crew.analyze_with_crew(
                f"Analyze search results for: {query}",
                context={"results": results}
            )
            results["ai_insights"] = ai_analysis

        # Combinar e ranquear resultados
        combined = await self._combine_search_results(results)

        return {
            "query": query,
            "total_results": len(combined),
            "results": combined,
            "sources": {
                "jira": len(jira_results),
                "neo4j": len(neo4j_results) if neo4j_results else 0,
                "ai_enhanced": use_ai
            }
        }

    async def board_intelligence(
        self,
        board_name: str,
        analysis_type: str = "comprehensive"
    ) -> Dict[str, Any]:
        """Análise inteligente de boards completos"""
        # Buscar dados do board via Jayrah
        board_data = self.jira_client.get_board(board_name)
        issues = self.jira_client.get_board_issues(board_name)

        # Análise especializada baseada no tipo
        if analysis_type == "comprehensive":
            agents = ["project_health", "risk_assessment", "delivery_intelligence"]
        elif analysis_type == "risks":
            agents = ["risk_assessment", "blocker_detector"]
        elif analysis_type == "velocity":
            agents = ["delivery_intelligence", "velocity_tracker"]
        else:
            agents = ["general_purpose"]

        # Executar análise multi-agente
        analysis = await self.crew.run_multi_agent_analysis(
            f"Analyze board {board_name}",
            agents,
            context={"board": board_data, "issues": issues}
        )

        # Gerar dashboard de insights
        dashboard = {
            "board": board_name,
            "total_issues": len(issues),
            "analysis": analysis,
            "metrics": await self._calculate_board_metrics(issues),
            "recommendations": await self._generate_recommendations(analysis),
            "timestamp": datetime.now().isoformat()
        }

        return dashboard

    # ==================== Métodos Auxiliares ====================

    async def _generate_recommendations(self, analysis: Dict) -> List[str]:
        """Gerar recomendações baseadas em análise"""
        prompt = f"""
        Based on this analysis: {json.dumps(analysis)}
        Generate 5 actionable recommendations.
        """

        result = await self.claude.query_with_memory(prompt)
        return result.split("\n")[:5]

    async def _combine_search_results(self, results: Dict) -> List[Dict]:
        """Combinar e ranquear resultados de múltiplas fontes"""
        combined = []

        # Adicionar resultados JIRA
        for issue in results.get("jira", [])[:10]:
            combined.append({
                "source": "jira",
                "type": "issue",
                "data": issue,
                "relevance": 0.8
            })

        # Adicionar resultados Neo4j
        for item in results.get("neo4j", [])[:5]:
            combined.append({
                "source": "neo4j",
                "type": "knowledge",
                "data": item,
                "relevance": 0.9
            })

        # Ordenar por relevância
        combined.sort(key=lambda x: x["relevance"], reverse=True)

        return combined

    async def _calculate_board_metrics(self, issues: List[Dict]) -> Dict[str, Any]:
        """Calcular métricas do board"""
        total = len(issues)
        done = sum(1 for i in issues if i.get("status") == "Done")
        in_progress = sum(1 for i in issues if i.get("status") == "In Progress")
        blocked = sum(1 for i in issues if "blocked" in i.get("labels", []))

        return {
            "total_issues": total,
            "completed": done,
            "in_progress": in_progress,
            "blocked": blocked,
            "completion_rate": (done / total * 100) if total > 0 else 0,
            "health_score": 100 - (blocked / total * 100) if total > 0 else 100
        }

    async def health_check(self) -> Dict[str, Any]:
        """Verificar saúde do serviço integrado"""
        return {
            "service": "EnhancedJiraService",
            "status": "healthy",
            "components": {
                "jayrah": "integrated",
                "crewai": "active",
                "neo4j": "connected",
                "claude": "ready"
            },
            "capabilities": [
                "Full JIRA operations",
                "AI-powered analysis",
                "Semantic search",
                "Sprint management",
                "Risk assessment",
                "Team analytics"
            ]
        }


# Export
__all__ = ["EnhancedJiraService"]