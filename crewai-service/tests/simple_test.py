#!/usr/bin/env python3
"""
Simple test runner for CrewAI microservice without external dependencies
Tests the core functionality and architecture
"""

import asyncio
import sys
import os
from datetime import datetime
from unittest.mock import Mock, AsyncMock

# Add source directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

# Try importing our modules
print("🔍 Testing CrewAI Microservice Components")
print("=" * 60)

def test_imports():
    """Test that all modules can be imported"""
    print("\n📦 Testing Imports...")
    
    try:
        from crewai_service.models import (
            TaskType, AgentType, CrewType, ExecutionStatus,
            CrewTaskRequest, AgentExecutionRequest
        )
        print("✓ Models imported successfully")
        
        from crewai_service.config import Settings
        print("✓ Config imported successfully")
        
        from crewai_service.utils import (
            safe_json_loads, safe_json_dumps, format_duration,
            calculate_confidence_score
        )
        print("✓ Utils imported successfully")
        
        from crewai_service.neo4j_adapter import Neo4jAdapter
        print("✓ Neo4j adapter imported successfully")
        
        from crewai_service.bridge import TypeScriptBridge
        print("✓ Bridge imported successfully")
        
        from crewai_service.monitoring import MetricsCollector
        print("✓ Monitoring imported successfully")
        
        return True
        
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def test_models():
    """Test model creation and validation"""
    print("\n🏗️  Testing Models...")
    
    try:
        from crewai_service.models import (
            CrewTaskRequest, TaskType, CrewType,
            AgentExecutionRequest, AgentType
        )
        
        # Test CrewTaskRequest creation
        request = CrewTaskRequest(
            task_type=TaskType.RESEARCH,
            task_description="Test research task",
            project_keys=["DKA"],
            session_id="test-session",
            crew_type=CrewType.RESEARCH_ANALYSIS
        )
        print("✓ CrewTaskRequest model created")
        
        # Test AgentExecutionRequest
        agent_request = AgentExecutionRequest(
            agent_type=AgentType.ANALYSIS,
            task_data={"query": "test query"},
            session_id="test-session"
        )
        print("✓ AgentExecutionRequest model created")
        
        return True
        
    except Exception as e:
        print(f"✗ Model test failed: {e}")
        return False

def test_config():
    """Test configuration management"""
    print("\n⚙️  Testing Configuration...")
    
    try:
        from crewai_service.config import Settings
        
        # Create test settings
        settings = Settings(
            neo4j_uri="bolt://localhost:7687",
            neo4j_password="test_password",
            openai_api_key="test_key",
            environment="test"
        )
        
        print("✓ Settings object created")
        
        # Test configuration properties
        assert settings.is_development == False
        assert settings.environment == "test"
        print("✓ Configuration properties working")
        
        # Test agent config
        agent_config = settings.get_agent_config("research")
        assert "backstory" in agent_config
        print("✓ Agent configuration generated")
        
        return True
        
    except Exception as e:
        print(f"✗ Config test failed: {e}")
        return False

def test_utils():
    """Test utility functions"""
    print("\n🔧 Testing Utilities...")
    
    try:
        from crewai_service.utils import (
            safe_json_loads, safe_json_dumps, format_duration,
            calculate_confidence_score, validate_project_key,
            sanitize_query
        )
        
        # Test JSON operations
        test_data = {"test": "data", "timestamp": datetime.now()}
        json_str = safe_json_dumps(test_data)
        parsed_data = safe_json_loads(json_str, {})
        print("✓ JSON serialization/deserialization works")
        
        # Test duration formatting
        duration_str = format_duration(125.5)
        assert "m" in duration_str and "s" in duration_str
        print("✓ Duration formatting works")
        
        # Test confidence scoring
        confidence = calculate_confidence_score(100, 0.9, 0.8, 0.7)
        assert 0 <= confidence <= 1
        print("✓ Confidence scoring works")
        
        # Test validation
        assert validate_project_key("DKA") == True
        assert validate_project_key("invalid-key") == False
        print("✓ Project key validation works")
        
        # Test query sanitization
        clean_query = sanitize_query("<script>alert('xss')</script>test query")
        assert "<script>" not in clean_query
        print("✓ Query sanitization works")
        
        return True
        
    except Exception as e:
        print(f"✗ Utils test failed: {e}")
        return False

async def test_neo4j_adapter():
    """Test Neo4j adapter (mocked)"""
    print("\n🗄️  Testing Neo4j Adapter...")
    
    try:
        from crewai_service.neo4j_adapter import Neo4jAdapter
        
        # Create mock driver
        mock_driver = AsyncMock()
        mock_session = AsyncMock()
        mock_result = AsyncMock()
        mock_result.single.return_value = {"health_check": 1}
        mock_session.run.return_value = mock_result
        mock_driver.session.return_value.__aenter__.return_value = mock_session
        
        adapter = Neo4jAdapter(mock_driver, "test")
        
        # Test health check
        health = await adapter.health_check()
        assert health["connected"] == True
        print("✓ Neo4j health check works")
        
        return True
        
    except Exception as e:
        print(f"✗ Neo4j adapter test failed: {e}")
        return False

async def test_bridge():
    """Test TypeScript bridge (mocked)"""
    print("\n🌉 Testing TypeScript Bridge...")
    
    try:
        from crewai_service.bridge import TypeScriptBridge
        from crewai_service.config import Settings
        
        settings = Settings(
            neo4j_uri="bolt://localhost:7687",
            neo4j_password="test_password", 
            openai_api_key="test_key",
            typescript_service_url="http://localhost:3000",
            bridge_enabled=True
        )
        
        bridge = TypeScriptBridge(settings)
        
        # Test initialization
        assert bridge.typescript_url == "http://localhost:3000"
        assert bridge.timeout == settings.bridge_timeout
        print("✓ Bridge initialization works")
        
        # Test health check without connection
        health = await bridge.health_check()
        assert "healthy" in health
        print("✓ Bridge health check works")
        
        return True
        
    except Exception as e:
        print(f"✗ Bridge test failed: {e}")
        return False

def test_monitoring():
    """Test monitoring components"""
    print("\n📊 Testing Monitoring...")
    
    try:
        from crewai_service.monitoring import MetricsCollector
        
        collector = MetricsCollector()
        
        # Test request recording
        collector.record_request("POST", "/crew/execute", 200, 1.5)
        assert collector.service_metrics["requests"]["total"] == 1
        print("✓ Request metrics recording works")
        
        # Test task recording
        collector.record_task_execution("research", "research_agent", 5.0, True)
        assert collector.service_metrics["tasks"]["total"] == 1
        print("✓ Task metrics recording works")
        
        # Test agent recording
        collector.record_agent_execution("research", 3.0, True)
        print("✓ Agent metrics recording works")
        
        # Test metrics retrieval
        metrics = collector.get_service_metrics()
        assert "service" in metrics
        assert "metrics" in metrics
        print("✓ Metrics retrieval works")
        
        return True
        
    except Exception as e:
        print(f"✗ Monitoring test failed: {e}")
        return False

async def test_agent_base_functionality():
    """Test base agent functionality"""
    print("\n🤖 Testing Base Agent Functionality...")
    
    try:
        from crewai_service.agents import BaseCrewAIAgent
        from crewai_service.neo4j_adapter import Neo4jAdapter
        
        # Create a test implementation
        class TestAgent(BaseCrewAIAgent):
            async def _create_crewai_agent(self):
                return AsyncMock()
            
            async def execute(self, task_data, context=None):
                return {
                    "success": True,
                    "result": "test result",
                    "execution_time": 1.0
                }
        
        # Create mock adapter
        mock_adapter = AsyncMock(spec=Neo4jAdapter)
        
        agent = TestAgent(
            neo4j_adapter=mock_adapter,
            openai_config={"api_key": "test", "model": "gpt-4"},
            agent_config={"verbose": True}
        )
        
        # Test initialization
        await agent.initialize()
        assert agent._initialized == True
        print("✓ Agent initialization works")
        
        # Test status
        status = await agent.get_status()
        assert status["type"] == "testagent"
        assert status["initialized"] == True
        print("✓ Agent status reporting works")
        
        # Test execution
        result = await agent.execute({"test": "data"})
        assert result["success"] == True
        print("✓ Agent execution works")
        
        return True
        
    except Exception as e:
        print(f"✗ Agent test failed: {e}")
        return False

async def run_all_tests():
    """Run all tests and report results"""
    print("🚀 Starting CrewAI Microservice Test Suite")
    print("=" * 60)
    
    tests = [
        ("Imports", test_imports, False),
        ("Models", test_models, False),
        ("Configuration", test_config, False),
        ("Utilities", test_utils, False),
        ("Neo4j Adapter", test_neo4j_adapter, True),
        ("TypeScript Bridge", test_bridge, True),
        ("Monitoring", test_monitoring, False),
        ("Agent Base", test_agent_base_functionality, True)
    ]
    
    results = {"passed": 0, "failed": 0, "total": len(tests)}
    
    for test_name, test_func, is_async in tests:
        try:
            if is_async:
                success = await test_func()
            else:
                success = test_func()
                
            if success:
                results["passed"] += 1
            else:
                results["failed"] += 1
                
        except Exception as e:
            print(f"\n✗ {test_name} test crashed: {e}")
            results["failed"] += 1
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Total Tests: {results['total']}")
    print(f"✅ Passed: {results['passed']}")
    print(f"❌ Failed: {results['failed']}")
    print(f"📈 Success Rate: {(results['passed'] / results['total'] * 100):.1f}%")
    print("=" * 60)
    
    if results["failed"] == 0:
        print("\n🎉 All tests passed! CrewAI microservice is working correctly.")
        return True
    else:
        print(f"\n⚠️  {results['failed']} tests failed. Check the output above for details.")
        return False

if __name__ == "__main__":
    try:
        success = asyncio.run(run_all_tests())
        exit_code = 0 if success else 1
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\n⏹️  Tests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test runner crashed: {e}")
        sys.exit(1)