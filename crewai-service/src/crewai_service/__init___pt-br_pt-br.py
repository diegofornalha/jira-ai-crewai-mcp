"""
CrewAI Microservice para Jira AI Bot

Advanced AI workflows using CrewAI framework alongside
the existing TypeScript Mastra.ai system.
"""

__version__ = "1.0.0"
__author__ = "Jira AI Bot Team"
__description__ = "CrewAI microservice for advanced AI workflows"

# pacote imports
from .config import Settings, get_settings
from .orchestrator import CrewAIOrchestrator
from .agents import (
    BaseCrewAIAgent,
    ResearchAgent,
    AnalysisAgent,
    PlanningAgent,
    PatternMiningAgent
)
from .neo4j_adapter import Neo4jAdapter
from .bridge import TypeScriptBridge
from .monitoring import setup_monitoring, get_metrics, get_health_summary
from .models import (
    TaskType,
    AgentType,
    CrewType,
    ExecutionStatus,
    CrewTaskRequest,
    CrewTaskResponse,
    AgentExecutionRequest,
    HealthCheckResponse
)

# exportar principal componentes
__all__ = [
    # Core classes
    "Settings",
    "get_settings", 
    "CrewAIOrchestrator",
    "Neo4jAdapter",
    "TypeScriptBridge",
    
    # Agents
    "BaseCrewAIAgent",
    "ResearchAgent",
    "AnalysisAgent", 
    "PlanningAgent",
    "PatternMiningAgent",
    
    # monitoramento
    "setup_monitoring",
    "get_metrics",
    "get_health_summary",
    
    # Models e Enums
    "TaskType",
    "AgentType",
    "CrewType", 
    "ExecutionStatus",
    "CrewTaskRequest",
    "CrewTaskResponse",
    "AgentExecutionRequest",
    "HealthCheckResponse",
    
    # pacote Informação
    "__version__",
    "__author__", 
    "__description__"
]