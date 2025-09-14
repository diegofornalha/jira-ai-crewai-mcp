"""
CrewAI Microservice Main Entry Point

This service provides advanced AI capabilities using CrewAI framework
alongside the existing TypeScript Mastra.ai system.
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from typing import Dict, Any

import structlog
import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import Settings, get_settings
from .orchestrator import CrewAIOrchestrator
from .bridge import TypeScriptBridge
from .agents import (
    ResearchAgent,
    AnalysisAgent,
    PlanningAgent,
    PatternMiningAgent
)
from .models import (
    CrewTaskRequest,
    CrewTaskResponse,
    AgentExecutionRequest,
    HealthCheckResponse
)
from .monitoring import setup_monitoring, get_metrics
from .utils import setup_logging

# Configure structured logging
logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management."""
    # Startup
    logger.info("🚀 Starting CrewAI Microservice...")
    
    # Initialize services
    settings = get_settings()
    app.state.orchestrator = CrewAIOrchestrator(settings)
    app.state.bridge = TypeScriptBridge(settings)
    
    # Initialize agents
    await app.state.orchestrator.initialize_agents()
    
    # Start bridge connection
    await app.state.bridge.connect()
    
    logger.info("✅ CrewAI Microservice started successfully")
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down CrewAI Microservice...")
    
    await app.state.bridge.disconnect()
    await app.state.orchestrator.cleanup()
    
    logger.info("✅ CrewAI Microservice shutdown complete")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()
    
    # Setup logging
    setup_logging(settings.log_level)
    
    # Create FastAPI app
    app = FastAPI(
        title="CrewAI Microservice",
        description="Advanced AI workflows using CrewAI for Jira AI Bot",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs" if settings.environment != "production" else None,
        redoc_url="/redoc" if settings.environment != "production" else None,
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["*"],
    )
    
    # Setup monitoring
    setup_monitoring(app)
    
    return app


app = create_app()


# Health Check Endpoints
@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Basic health check endpoint."""
    return HealthCheckResponse(
        status="healthy",
        service="crewai-microservice",
        version="1.0.0"
    )


@app.get("/health/detailed")
async def detailed_health_check():
    """Detailed health check with component status."""
    try:
        orchestrator: CrewAIOrchestrator = app.state.orchestrator
        bridge: TypeScriptBridge = app.state.bridge
        
        # Check components
        orchestrator_health = await orchestrator.health_check()
        bridge_health = await bridge.health_check()
        
        overall_status = "healthy"
        if not orchestrator_health["healthy"] or not bridge_health["healthy"]:
            overall_status = "degraded"
        
        return {
            "status": overall_status,
            "service": "crewai-microservice",
            "version": "1.0.0",
            "components": {
                "orchestrator": orchestrator_health,
                "bridge": bridge_health,
                "agents": await orchestrator.get_agent_statuses()
            },
            "metrics": get_metrics()
        }
        
    except Exception as e:
        logger.error("Health check failed", error=str(e))
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e)
            }
        )


# CrewAI Task Execution Endpoints
@app.post("/crew/execute", response_model=CrewTaskResponse)
async def execute_crew_task(
    request: CrewTaskRequest,
    background_tasks: BackgroundTasks,
    settings: Settings = Depends(get_settings)
):
    """Execute a CrewAI task with multiple agents."""
    try:
        orchestrator: CrewAIOrchestrator = app.state.orchestrator
        
        logger.info(
            "Executing CrewAI task",
            task_type=request.task_type,
            session_id=request.session_id
        )
        
        # Execute the crew task
        result = await orchestrator.execute_task(request)
        
        # Log completion in background
        background_tasks.add_task(
            log_task_completion,
            request.session_id,
            request.task_type,
            result.success
        )
        
        return result
        
    except Exception as e:
        logger.error(
            "CrewAI task execution failed",
            task_type=request.task_type,
            error=str(e)
        )
        raise HTTPException(
            status_code=500,
            detail=f"Task execution failed: {str(e)}"
        )


@app.post("/agent/execute")
async def execute_single_agent(
    request: AgentExecutionRequest,
    settings: Settings = Depends(get_settings)
):
    """Execute a single specialized agent."""
    try:
        orchestrator: CrewAIOrchestrator = app.state.orchestrator
        
        logger.info(
            "Executing single agent",
            agent_type=request.agent_type,
            session_id=request.session_id
        )
        
        result = await orchestrator.execute_single_agent(request)
        return result
        
    except Exception as e:
        logger.error(
            "Single agent execution failed",
            agent_type=request.agent_type,
            error=str(e)
        )
        raise HTTPException(
            status_code=500,
            detail=f"Agent execution failed: {str(e)}"
        )


# Research & Analysis Endpoints
@app.post("/research/execute")
async def execute_research(
    request: Dict[str, Any],
    settings: Settings = Depends(get_settings)
):
    """Execute deep research using CrewAI research agent."""
    try:
        orchestrator: CrewAIOrchestrator = app.state.orchestrator
        research_agent = orchestrator.get_agent("research")
        
        if not research_agent:
            raise HTTPException(
                status_code=404,
                detail="Research agent not available"
            )
        
        result = await research_agent.execute(request)
        return result
        
    except Exception as e:
        logger.error("Research execution failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Research failed: {str(e)}"
        )


@app.post("/analysis/pattern-mining")
async def execute_pattern_mining(
    request: Dict[str, Any],
    settings: Settings = Depends(get_settings)
):
    """Execute advanced pattern mining using CrewAI."""
    try:
        orchestrator: CrewAIOrchestrator = app.state.orchestrator
        pattern_agent = orchestrator.get_agent("pattern_mining")
        
        if not pattern_agent:
            raise HTTPException(
                status_code=404,
                detail="Pattern mining agent not available"
            )
        
        result = await pattern_agent.execute(request)
        return result
        
    except Exception as e:
        logger.error("Pattern mining failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Pattern mining failed: {str(e)}"
        )


# Bridge Communication Endpoints
@app.post("/bridge/notify")
async def notify_typescript_service(
    payload: Dict[str, Any],
    settings: Settings = Depends(get_settings)
):
    """Send notification to TypeScript service."""
    try:
        bridge: TypeScriptBridge = app.state.bridge
        
        result = await bridge.send_notification(payload)
        return {"success": True, "result": result}
        
    except Exception as e:
        logger.error("Bridge notification failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Bridge notification failed: {str(e)}"
        )


@app.get("/bridge/status")
async def get_bridge_status():
    """Get bridge connection status."""
    try:
        bridge: TypeScriptBridge = app.state.bridge
        status = await bridge.get_status()
        return status
        
    except Exception as e:
        logger.error("Bridge status check failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Bridge status check failed: {str(e)}"
        )


# Metrics and Monitoring
@app.get("/metrics")
async def get_service_metrics():
    """Get service performance metrics."""
    return get_metrics()


@app.get("/agents/status")
async def get_agent_statuses():
    """Get status of all CrewAI agents."""
    try:
        orchestrator: CrewAIOrchestrator = app.state.orchestrator
        statuses = await orchestrator.get_agent_statuses()
        return statuses
        
    except Exception as e:
        logger.error("Agent status check failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Agent status check failed: {str(e)}"
        )


# Background Tasks
async def log_task_completion(session_id: str, task_type: str, success: bool):
    """Log task completion for analytics."""
    logger.info(
        "Task completed",
        session_id=session_id,
        task_type=task_type,
        success=success
    )


# Development/Debug Endpoints
@app.post("/debug/test-connection")
async def test_neo4j_connection(settings: Settings = Depends(get_settings)):
    """Test Neo4j connection (development only)."""
    if settings.environment == "production":
        raise HTTPException(status_code=404, detail="Not found")
    
    try:
        orchestrator: CrewAIOrchestrator = app.state.orchestrator
        result = await orchestrator.test_neo4j_connection()
        return result
        
    except Exception as e:
        logger.error("Neo4j connection test failed", error=str(e))
        raise HTTPException(
            status_code=500,
            detail=f"Connection test failed: {str(e)}"
        )


def main():
    """Main entry point for the service."""
    settings = get_settings()
    
    logger.info(
        "Starting CrewAI Microservice",
        host=settings.host,
        port=settings.port,
        environment=settings.environment
    )
    
    uvicorn.run(
        "crewai_service.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.environment == "development",
        log_level=settings.log_level.lower(),
        access_log=settings.environment != "production",
    )


if __name__ == "__main__":
    main()