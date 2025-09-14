#!/usr/bin/env python3
"""
JIRA AI CrewAI Enhanced - Main Application
Powered by Claude Code SDK
"""

import asyncio
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import structlog

from claude_code_sdk import ClaudeCodeOptions, ClaudeSDKClient, query
from claude_code_sdk.types import AssistantMessage, TextBlock

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = structlog.get_logger(__name__)


# ================== Models ==================

class JiraIssue(BaseModel):
    """JIRA Issue model"""
    key: str
    summary: str
    description: Optional[str] = None
    status: str
    assignee: Optional[str] = None
    priority: str = "Medium"
    issue_type: str
    created: str
    updated: str
    labels: List[str] = []
    story_points: Optional[int] = None


class SprintAnalysis(BaseModel):
    """Sprint analysis request"""
    sprint_name: str
    issues: List[JiraIssue]
    start_date: str
    end_date: str
    team_members: List[str]


class AnalysisResult(BaseModel):
    """Analysis result"""
    analysis_type: str
    result: Dict[str, Any]
    recommendations: List[str] = []
    confidence: float = 0.0
    timestamp: str


class GraphRAGQuery(BaseModel):
    """GraphRAG query request"""
    question: str
    context: Optional[Dict[str, Any]] = None
    search_type: str = "local"  # local or global
    max_results: int = 10


# ================== Claude SDK Service ==================

class ClaudeJiraService:
    """Main service using Claude Code SDK for JIRA AI operations"""

    def __init__(self):
        self.options = ClaudeCodeOptions(
            cwd=str(Path.cwd()),
            permission_mode="bypassPermissions",
            verbose_level=1,
            streaming=True,
            allowed_tools=["Read", "Write", "Edit", "Bash", "Grep", "Glob"],
            add_dirs=[str(Path.cwd())]
        )
        self.client = None

    async def analyze_sprint(self, sprint_data: SprintAnalysis) -> AnalysisResult:
        """Analyze sprint health and provide insights"""
        prompt = f"""
        Analyze this sprint and provide comprehensive insights:

        Sprint: {sprint_data.sprint_name}
        Period: {sprint_data.start_date} to {sprint_data.end_date}
        Team: {', '.join(sprint_data.team_members)}

        Issues:
        - Total: {len(sprint_data.issues)}
        - By Status: {self._count_by_status(sprint_data.issues)}
        - By Type: {self._count_by_type(sprint_data.issues)}

        Provide:
        1. Sprint health score (1-10)
        2. Velocity analysis
        3. Risk assessment
        4. Team performance insights
        5. Actionable recommendations

        Return as structured JSON.
        """

        response = await self._query_claude(prompt)

        return AnalysisResult(
            analysis_type="sprint_health",
            result=response,
            recommendations=response.get("recommendations", []),
            confidence=response.get("confidence", 0.85),
            timestamp=self._get_timestamp()
        )

    async def analyze_patterns(self, issues: List[JiraIssue]) -> AnalysisResult:
        """Analyze patterns in JIRA issues"""
        prompt = f"""
        Analyze patterns in these {len(issues)} JIRA issues:

        {self._format_issues_summary(issues)}

        Identify:
        1. Recurring issue types and root causes
        2. Time-to-resolution patterns
        3. Assignment and workload patterns
        4. Bottlenecks and blockers
        5. Process improvement opportunities

        Return detailed analysis as JSON.
        """

        response = await self._query_claude(prompt)

        return AnalysisResult(
            analysis_type="pattern_analysis",
            result=response,
            recommendations=self._extract_recommendations(response),
            confidence=0.9,
            timestamp=self._get_timestamp()
        )

    async def text_to_cypher(self, question: str, schema: Optional[str] = None) -> str:
        """Convert natural language to Neo4j Cypher query"""
        prompt = f"""
        Convert this question to a Neo4j Cypher query:

        Question: {question}

        {f'Database Schema: {schema}' if schema else 'Use standard JIRA schema with Issue, Sprint, User, Epic nodes'}

        Requirements:
        - Return only the Cypher query
        - Use proper Neo4j syntax
        - Include RETURN clause
        - Optimize for performance
        """

        response = await self._query_claude(prompt)
        return self._extract_cypher(response)

    async def generate_recommendations(self, context: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations based on context"""
        prompt = f"""
        Based on this context, provide specific actionable recommendations:

        {self._format_context(context)}

        Generate 5-10 recommendations that are:
        - Specific and actionable
        - Prioritized by impact
        - Include success metrics

        Format as a JSON array of recommendation objects.
        """

        response = await self._query_claude(prompt)
        return self._extract_recommendations(response)

    async def graphrag_query(self, query_data: GraphRAGQuery) -> Dict[str, Any]:
        """Execute GraphRAG query using Claude"""
        if query_data.search_type == "global":
            return await self._global_search(query_data)
        else:
            return await self._local_search(query_data)

    async def _local_search(self, query_data: GraphRAGQuery) -> Dict[str, Any]:
        """Local search in knowledge graph"""
        prompt = f"""
        Perform a local search in the knowledge graph:

        Query: {query_data.question}
        Context: {query_data.context or 'JIRA project data'}

        Search for:
        1. Directly related entities and relationships
        2. Immediate neighbors in the graph
        3. Relevant properties and attributes

        Return top {query_data.max_results} results with explanations.
        """

        response = await self._query_claude(prompt)
        return {
            "search_type": "local",
            "query": query_data.question,
            "results": response,
            "count": len(response.get("results", []))
        }

    async def _global_search(self, query_data: GraphRAGQuery) -> Dict[str, Any]:
        """Global search across entire knowledge graph"""
        prompt = f"""
        Perform a global search across the entire knowledge graph:

        Query: {query_data.question}

        Search for:
        1. All relevant entities regardless of distance
        2. Complex patterns and relationships
        3. Cross-domain connections
        4. Insights from graph structure

        Return comprehensive results with confidence scores.
        """

        response = await self._query_claude(prompt)
        return {
            "search_type": "global",
            "query": query_data.question,
            "results": response,
            "insights": response.get("insights", [])
        }

    async def _query_claude(self, prompt: str) -> Dict[str, Any]:
        """Query Claude and parse response"""
        try:
            messages = []
            async for msg in query(prompt=prompt, options=self.options):
                if isinstance(msg, AssistantMessage):
                    for block in msg.content:
                        if isinstance(block, TextBlock):
                            messages.append(block.text)

            full_response = "\n".join(messages)

            # Try to parse as JSON
            import json
            try:
                return json.loads(full_response)
            except json.JSONDecodeError:
                return {"response": full_response}

        except Exception as e:
            logger.error(f"Claude query failed: {e}")
            raise

    def _count_by_status(self, issues: List[JiraIssue]) -> Dict[str, int]:
        """Count issues by status"""
        from collections import Counter
        return dict(Counter(issue.status for issue in issues))

    def _count_by_type(self, issues: List[JiraIssue]) -> Dict[str, int]:
        """Count issues by type"""
        from collections import Counter
        return dict(Counter(issue.issue_type for issue in issues))

    def _format_issues_summary(self, issues: List[JiraIssue]) -> str:
        """Format issues for prompt"""
        summary = []
        for issue in issues[:20]:  # Limit to prevent token overflow
            summary.append(f"- {issue.key}: {issue.summary} ({issue.status}, {issue.priority})")
        if len(issues) > 20:
            summary.append(f"... and {len(issues) - 20} more issues")
        return "\n".join(summary)

    def _format_context(self, context: Dict[str, Any]) -> str:
        """Format context for prompt"""
        import json
        return json.dumps(context, indent=2)

    def _extract_cypher(self, response: Any) -> str:
        """Extract Cypher query from response"""
        if isinstance(response, dict):
            return response.get("cypher", response.get("query", str(response)))
        return str(response)

    def _extract_recommendations(self, response: Any) -> List[str]:
        """Extract recommendations from response"""
        if isinstance(response, dict):
            recs = response.get("recommendations", [])
            if isinstance(recs, list):
                return recs
        return []

    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()


# ================== CrewAI Integration ==================

class CrewAIJiraOrchestrator:
    """Orchestrate CrewAI agents with Claude SDK"""

    def __init__(self, claude_service: ClaudeJiraService):
        self.claude = claude_service
        self.agents = self._initialize_agents()

    def _initialize_agents(self) -> Dict[str, Any]:
        """Initialize CrewAI agents"""
        return {
            "research": self._create_research_agent(),
            "analysis": self._create_analysis_agent(),
            "planning": self._create_planning_agent(),
            "pattern_mining": self._create_pattern_mining_agent()
        }

    def _create_research_agent(self):
        """Create research agent"""
        # Simplified for now - would integrate full CrewAI
        return {"name": "Research Agent", "ready": True}

    def _create_analysis_agent(self):
        """Create analysis agent"""
        return {"name": "Analysis Agent", "ready": True}

    def _create_planning_agent(self):
        """Create planning agent"""
        return {"name": "Planning Agent", "ready": True}

    def _create_pattern_mining_agent(self):
        """Create pattern mining agent"""
        return {"name": "Pattern Mining Agent", "ready": True}

    async def execute_crew_task(self, task_type: str, data: Any) -> Dict[str, Any]:
        """Execute a CrewAI task"""
        agent = self.agents.get(task_type)
        if not agent:
            raise ValueError(f"Unknown task type: {task_type}")

        # Use Claude SDK for agent tasks
        prompt = f"""
        Acting as a {task_type} agent, complete this task:

        {data}

        Provide comprehensive results following CrewAI best practices.
        """

        result = await self.claude._query_claude(prompt)

        return {
            "task_type": task_type,
            "agent": agent["name"],
            "result": result,
            "success": True
        }


# ================== FastAPI Application ==================

# Initialize services
claude_service = ClaudeJiraService()
crew_orchestrator = CrewAIJiraOrchestrator(claude_service)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    logger.info("🚀 Starting JIRA AI CrewAI Enhanced (Python Edition)")
    yield
    logger.info("👋 Shutting down JIRA AI CrewAI Enhanced")


app = FastAPI(
    title="JIRA AI CrewAI Enhanced",
    description="Powered by Claude Code SDK",
    version="2.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ================== API Routes ==================

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "JIRA AI CrewAI Enhanced",
        "version": "2.0.0",
        "powered_by": "Claude Code SDK",
        "status": "operational"
    }


@app.post("/api/analyze/sprint")
async def analyze_sprint(sprint_data: SprintAnalysis):
    """Analyze sprint health"""
    try:
        result = await claude_service.analyze_sprint(sprint_data)
        return result
    except Exception as e:
        logger.error(f"Sprint analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analyze/patterns")
async def analyze_patterns(issues: List[JiraIssue]):
    """Analyze patterns in issues"""
    try:
        result = await claude_service.analyze_patterns(issues)
        return result
    except Exception as e:
        logger.error(f"Pattern analysis failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/text2cypher")
async def text_to_cypher(question: str, schema: Optional[str] = None):
    """Convert text to Cypher query"""
    try:
        cypher = await claude_service.text_to_cypher(question, schema)
        return {"cypher": cypher}
    except Exception as e:
        logger.error(f"Text to Cypher failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/recommendations")
async def get_recommendations(context: Dict[str, Any]):
    """Get recommendations"""
    try:
        recommendations = await claude_service.generate_recommendations(context)
        return {"recommendations": recommendations}
    except Exception as e:
        logger.error(f"Recommendation generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/graphrag/query")
async def graphrag_query(query_data: GraphRAGQuery):
    """Execute GraphRAG query"""
    try:
        result = await claude_service.graphrag_query(query_data)
        return result
    except Exception as e:
        logger.error(f"GraphRAG query failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/crew/execute")
async def execute_crew_task(task_type: str, data: Dict[str, Any]):
    """Execute CrewAI task"""
    try:
        result = await crew_orchestrator.execute_crew_task(task_type, data)
        return result
    except Exception as e:
        logger.error(f"CrewAI task failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "claude_sdk": "operational",
            "crewai": "operational",
            "api": "operational"
        }
    }


# ================== Main Entry Point ==================

def main():
    """Main entry point"""
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main()