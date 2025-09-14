"""
CrewAI Orchestrator - Manages CrewAI agents and task execution.
"""

import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

import structlog
try:
    from crewai import Agent, Task, Crew
    CREWAI_AVAILABLE = True
except ImportError:
    from .crewai_stubs import Agent, Task, Crew
    CREWAI_AVAILABLE = False
from neo4j import AsyncGraphDatabase, AsyncDriver

from .config import Settings
from .models import CrewTaskRequest, CrewTaskResponse, AgentExecutionRequest
from .agents import (
    ResearchAgent,
    AnalysisAgent, 
    PlanningAgent,
    PatternMiningAgent
)
from .neo4j_adapter import Neo4jAdapter
from .utils import measure_execution_time

logger = structlog.get_logger(__name__)


class CrewAIOrchestrator:
    """
    Orchestrates CrewAI agents for advanced AI workflows.
    """
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.neo4j_adapter: Optional[Neo4jAdapter] = None
        self.driver: Optional[AsyncDriver] = None
        
        # Agent instances
        self.agents: Dict[str, Any] = {}
        self.crews: Dict[str, Crew] = {}
        
        # Performance tracking
        self.execution_metrics: Dict[str, List[float]] = {}
        self.last_health_check = datetime.now()
        
        # Task management
        self.active_tasks: Dict[str, dict] = {}
        self.task_queue = asyncio.Queue()
        self.max_concurrent_tasks = settings.max_concurrent_tasks
        
    async def initialize_agents(self) -> None:
        """Initialize all CrewAI agents and Neo4j connection."""
        try:
            logger.info("🔧 Initializing CrewAI Orchestrator...")
            
            # Initialize Neo4j connection
            await self._initialize_neo4j()
            
            # Initialize specialized agents
            await self._initialize_research_agent()
            await self._initialize_analysis_agent()
            await self._initialize_planning_agent()
            await self._initialize_pattern_mining_agent()
            
            # Create specialized crews
            await self._create_crews()
            
            # Start task processing worker
            asyncio.create_task(self._task_processor())
            
            logger.info("✅ CrewAI Orchestrator initialized successfully")
            
        except Exception as e:
            logger.error("❌ Failed to initialize CrewAI Orchestrator", error=str(e))
            raise
    
    async def _initialize_neo4j(self) -> None:
        """Initialize Neo4j database connection."""
        try:
            self.driver = AsyncGraphDatabase.driver(
                self.settings.neo4j_uri,
                auth=(self.settings.neo4j_user, self.settings.neo4j_password),
                max_connection_pool_size=self.settings.neo4j_max_connection_pool_size
            )
            
            # Test connection
            async with self.driver.session(database=self.settings.neo4j_database) as session:
                result = await session.run("RETURN 1 as test")
                await result.single()
            
            self.neo4j_adapter = Neo4jAdapter(
                self.driver, 
                self.settings.neo4j_database
            )
            
            logger.info("✅ Neo4j connection established")
            
        except Exception as e:
            logger.error("❌ Failed to initialize Neo4j", error=str(e))
            raise
    
    async def _initialize_research_agent(self) -> None:
        """Initialize the research specialist agent."""
        if not self.settings.research_agent_enabled:
            return
            
        try:
            research_agent = ResearchAgent(
                neo4j_adapter=self.neo4j_adapter,
                openai_config=self.settings.openai_config,
                agent_config=self.settings.get_agent_config("research")
            )
            
            await research_agent.initialize()
            self.agents["research"] = research_agent
            
            logger.info("✅ Research agent initialized")
            
        except Exception as e:
            logger.error("❌ Failed to initialize research agent", error=str(e))
            raise
    
    async def _initialize_analysis_agent(self) -> None:
        """Initialize the analysis specialist agent."""
        if not self.settings.analysis_agent_enabled:
            return
            
        try:
            analysis_agent = AnalysisAgent(
                neo4j_adapter=self.neo4j_adapter,
                openai_config=self.settings.openai_config,
                agent_config=self.settings.get_agent_config("analysis")
            )
            
            await analysis_agent.initialize()
            self.agents["analysis"] = analysis_agent
            
            logger.info("✅ Analysis agent initialized")
            
        except Exception as e:
            logger.error("❌ Failed to initialize analysis agent", error=str(e))
            raise
    
    async def _initialize_planning_agent(self) -> None:
        """Initialize the planning specialist agent."""
        if not self.settings.planning_agent_enabled:
            return
            
        try:
            planning_agent = PlanningAgent(
                neo4j_adapter=self.neo4j_adapter,
                openai_config=self.settings.openai_config,
                agent_config=self.settings.get_agent_config("planning")
            )
            
            await planning_agent.initialize()
            self.agents["planning"] = planning_agent
            
            logger.info("✅ Planning agent initialized")
            
        except Exception as e:
            logger.error("❌ Failed to initialize planning agent", error=str(e))
            raise
    
    async def _initialize_pattern_mining_agent(self) -> None:
        """Initialize the pattern mining specialist agent."""
        if not self.settings.pattern_mining_agent_enabled:
            return
            
        try:
            pattern_agent = PatternMiningAgent(
                neo4j_adapter=self.neo4j_adapter,
                openai_config=self.settings.openai_config,
                agent_config=self.settings.get_agent_config("pattern_mining")
            )
            
            await pattern_agent.initialize()
            self.agents["pattern_mining"] = pattern_agent
            
            logger.info("✅ Pattern mining agent initialized")
            
        except Exception as e:
            logger.error("❌ Failed to initialize pattern mining agent", error=str(e))
            raise
    
    async def _create_crews(self) -> None:
        """Create specialized crews for different task types."""
        try:
            # Research & Analysis Crew
            if "research" in self.agents and "analysis" in self.agents:
                research_crew = Crew(
                    agents=[
                        self.agents["research"].get_crewai_agent(),
                        self.agents["analysis"].get_crewai_agent()
                    ],
                    verbose=self.settings.crewai_verbose,
                    memory=self.settings.crewai_memory
                )
                self.crews["research_analysis"] = research_crew
            
            # Strategic Planning Crew
            if "planning" in self.agents and "analysis" in self.agents:
                planning_crew = Crew(
                    agents=[
                        self.agents["planning"].get_crewai_agent(),
                        self.agents["analysis"].get_crewai_agent()
                    ],
                    verbose=self.settings.crewai_verbose,
                    memory=self.settings.crewai_memory
                )
                self.crews["strategic_planning"] = planning_crew
            
            # Advanced Analytics Crew
            if "pattern_mining" in self.agents and "analysis" in self.agents:
                analytics_crew = Crew(
                    agents=[
                        self.agents["pattern_mining"].get_crewai_agent(),
                        self.agents["analysis"].get_crewai_agent()
                    ],
                    verbose=self.settings.crewai_verbose,
                    memory=self.settings.crewai_memory
                )
                self.crews["advanced_analytics"] = analytics_crew
            
            # Comprehensive Crew (all agents)
            if len(self.agents) >= 2:
                all_agents = [agent.get_crewai_agent() for agent in self.agents.values()]
                comprehensive_crew = Crew(
                    agents=all_agents,
                    verbose=self.settings.crewai_verbose,
                    memory=self.settings.crewai_memory
                )
                self.crews["comprehensive"] = comprehensive_crew
            
            logger.info(f"✅ Created {len(self.crews)} specialized crews")
            
        except Exception as e:
            logger.error("❌ Failed to create crews", error=str(e))
            raise
    
    async def execute_task(self, request: CrewTaskRequest) -> CrewTaskResponse:
        """Execute a CrewAI task with appropriate crew."""
        start_time = datetime.now()
        task_id = f"{request.session_id}_{start_time.timestamp()}"
        
        try:
            logger.info(
                "🎯 Executing CrewAI task",
                task_id=task_id,
                task_type=request.task_type,
                crew_type=request.crew_type
            )
            
            # Add task to active tracking
            self.active_tasks[task_id] = {
                "start_time": start_time,
                "request": request,
                "status": "running"
            }
            
            # Get appropriate crew
            crew = self._get_crew_for_task(request)
            if not crew:
                raise ValueError(f"No suitable crew found for task type: {request.task_type}")
            
            # Create CrewAI tasks
            tasks = self._create_crew_tasks(request)
            
            # Execute with timeout
            result = await self._execute_crew_with_timeout(
                crew, 
                tasks, 
                timeout=request.timeout or self.settings.task_timeout
            )
            
            # Record metrics
            execution_time = (datetime.now() - start_time).total_seconds()
            self._record_execution_metrics(request.task_type, execution_time)
            
            # Update task status
            self.active_tasks[task_id]["status"] = "completed"
            
            response = CrewTaskResponse(
                task_id=task_id,
                success=True,
                result=result,
                execution_time=execution_time,
                agents_used=list(crew.agents) if hasattr(crew, 'agents') else [],
                metadata={
                    "crew_type": request.crew_type,
                    "task_count": len(tasks),
                    "session_id": request.session_id
                }
            )
            
            logger.info(
                "✅ CrewAI task completed",
                task_id=task_id,
                execution_time=execution_time,
                success=True
            )
            
            return response
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            
            # Update task status
            if task_id in self.active_tasks:
                self.active_tasks[task_id]["status"] = "failed"
                self.active_tasks[task_id]["error"] = str(e)
            
            logger.error(
                "❌ CrewAI task failed",
                task_id=task_id,
                error=str(e),
                execution_time=execution_time
            )
            
            return CrewTaskResponse(
                task_id=task_id,
                success=False,
                error=str(e),
                execution_time=execution_time,
                agents_used=[],
                metadata={
                    "crew_type": request.crew_type if hasattr(request, 'crew_type') else None,
                    "session_id": request.session_id
                }
            )
        
        finally:
            # Cleanup task tracking after delay
            asyncio.create_task(self._cleanup_task(task_id, delay=300))
    
    async def execute_single_agent(self, request: AgentExecutionRequest) -> dict:
        """Execute a single specialized agent."""
        try:
            agent = self.agents.get(request.agent_type)
            if not agent:
                raise ValueError(f"Agent {request.agent_type} not available")
            
            logger.info(
                "🤖 Executing single agent",
                agent_type=request.agent_type,
                session_id=request.session_id
            )
            
            # Execute agent with context
            result = await agent.execute(request.task_data, request.context)
            
            return {
                "success": True,
                "agent": request.agent_type,
                "result": result,
                "session_id": request.session_id
            }
            
        except Exception as e:
            logger.error(
                "❌ Single agent execution failed",
                agent_type=request.agent_type,
                error=str(e)
            )
            
            return {
                "success": False,
                "agent": request.agent_type,
                "error": str(e),
                "session_id": request.session_id
            }
    
    def _get_crew_for_task(self, request: CrewTaskRequest) -> Optional[Crew]:
        """Get appropriate crew for task type."""
        crew_mapping = {
            "research": "research_analysis",
            "deep_analysis": "research_analysis", 
            "strategic_planning": "strategic_planning",
            "pattern_mining": "advanced_analytics",
            "comprehensive": "comprehensive"
        }
        
        crew_type = crew_mapping.get(
            request.crew_type or request.task_type,
            "comprehensive"  # Default fallback
        )
        
        return self.crews.get(crew_type)
    
    def _create_crew_tasks(self, request: CrewTaskRequest) -> List[Task]:
        """Create CrewAI Task objects from request."""
        tasks = []
        
        # Main task
        main_task = Task(
            description=request.task_description,
            expected_output=request.expected_output or "Detailed analysis and insights",
            agent=None  # Will be assigned by crew
        )
        tasks.append(main_task)
        
        # Additional subtasks based on task type
        if request.task_type == "research":
            research_task = Task(
                description="Conduct deep research on the topic using available data sources",
                expected_output="Comprehensive research findings with citations",
                agent=None
            )
            tasks.append(research_task)
            
        elif request.task_type == "pattern_mining":
            mining_task = Task(
                description="Identify patterns and anomalies in the data",
                expected_output="Pattern analysis report with visualizations",
                agent=None
            )
            tasks.append(mining_task)
        
        return tasks
    
    async def _execute_crew_with_timeout(
        self, 
        crew: Crew, 
        tasks: List[Task], 
        timeout: int
    ) -> dict:
        """Execute crew with timeout protection."""
        try:
            # Execute crew tasks
            result = await asyncio.wait_for(
                self._run_crew_async(crew, tasks),
                timeout=timeout
            )
            return result
            
        except asyncio.TimeoutError:
            logger.error(f"Crew execution timed out after {timeout} seconds")
            raise Exception(f"Task execution timed out after {timeout} seconds")
    
    async def _run_crew_async(self, crew: Crew, tasks: List[Task]) -> dict:
        """Run crew asynchronously (CrewAI may be sync, so we wrap it)."""
        import concurrent.futures
        
        # Run in thread pool to avoid blocking
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future = executor.submit(crew.kickoff, inputs={"tasks": tasks})
            result = await asyncio.wrap_future(future)
            
        return {"output": result, "status": "completed"}
    
    async def _task_processor(self) -> None:
        """Background task processor."""
        while True:
            try:
                if not self.task_queue.empty():
                    task = await self.task_queue.get()
                    # Process task...
                    await asyncio.sleep(0.1)  # Prevent tight loop
                else:
                    await asyncio.sleep(1)  # Wait before checking again
                    
            except Exception as e:
                logger.error("Task processor error", error=str(e))
                await asyncio.sleep(5)  # Back off on error
    
    def _record_execution_metrics(self, task_type: str, execution_time: float) -> None:
        """Record execution metrics for monitoring."""
        if task_type not in self.execution_metrics:
            self.execution_metrics[task_type] = []
        
        self.execution_metrics[task_type].append(execution_time)
        
        # Keep only last 100 measurements
        if len(self.execution_metrics[task_type]) > 100:
            self.execution_metrics[task_type] = self.execution_metrics[task_type][-100:]
    
    async def _cleanup_task(self, task_id: str, delay: int = 300) -> None:
        """Clean up completed task after delay."""
        await asyncio.sleep(delay)
        if task_id in self.active_tasks:
            del self.active_tasks[task_id]
    
    # Agent Management Methods
    def get_agent(self, agent_type: str) -> Optional[Any]:
        """Get a specific agent by type."""
        return self.agents.get(agent_type)
    
    async def get_agent_statuses(self) -> Dict[str, dict]:
        """Get status of all agents."""
        statuses = {}
        
        for agent_type, agent in self.agents.items():
            try:
                status = await agent.get_status()
                statuses[agent_type] = {
                    "status": "healthy",
                    "details": status
                }
            except Exception as e:
                statuses[agent_type] = {
                    "status": "unhealthy",
                    "error": str(e)
                }
        
        return statuses
    
    # Health and Monitoring Methods
    async def health_check(self) -> Dict[str, Any]:
        """Perform comprehensive health check."""
        try:
            health = {
                "healthy": True,
                "timestamp": datetime.now().isoformat(),
                "agents_count": len(self.agents),
                "crews_count": len(self.crews),
                "active_tasks": len(self.active_tasks),
                "neo4j_connected": False
            }
            
            # Check Neo4j connection
            if self.neo4j_adapter:
                neo4j_health = await self.neo4j_adapter.health_check()
                health["neo4j_connected"] = neo4j_health.get("connected", False)
            
            # Check agent health
            agent_health = await self.get_agent_statuses()
            unhealthy_agents = [
                name for name, status in agent_health.items() 
                if status["status"] != "healthy"
            ]
            
            if unhealthy_agents:
                health["healthy"] = False
                health["unhealthy_agents"] = unhealthy_agents
            
            # Performance metrics
            if self.execution_metrics:
                avg_times = {}
                for task_type, times in self.execution_metrics.items():
                    if times:
                        avg_times[task_type] = sum(times) / len(times)
                health["avg_execution_times"] = avg_times
            
            self.last_health_check = datetime.now()
            return health
            
        except Exception as e:
            logger.error("Health check failed", error=str(e))
            return {
                "healthy": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def test_neo4j_connection(self) -> Dict[str, Any]:
        """Test Neo4j connection (for debugging)."""
        try:
            if not self.neo4j_adapter:
                return {"connected": False, "error": "Neo4j adapter not initialized"}
            
            result = await self.neo4j_adapter.test_connection()
            return result
            
        except Exception as e:
            return {"connected": False, "error": str(e)}
    
    # Cleanup Methods
    async def cleanup(self) -> None:
        """Clean up resources."""
        try:
            logger.info("🧹 Cleaning up CrewAI Orchestrator...")
            
            # Cancel active tasks
            for task_id in list(self.active_tasks.keys()):
                if task_id in self.active_tasks:
                    self.active_tasks[task_id]["status"] = "cancelled"
            
            # Cleanup agents
            for agent in self.agents.values():
                if hasattr(agent, 'cleanup'):
                    await agent.cleanup()
            
            # Close Neo4j connection
            if self.driver:
                await self.driver.close()
            
            logger.info("✅ CrewAI Orchestrator cleanup completed")
            
        except Exception as e:
            logger.error("❌ Error during cleanup", error=str(e))