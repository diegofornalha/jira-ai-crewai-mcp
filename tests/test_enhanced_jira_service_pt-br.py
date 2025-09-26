"""
Tests for Enhanced JIRA Service
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch
import asyncio
from datetime import datetime

from core.enhanced_jira_service import EnhancedJiraService
from config import Settings


@pytest.fixture
def mock_settings():
    """Mock settings for testing"""
    settings = Mock(spec=Settings)
    settings.jira_url = "https://test.atlassian.net"
    settings.jira_username = "test@example.com"
    settings.jira_api_token = "test-token"
    settings.jira_project_key = "TEST"
    settings.mcp_neo4j_enabled = True
    settings.neo4j_uri = "neo4j://localhost:7687"
    settings.neo4j_user = "neo4j"
    settings.neo4j_password = "password"
    settings.neo4j_database = "neo4j"
    return settings


@pytest.fixture
def enhanced_service(mock_settings):
    """Create enhanced service with mocked dependencies"""
    with patch('core.enhanced_jira_service.ServerContext'), \
         patch('core.enhanced_jira_service.JiraHTTP'), \
         patch('core.enhanced_jira_service.Neo4jService'), \
         patch('core.enhanced_jira_service.ClaudeService'), \
         patch('core.enhanced_jira_service.CrewService'), \
         patch('core.enhanced_jira_service.GraphRAGService'):
        service = EnhancedJiraService(mock_settings)
        return service


@pytest.mark.asyncio
async def test_create_issue(enhanced_service):
    """Test creating JIRA issue with AI enrichment"""
    # Mock crew analysis
    enhanced_service.crew.analyze_with_crew = AsyncMock(
        return_value={"analysis": "Enhanced description with AI insights"}
    )

    # Mock JIRA cliente
    enhanced_service.jira_client.create_issue = Mock(
        return_value={"key": "TEST-123", "id": "10001"}
    )

    # Mock Neo4j salvar
    enhanced_service.neo4j.create_node = AsyncMock()

    # Mock Claude salvar
    enhanced_service.claude.save_to_memory = AsyncMock()

    # Execute
    result = await enhanced_service.create_issue(
        project_key="TEST",
        summary="Test Issue",
        description="Test description",
        issue_type="Task"
    )

    # Assertions
    assert result["key"] == "TEST-123"
    enhanced_service.crew.analyze_with_crew.assert_called_once()
    enhanced_service.jira_client.create_issue.assert_called_once()
    enhanced_service.neo4j.create_node.assert_called_once()
    enhanced_service.claude.save_to_memory.assert_called_once()


@pytest.mark.asyncio
async def test_transition_issue(enhanced_service):
    """Test transitioning issue with impact analysis"""
    # Mock crew impact analysis
    enhanced_service.crew.analyze_with_crew = AsyncMock(
        return_value={"analysis": "Low risk transition"}
    )

    # Mock JIRA transitions
    enhanced_service.jira_client.get_transitions = Mock(
        return_value={
            "transitions": [
                {"id": "21", "name": "In Progress"},
                {"id": "31", "name": "Done"}
            ]
        }
    )

    enhanced_service.jira_client.transition_issue = Mock(
        return_value={"success": True}
    )

    # Mock GraphRAG
    enhanced_service.graphrag.add_entity = AsyncMock()

    # Execute
    result = await enhanced_service.transition_issue(
        issue_key="TEST-123",
        transition_name="Done"
    )

    # Assertions
    assert result["success"] is True
    enhanced_service.crew.analyze_with_crew.assert_called_once()
    enhanced_service.graphrag.add_entity.assert_called_once()


@pytest.mark.asyncio
async def test_smart_sprint_management_analyze(enhanced_service):
    """Test smart sprint analysis"""
    # Mock JIRA sprint data
    enhanced_service.jira_client.get_sprint_issues = Mock(
        return_value=[
            {"key": "TEST-1", "status": "Done"},
            {"key": "TEST-2", "status": "In Progress"}
        ]
    )

    # Mock multi-agent analysis
    enhanced_service.crew.run_multi_agent_analysis = AsyncMock(
        return_value={
            "delivery": "On track",
            "risks": ["Resource constraint"],
            "team": "Balanced workload"
        }
    )

    # Mock GraphRAG buscar
    enhanced_service.graphrag.hybrid_search = AsyncMock(
        return_value=[
            {"pattern": "Similar sprint completed successfully"}
        ]
    )

    # Mock recommendations
    enhanced_service._generate_recommendations = AsyncMock(
        return_value=["Focus on blockers", "Increase velocity"]
    )

    # Execute
    result = await enhanced_service.smart_sprint_management(
        sprint_name="Sprint 1",
        action="analyze"
    )

    # Assertions
    assert result["sprint"] == "Sprint 1"
    assert "current_analysis" in result
    assert "historical_insights" in result
    assert "recommendations" in result
    enhanced_service.crew.run_multi_agent_analysis.assert_called_once()
    enhanced_service.graphrag.hybrid_search.assert_called_once()


@pytest.mark.asyncio
async def test_intelligent_search(enhanced_service):
    """Test intelligent search combining multiple sources"""
    # Mock JIRA buscar
    enhanced_service.jira_client.search_issues = Mock(
        return_value=[
            {"key": "TEST-1", "summary": "Found issue"}
        ]
    )

    # Mock GraphRAG buscar
    enhanced_service.graphrag.hybrid_search = AsyncMock(
        return_value=[
            {"entity": "Related knowledge"}
        ]
    )

    # Mock AI analysis
    enhanced_service.crew.analyze_with_crew = AsyncMock(
        return_value={"analysis": "Synthesized insights"}
    )

    # Mock combine results
    enhanced_service._combine_search_results = AsyncMock(
        return_value=[
            {"source": "jira", "data": {"key": "TEST-1"}},
            {"source": "graphrag", "data": {"entity": "Related"}}
        ]
    )

    # Execute
    result = await enhanced_service.intelligent_search(
        query="test query",
        use_ai=True,
        use_graphrag=True
    )

    # Assertions
    assert result["query"] == "test query"
    assert result["total_results"] == 2
    assert "results" in result
    assert result["sources"]["jira"] == 1
    assert result["sources"]["graphrag"] == 1
    assert result["sources"]["ai_enhanced"] is True


@pytest.mark.asyncio
async def test_board_intelligence(enhanced_service):
    """Test board intelligence analysis"""
    # Mock board data
    enhanced_service.jira_client.get_board = Mock(
        return_value={"id": "1", "name": "Test Board"}
    )

    enhanced_service.jira_client.get_board_issues = Mock(
        return_value=[
            {"key": "TEST-1", "status": "Done"},
            {"key": "TEST-2", "status": "In Progress"},
            {"key": "TEST-3", "status": "Done", "labels": ["blocked"]}
        ]
    )

    # Mock multi-agent analysis
    enhanced_service.crew.run_multi_agent_analysis = AsyncMock(
        return_value={
            "health": "Good",
            "risks": "Low",
            "velocity": "Stable"
        }
    )

    # Mock métricas calculation
    enhanced_service._calculate_board_metrics = AsyncMock(
        return_value={
            "total_issues": 3,
            "completed": 2,
            "in_progress": 1,
            "blocked": 1,
            "completion_rate": 66.7,
            "health_score": 66.7
        }
    )

    # Mock recommendations
    enhanced_service._generate_recommendations = AsyncMock(
        return_value=["Unblock TEST-3", "Maintain velocity"]
    )

    # Execute
    result = await enhanced_service.board_intelligence(
        board_name="Test Board",
        analysis_type="comprehensive"
    )

    # Assertions
    assert result["board"] == "Test Board"
    assert result["total_issues"] == 3
    assert "analysis" in result
    assert "metrics" in result
    assert "recommendations" in result
    enhanced_service.crew.run_multi_agent_analysis.assert_called_once()


@pytest.mark.asyncio
async def test_health_check(enhanced_service):
    """Test health check"""
    result = await enhanced_service.health_check()

    assert result["service"] == "EnhancedJiraService"
    assert result["status"] == "healthy"
    assert "components" in result
    assert "capabilities" in result
    assert len(result["capabilities"]) > 0


@pytest.mark.asyncio
async def test_calculate_board_metrics():
    """Test board metrics calculation"""
    service = EnhancedJiraService.__new__(EnhancedJiraService)

    issues = [
        {"status": "Done"},
        {"status": "Done"},
        {"status": "In Progress"},
        {"status": "To Do", "labels": ["blocked"]},
        {"status": "In Progress"}
    ]

    metrics = await service._calculate_board_metrics(issues)

    assert metrics["total_issues"] == 5
    assert metrics["completed"] == 2
    assert metrics["in_progress"] == 2
    assert metrics["blocked"] == 1
    assert metrics["completion_rate"] == 40.0
    assert metrics["health_score"] == 80.0


@pytest.mark.asyncio
async def test_error_handling(enhanced_service):
    """Test error handling in create issue"""
    # Mock crew para raise erro
    enhanced_service.crew.analyze_with_crew = AsyncMock(
        side_effect=Exception("AI service unavailable")
    )

    # Should raise e log erro
    with pytest.raises(Exception) as exc_info:
        await enhanced_service.create_issue(
            project_key="TEST",
            summary="Test",
            description="Test"
        )

    assert "AI service unavailable" in str(exc_info.value)


def test_combine_search_results_sync():
    """Test combining search results synchronously"""
    service = EnhancedJiraService.__new__(EnhancedJiraService)

    async def test():
        results = {
            "jira": [{"key": "TEST-1"}, {"key": "TEST-2"}],
            "graphrag": [{"entity": "Knowledge1"}]
        }

        combined = await service._combine_search_results(results)

        assert len(combined) == 3
        assert combined[0]["source"] == "graphrag"  # Higher relevance
        assert combined[1]["source"] == "jira"
        assert combined[2]["source"] == "jira"

    asyncio.run(test())


if __name__ == "__main__":
    pytest.main([__file__, "-v"])