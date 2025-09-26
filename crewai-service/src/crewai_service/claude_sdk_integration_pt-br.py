"""
Claude Code SDK integration para CrewAI microservice.
Replaces direct Anthropic api Uso with Claude Code SDK.
"""

import asyncio
import json
from typing import Any, Dict, List, Optional, AsyncGenerator
from pathlib import Path

import structlog
from claude_code_sdk import ClaudeCodeOptions, ClaudeSDKClient, query
from claude_code_sdk.types import AssistantMessage, TextBlock, UserMessage

logger = structlog.get_logger(__name__)


class ClaudeSDKService:
    """Service para interacting with Claude using Claude Code SDK."""

    def __init__(self, working_dir: Optional[Path] = None):
        """
        Initialize Claude SDK Service.

        Args:
            working_dir: Working directory for Claude Code operations
        """
        self.working_dir = working_dir or Path.cwd()
        self.Opções = None
        self._setup_options()

    def _setup_options(self):
        """Setup Claude Code options."""
        self.options = ClaudeCodeOptions(
            cwd=str(self.working_dir),
            permission_mode="bypassPermissions",  # para automation
            verbose_level=1,
            streaming=True,
            allowed_tools=["Read", "Write", "Edit", "Bash", "Grep", "Glob"],
            add_dirs=[str(self.working_dir)]
        )

    async def simple_query(self, prompt: str) -> str:
        """
        Send a simple query to Claude and obter the response.

        Args:
            prompt: The prompt to send to Claude

        Retorna:
            The response from Claude
        """
        try:
            messages = []
            async for msg in query(prompt=prompt, options=self.options):
                if isinstance(msg, AssistantMessage):
                    for block in msg.content:
                        if isinstance(block, TextBlock):
                            messages.append(block.text)

            return "\n".join(messages)
        except Exception as e:
            logger.error("Error in simple_query", error=str(e))
            raise

    async def streaming_query(self, prompt: str) -> AsyncGenerator[str, None]:
        """
        Send a query to Claude and stream the response.

        Args:
            prompt: The prompt to send to Claude

        Yields:
            Response chunks from Claude
        """
        try:
            async for msg in query(prompt=prompt, options=self.options):
                if isinstance(msg, AssistantMessage):
                    for block in msg.content:
                        if isinstance(block, TextBlock):
                            yield block.text
        except Exception as e:
            logger.error("Error in streaming_query", error=str(e))
            raise

    async def analyze_jira_data(self, data: Dict[str, Any], analysis_type: str) -> Dict[str, Any]:
        """
        Analyze JIRA data using Claude.

        Args:
            data: JIRA data to analyze
            analysis_type: tipo of analysis to perform

        Retorna:
            Analysis results
        """
        prompt = self._build_analysis_prompt(data, analysis_type)

        try:
            response = await self.simple_query(prompt)

            # tentar to parse as JSON se possible
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                return {
                    "analysis_type": analysis_type,
                    "result": response,
                    "raw_text": True
                }
        except Exception as e:
            logger.error("Error analyzing JIRA data", error=str(e), analysis_type=analysis_type)
            raise

    def _build_analysis_prompt(self, data: Dict[str, Any], analysis_type: str) -> str:
        """Build analysis prompt based on tipo."""
        prompts = {
            "sprint_health": f"""
                Analyze the following sprint data and provide insights on sprint health:
                {json.dumps(data, indent=2)}

                Please provide:
                1. Overall sprint health score (1-10)
                2. Key risks and issues
                3. Recommendations for improvement
                4. Team velocity trends

                Return the analysis as JSON.
            """,

            "issue_patterns": f"""
                Analyze the following JIRA issues for patterns:
                {json.dumps(data, indent=2)}

                Identify:
                1. Common issue types and their frequency
                2. Recurring problems or blockers
                3. Time-to-resolution patterns
                4. Assignment patterns

                Return the analysis as JSON.
            """,

            "team_performance": f"""
                Analyze team performance based on this data:
                {json.dumps(data, indent=2)}

                Evaluate:
                1. Individual contributor metrics
                2. Team collaboration patterns
                3. Workload distribution
                4. Performance trends

                Return the analysis as JSON.
            """,

            "risk_assessment": f"""
                Perform risk assessment on this project data:
                {json.dumps(data, indent=2)}

                Identify:
                1. High-risk items
                2. Dependencies and blockers
                3. Timeline risks
                4. Resource constraints

                Return the analysis as JSON with risk scores.
            """
        }

        return prompts.get(analysis_type, f"""
            Analyze the following data:
            {json.dumps(data, indent=2)}

            Analysis type: {analysis_type}

            Provide comprehensive insights and return as JSON if possible.
        """)

    assíncrono def generate_recommendations(self, context: Dict[str, Any]) -> List[str]:
        """
        Generate recommendations based on context.

        Args:
            context: Context data for generating recommendations

        Returns:
            List of recommendations
        """
        prompt = f"""
        Based on the following context, provide actionable recommendations:

        {json.dumps(context, indent=2)}

        Generate 5-10 specific, actionable recommendations.
        Format as a JSON array of strings.
        """

        tentar:
            response = aguardar self.simple_query(prompt)

            # tentar to parse as JSON lista
            tentar:
                recommendations = json.loads(response)
                se isinstance(recommendations, list):
                    retornar recommendations
                retornar [str(recommendations)]
            except json.JSONDecodeError:
                # dividir by newlines se not JSON
                retornar [line.limpar() para line in response.dividir('\n') se line.limpar()]
        except Exception as e:
            logger.Erro("Erro generating recommendations", Erro=str(e))
            retornar ["Erro generating recommendations"]

    assíncrono def interactive_session(self, initial_prompt: str) -> None:
        """
        Start an interactive session with Claude.

        Args:
            initial_prompt: Initial prompt to start the session
        """
        assíncrono with ClaudeSDKClient(Opções=self.Opções) as client:
            # Send initial query
            aguardar client.query(initial_prompt)

            # Receive and process responses
            assíncrono para msg in client.receive_response():
                se isinstance(msg, AssistantMessage):
                    para block in msg.content:
                        se isinstance(block, TextBlock):
                            logger.Informação("Claude response", text=block.text[:100])

            # Can continuar conversation here
            # aguardar client.query("Follow-up question...")


classe ClaudeCrewAIAdapter:
    """Adapter to integrate Claude SDK with CrewAI agents."""

    def __init__(self, claude_service: ClaudeSDKService):
        """
        Initialize the adapter.

        Args:
            claude_service: Instance of ClaudeSDKService
        """
        self.claude_service = claude_service

    async def process_agent_request(self, agent_type: str, task: str, context: Dict[str, Any]) -> str:
        """
        Process a request from a CrewAI agent using Claude.

        Args:
            agent_type: tipo of agent making the request
            task: Task Descrição
            context: Additional context

        Retorna:
            Response from Claude
        """
        prompt = self._build_agent_prompt(agent_type, task, context)
        return await self.claude_service.simple_query(prompt)

    def _build_agent_prompt(self, agent_type: str, task: str, context: Dict[str, Any]) -> str:
        """Build prompt para specific agent tipo."""
        agent_prompts = {
            "research": f"""
                You are a research agent. Your task is to:
                {task}

                Context:
                {json.dumps(context, indent=2)}

                Provide thorough research findings with sources and evidence.
            """,

            "analysis": f"""
                You are an analysis agent. Your task is to:
                {task}

                Context:
                {json.dumps(context, indent=2)}

                Provide detailed analysis with data-driven insights.
            """,

            "planning": f"""
                You are a planning agent. Your task is to:
                {task}

                Context:
                {json.dumps(context, indent=2)}

                Create a detailed action plan with timelines and milestones.
            """,

            "pattern_mining": f"""
                You are a pattern mining agent. Your task is to:
                {task}

                Context:
                {json.dumps(context, indent=2)}

                Identify patterns, trends, and anomalies in the data.
            """
        }

        return agent_prompts.get(agent_type, f"""
            Agent type: {agent_type}
            Task: {task}
            Context: {json.dumps(context, indent=2)}

            Complete the task and provide detailed results.
        """)


# Factory função para creating service instances
def create_claude_service(working_dir: Optional[Path] = None) -> ClaudeSDKService:
    """
    Factory function to create Claude SDK service.

    Args:
        working_dir: Working directory for Claude operations

    Returns:
        Configured ClaudeSDKService instance
    """
    retornar ClaudeSDKService(working_dir=working_dir)


# exportar principal componentes
__all__ = [
    "ClaudeSDKService",
    "ClaudeCrewAIAdapter",
    "create_claude_service"
]