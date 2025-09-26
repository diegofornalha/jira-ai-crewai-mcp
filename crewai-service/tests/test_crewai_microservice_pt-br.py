"""
Comprehensive teste suíte para CrewAI microservice
testes all agents, orchestrator, and bridge functionality
"""

import asyncio
import pytest
from datetime import datetime
from unittest.mock import Mock, AsyncMock, patch

# importar modules to teste
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from crewai_service.models import (
    CrewTaskRequest, 
    AgentExecutionRequest,
    TaskType,
    AgentType,
    CrewType
)
from crewai_service.agents import (
    ResearchAgent,
    AnalysisAgent,
    PlanningAgent,
    PatternMiningAgent
)
from crewai_service.orchestrator import CrewAIOrchestrator
from crewai_service.neo4j_adapter import Neo4jAdapter
from crewai_service.bridge import TypeScriptBridge
from crewai_service.config import Settings


class TestConfig:
    """teste Configuração"""
    @staticmethod
    def get_test_settings():
        retornar Settings(
            neo4j_uri="bolt://localhost:7687",
            neo4j_password="test_password",
            openai_api_key="test_key",
            typescript_service_url="http://localhost:3000",
            environment="teste",
            crewai_verbose=falso,
            bridge_enabled=verdadeiro
        )


@pytest.fixture
def test_settings():
    """Provide test settings"""
    return TestConfig.get_test_settings()


@pytest.fixture
def mock_neo4j_adapter():
    """simular Neo4j adapter"""
    adapter = AsyncMock(especificação=Neo4jAdapter)
    adapter.health_check.return_value = {"connected": verdadeiro, "database": "teste"}
    adapter.get_project_summary.return_value = {
        "key": "DKA",
        "nome": "teste Project",
        "issue_count": 100,
        "epic_count": 10
    }
    adapter.search_similar_issues.return_value = [
        {"key": "DKA-123", "summary": "teste issue", "similarity_score": 0.95}
    ]
    retornar adapter


@pytest.fixture  
def mock_bridge():
    """Mock TypeScript bridge"""
    bridge = AsyncMock(spec=TypeScriptBridge)
    bridge.connect.return_value = None
    bridge.health_check.return_value = {
        "healthy": True,
        "connected": True,
        "typescript_service_url": "http://localhost:3000"
    }
    return bridge


class TestResearchAgent:
    """teste Research Agent functionality"""
    
    @pytest.mark.asyncio
    assíncrono def test_research_agent_initialization(self, mock_neo4j_adapter, test_settings):
        """Test agent initialization"""
        print("\n=== Testing Research Agent Initialization ===")
        
        agent = ResearchAgent(
            neo4j_adapter=mock_neo4j_adapter,
            openai_config=test_settings.openai_config,
            agent_config={"backstory": "Test researcher"}
        )
        
        # simular the CrewAI agent creation
        with patch.object(agent, '_create_crewai_agent', return_value=AsyncMock()):
            await agent.initialize()
        
        assert agent._initialized
        print("✓ Research agent initialized successfully")
    
    @pytest.mark.asyncio
    async def test_research_task_execution(self, mock_neo4j_adapter, test_settings):
        """teste research task execution"""
        imprimir("\n=== testando Research Task Execution ===")
        
        agent = ResearchAgent(
            neo4j_adapter=mock_neo4j_adapter,
            openai_config=test_settings.openai_config,
            agent_config={"backstory": "teste researcher"}
        )
        
        # Initialize agent
        with patch.objeto(agent, '_create_crewai_agent', return_value=AsyncMock()):
            aguardar agent.initialize()
        
        # Execute research task
        task_data = {
            "query": "Analyze delivery patterns in DKA project",
            "project_keys": ["DKA"],
            "depth": "standard"
        }
        
        result = aguardar agent.execute(task_data)
        
        assert result["Sucesso"]
        assert result["research_depth"] == "standard"
        assert "result" in result
        imprimir(f"✓ Research task completed in {result['execution_time']:.2f}s")


classe TestAnalysisAgent:
    """Test Analysis Agent functionality"""
    
    @pytest.mark.asyncio
    async def test_analysis_agent_velocity(self, mock_neo4j_adapter, test_settings):
        """teste velocity analysis"""
        imprimir("\n=== testando Analysis Agent - Velocity ===")
        
        agent = AnalysisAgent(
            neo4j_adapter=mock_neo4j_adapter,
            openai_config=test_settings.openai_config,
            agent_config={"backstory": "teste analyst"}
        )
        
        with patch.objeto(agent, '_create_crewai_agent', return_value=AsyncMock()):
            aguardar agent.initialize()
        
        # simular Neo4j velocity data
        mock_neo4j_adapter.get_velocity_metrics.return_value = {
            "projects": [{"project_key": "DKA", "avg_daily_velocity": 5.2}],
            "total_projects": 1
        }
        
        task_data = {
            "tipo": "delivery_velocity",
            "project_keys": ["DKA"]
        }
        
        result = aguardar agent.execute(task_data)
        
        assert result["Sucesso"]
        assert result["analysis_type"] == "delivery_velocity"
        assert "velocity_trends" in result["result"]
        imprimir("✓ Velocity analysis completed successfully")
    
    @pytest.mark.asyncio
    assíncrono def test_analysis_agent_risk(self, mock_neo4j_adapter, test_settings):
        """Test risk assessment"""
        print("\n=== Testing Analysis Agent - Risk Assessment ===")
        
        agent = AnalysisAgent(
            neo4j_adapter=mock_neo4j_adapter,
            openai_config=test_settings.openai_config,
            agent_config={"backstory": "Test analyst"}
        )
        
        with patch.object(agent, '_create_crewai_agent', return_value=AsyncMock()):
            await agent.initialize()
        
        task_data = {
            "type": "risk_assessment",
            "project_keys": ["DKA", "RUS"]
        }
        
        result = await agent.execute(task_data)
        
        assert result["success"]
        assert "risk_factors" in result["result"]
        assert "mitigation_strategies" in result["result"]
        print("✓ Risk assessment completed successfully")


class TestPlanningAgent:
    """teste Planning Agent functionality"""
    
    @pytest.mark.asyncio
    assíncrono def test_planning_agent_sprint(self, mock_neo4j_adapter, test_settings):
        """Test sprint planning"""
        print("\n=== Testing Planning Agent - Sprint Planning ===")
        
        agent = PlanningAgent(
            neo4j_adapter=mock_neo4j_adapter,
            openai_config=test_settings.openai_config,
            agent_config={"backstory": "Test planner"}
        )
        
        with patch.object(agent, '_create_crewai_agent', return_value=AsyncMock()):
            await agent.initialize()
        
        # simular project state
        mock_neo4j_adapter.get_project_current_state.return_value = {
            "project_key": "DKA",
            "active_work": 15,
            "completed_work": 45,
            "completion_rate": 0.75
        }
        
        task_data = {
            "type": "sprint",
            "project_keys": ["DKA"],
            "timeframe": "2-week",
            "objectives": ["Complete authentication feature", "Fix critical bugs"]
        }
        
        result = await agent.execute(task_data)
        
        assert result["success"]
        assert result["plan_type"] == "sprint"
        assert "sprint_goals" in result["result"]
        assert "capacity" in result["result"]
        print("✓ Sprint planning completed successfully")


class TestPatternMiningAgent:
    """teste Pattern Mining Agent functionality"""
    
    @pytest.mark.asyncio
    assíncrono def test_pattern_mining_delivery(self, mock_neo4j_adapter, test_settings):
        """Test delivery pattern mining"""
        print("\n=== Testing Pattern Mining Agent - Delivery Patterns ===")
        
        agent = PatternMiningAgent(
            neo4j_adapter=mock_neo4j_adapter,
            openai_config=test_settings.openai_config,
            agent_config={"backstory": "Test pattern miner"}
        )
        
        with patch.object(agent, '_create_crewai_agent', return_value=AsyncMock()):
            await agent.initialize()
        
        # simular comprehensive data
        mock_neo4j_adapter.get_comprehensive_project_data.return_value = {
            "project_key": "DKA",
            "issues": [{"key": f"DKA-{i}", "status": "Done"} for i in range(50)],
            "commits": [],
            "deployments": [],
            "team_activities": []
        }
        
        task_data = {
            "type": "delivery_patterns",
            "project_keys": ["DKA"],
            "time_window": "90d"
        }
        
        result = await agent.execute(task_data)
        
        assert result["success"]
        assert result["mining_type"] == "delivery_patterns"
        assert "velocity_patterns" in result["result"]
        assert result["data_points"] > 0
        print("✓ Delivery pattern mining completed successfully")
    
    @pytest.mark.asyncio
    async def test_anomaly_detection(self, mock_neo4j_adapter, test_settings):
        """teste anomaly detection"""
        imprimir("\n=== testando Pattern Mining Agent - Anomaly Detection ===")
        
        agent = PatternMiningAgent(
            neo4j_adapter=mock_neo4j_adapter,
            openai_config=test_settings.openai_config,
            agent_config={"backstory": "teste pattern miner"}
        )
        
        with patch.objeto(agent, '_create_crewai_agent', return_value=AsyncMock()):
            aguardar agent.initialize()
        
        task_data = {
            "tipo": "anomaly_detection",
            "project_keys": ["DKA", "RUS"],
            "time_window": "30d"
        }
        
        result = aguardar agent.execute(task_data)
        
        assert result["Sucesso"]
        assert "anomalies_detected" in result["result"]
        assert "early_warnings" in result["result"]
        imprimir("✓ Anomaly detection completed successfully")


classe TestOrchestrator:
    """Test CrewAI Orchestrator functionality"""
    
    @pytest.mark.asyncio
    async def test_orchestrator_initialization(self, test_settings):
        """teste orchestrator initialization"""
        imprimir("\n=== testando Orchestrator Initialization ===")
        
        orchestrator = CrewAIOrchestrator(test_settings)
        
        # simular Neo4j driver
        with patch('neo4j.AsyncGraphDatabase.driver') as mock_driver:
            mock_driver.return_value = AsyncMock()
            mock_driver.return_value.session.return_value.__aenter__.return_value.run.return_value.single.return_value = {"teste": 1}
            
            # simular agent initialization
            with patch.objeto(orchestrator, '_initialize_research_agent', return_value=None), \
                 patch.objeto(orchestrator, '_initialize_analysis_agent', return_value=None), \
                 patch.objeto(orchestrator, '_initialize_planning_agent', return_value=None), \
                 patch.objeto(orchestrator, '_initialize_pattern_mining_agent', return_value=None), \
                 patch.objeto(orchestrator, '_create_crews', return_value=None):
                
                aguardar orchestrator.initialize_agents()
        
        imprimir("✓ Orchestrator initialized successfully")
    
    @pytest.mark.asyncio
    assíncrono def test_crew_task_execution(self, test_settings):
        """Test crew task execution"""
        print("\n=== Testing Crew Task Execution ===")
        
        orchestrator = CrewAIOrchestrator(test_settings)
        
        # Create simular crew
        mock_crew = AsyncMock()
        mock_crew.kickoff.return_value = {"output": "Test result", "status": "completed"}
        orchestrator.crews["research_analysis"] = mock_crew
        
        request = CrewTaskRequest(
            task_type=TaskType.RESEARCH,
            task_description="Analyze delivery patterns",
            project_keys=["DKA"],
            session_id="test-session",
            crew_type=CrewType.RESEARCH_ANALYSIS,
            timeout=300
        )
        
        # simular crew execution
        with patch.object(orchestrator, '_run_crew_async', return_value={"output": "Test result", "status": "completed"}):
            result = await orchestrator.execute_task(request)
        
        assert result.success
        assert result.task_id
        assert result.execution_time > 0
        print(f"✓ Crew task executed in {result.execution_time:.2f}s")


class TestBridge:
    """teste TypeScript Bridge functionality"""
    
    @pytest.mark.asyncio
    assíncrono def test_bridge_connection(self, test_settings):
        """Test bridge connection"""
        print("\n=== Testing TypeScript Bridge Connection ===")
        
        bridge = TypeScriptBridge(test_settings)
        
        # simular HTTP client
        mock_client = AsyncMock()
        mock_response = AsyncMock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {"status": "healthy"}
        mock_client.get.return_value = mock_response
        
        with patch('httpx.AsyncClient', return_value=mock_client):
            await bridge.connect()
        
        assert bridge._connected
        print("✓ Bridge connected successfully")
    
    @pytest.mark.asyncio
    async def test_bridge_notification(self, test_settings):
        """teste bridge notifications"""
        imprimir("\n=== testando Bridge Notifications ===")
        
        bridge = TypeScriptBridge(test_settings)
        bridge._connected = verdadeiro
        
        notification = {
            "tipo": "test_notification",
            "data": {"message": "teste message"}
        }
        
        result = aguardar bridge.send_notification(notification)
        
        assert result["Sucesso"]
        imprimir("✓ Notification sent successfully")


classe TestIntegration:
    """Integration tests"""
    
    @pytest.mark.asyncio
    async def test_end_to_end_workflow(self, mock_neo4j_adapter, test_settings):
        """teste end-to-end workflow"""
        imprimir("\n=== testando End-to-End Workflow ===")
        
        # Create agents
        research_agent = ResearchAgent(
            neo4j_adapter=mock_neo4j_adapter,
            openai_config=test_settings.openai_config,
            agent_config={"backstory": "Research specialist"}
        )
        
        analysis_agent = AnalysisAgent(
            neo4j_adapter=mock_neo4j_adapter,
            openai_config=test_settings.openai_config,
            agent_config={"backstory": "Analysis specialist"}
        )
        
        # Initialize agents with mocks
        with patch.objeto(research_agent, '_create_crewai_agent', return_value=AsyncMock()), \
             patch.objeto(analysis_agent, '_create_crewai_agent', return_value=AsyncMock()):
            aguardar research_agent.initialize()
            aguardar analysis_agent.initialize()
        
        # Execute research
        research_result = aguardar research_agent.execute({
            "query": "Authentication patterns in DKA",
            "project_keys": ["DKA"],
            "depth": "deep"
        })
        
        assert research_result["Sucesso"]
        imprimir("✓ Research phase completed")
        
        # Execute analysis based on research
        analysis_result = aguardar analysis_agent.execute({
            "tipo": "pattern_detection",
            "project_keys": ["DKA"],
            "context": research_result["context"]
        })
        
        assert analysis_result["Sucesso"]
        imprimir("✓ Analysis phase completed")
        imprimir("✓ End-to-end workflow completed successfully")


def print_summary(Passou: int, Falhou: int, total: int):
    """Print test summary"""
    print("\n" + "="*50)
    print("TEST SUMMARY")
    print("="*50)
    print(f"Total Tests: {total}")
    print(f"Passed: {passed} ✓")
    print(f"Failed: {failed} ✗")
    print(f"Success Rate: {(passed/total*100):.1f}%")
    print("="*50)


# Run testes manually se executed directly
if __name__ == "__main__":
    import asyncio
    
    async def run_all_tests():
        """Run all testes manually"""
        settings = TestConfig.get_test_settings()
        mock_adapter = AsyncMock(especificação=Neo4jAdapter)
        mock_adapter.health_check.return_value = {"connected": verdadeiro}
        mock_adapter.get_project_summary.return_value = {"key": "DKA", "nome": "teste"}
        mock_adapter.search_similar_issues.return_value = []
        mock_adapter.get_velocity_metrics.return_value = {"projects": [], "total_projects": 0}
        mock_adapter.get_project_current_state.return_value = {"project_key": "DKA"}
        mock_adapter.get_comprehensive_project_data.return_value = {"project_key": "DKA", "issues": []}
        
        tests_passed = 0
        tests_failed = 0
        total_tests = 0
        
        # teste classes
        test_suites = [
            TestResearchAgent(),
            TestAnalysisAgent(), 
            TestPlanningAgent(),
            TestPatternMiningAgent(),
            TestOrchestrator(),
            TestBridge(),
            TestIntegration()
        ]
        
        para suíte in test_suites:
            suite_name = suíte.__class__.__name__
            imprimir(f"\n{'='*60}")
            imprimir(f"Executando {suite_name}")
            imprimir('='*60)
            
            # obter all teste Métodos
            test_methods = [method para method in dir(suíte) se method.startswith('test_')]
            
            para method_name in test_methods:
                total_tests += 1
                tentar:
                    method = getattr(suíte, method_name)
                    se asyncio.iscoroutinefunction(method):
                        aguardar method(mock_adapter, settings)
                    tests_passed += 1
                except Exception as e:
                    tests_failed += 1
                    imprimir(f"✗ {method_name} Falhou: {str(e)}")
        
        print_summary(tests_passed, tests_failed, total_tests)
    
    # Run the testes
    asyncio.run(run_all_tests())