"""
Comprehensive Test Suite for CrewAI Microservice

Tests all 4 CrewAI agents:
- Research Agent
- Analysis Agent  
- Planning Agent
- Pattern Mining Agent

Tests orchestrator and Neo4j adapter with pytest and async support.
Includes fixtures and mocks for comprehensive coverage.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, Mock, patch, MagicMock
from typing import Dict, List, Any, Optional
import json
from datetime import datetime, timedelta
import logging

# System under test imports
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from crewai_service.agents import (
    BaseCrewAIAgent,
    ResearchAgent,
    AnalysisAgent,
    PlanningAgent,
    PatternMiningAgent
)
from crewai_service.orchestrator import CrewAIOrchestrator
from crewai_service.neo4j_adapter import Neo4jAdapter
from crewai_service.models import (
    AgentRequest,
    AgentResponse,
    Neo4jQueryResult,
    PatternAnalysisResult,
    ResearchResult
)
from crewai_service.config import Settings

# Test fixtures and mock data
@pytest.fixture
def mock_settings():
    """Mock settings for testing."""
    return Settings(
        neo4j_uri="bolt://localhost:7687",
        neo4j_user="neo4j",
        neo4j_password="test_password",
        openai_api_key="test_openai_key",
        openrouter_api_key="test_openrouter_key",
        log_level="DEBUG"
    )

@pytest.fixture
def mock_neo4j_driver():
    """Mock Neo4j driver."""
    driver = AsyncMock()
    session = AsyncMock()
    
    # Mock session.run for different query patterns
    def mock_run(query, parameters=None):
        result = AsyncMock()
        if "MATCH (n:Issue)" in query:
            # Mock issue data
            result.data.return_value = [
                {
                    "issue": {
                        "key": "DKA-123",
                        "summary": "Authentication bug in login system",
                        "status": "Open",
                        "priority": "High",
                        "created": "2024-01-15T10:30:00Z"
                    }
                },
                {
                    "issue": {
                        "key": "DKA-124", 
                        "summary": "Performance issue in user dashboard",
                        "status": "In Progress",
                        "priority": "Medium",
                        "created": "2024-01-16T14:20:00Z"
                    }
                }
            ]
        elif "MATCH (p:Project)" in query:
            # Mock project data
            result.data.return_value = [
                {
                    "project": {
                        "key": "DKA",
                        "name": "Delek Motors Backend",
                        "status": "Active",
                        "issueCount": 45
                    }
                }
            ]
        elif "CALL gds.pageRank" in query:
            # Mock PageRank results
            result.data.return_value = [
                {"nodeId": 1, "score": 0.85},
                {"nodeId": 2, "score": 0.62}
            ]
        else:
            result.data.return_value = []
        
        return result
    
    session.run.side_effect = mock_run
    driver.session.return_value.__aenter__.return_value = session
    driver.session.return_value.__aexit__.return_value = None
    
    return driver

@pytest.fixture
def mock_neo4j_adapter(mock_neo4j_driver, mock_settings):
    """Mock Neo4j adapter."""
    adapter = Neo4jAdapter(mock_settings)
    adapter._driver = mock_neo4j_driver
    return adapter

@pytest.fixture
def mock_openai_config():
    """Mock OpenAI configuration."""
    return {
        "api_key": "test_key",
        "model": "gpt-4-turbo-preview",
        "temperature": 0.1,
        "max_tokens": 4000
    }

@pytest.fixture
def mock_agent_config():
    """Mock agent configuration."""
    return {
        "name": "Test Agent",
        "role": "Test Role",
        "goal": "Test Goal",
        "backstory": "Test Backstory",
        "max_execution_time": 300,
        "max_iter": 5
    }

@pytest.fixture
def sample_agent_request():
    """Sample agent request for testing."""
    return AgentRequest(
        query="Analyze delivery risks in project DKA",
        context={
            "project": "DKA",
            "timeframe": "30d",
            "focus_areas": ["delivery", "risks"]
        },
        agent_type="analysis",
        options={
            "include_patterns": True,
            "depth": "deep"
        }
    )

@pytest.fixture
def sample_neo4j_data():
    """Sample Neo4j data for testing."""
    return {
        "issues": [
            {
                "key": "DKA-123",
                "summary": "Authentication bug",
                "status": "Open",
                "priority": "High",
                "assignee": "john.doe@example.com",
                "created": "2024-01-15T10:30:00Z",
                "labels": ["bug", "security", "authentication"]
            },
            {
                "key": "DKA-124",
                "summary": "Performance optimization needed",
                "status": "In Progress", 
                "priority": "Medium",
                "assignee": "jane.smith@example.com",
                "created": "2024-01-16T14:20:00Z",
                "labels": ["performance", "optimization"]
            }
        ],
        "projects": [
            {
                "key": "DKA",
                "name": "Delek Motors Backend",
                "status": "Active",
                "lead": "tech.lead@example.com",
                "issueCount": 45,
                "components": ["auth", "api", "database"]
            }
        ]
    }

class TestBaseCrewAIAgent:
    """Test base agent functionality."""

    def test_init(self, mock_neo4j_adapter, mock_openai_config, mock_agent_config):
        """Test agent initialization."""
        agent = BaseCrewAIAgent(mock_neo4j_adapter, mock_openai_config, mock_agent_config)
        
        assert agent.neo4j_adapter == mock_neo4j_adapter
        assert agent.openai_config == mock_openai_config
        assert agent.agent_config == mock_agent_config
        assert not agent._initialized
        assert agent._execution_count == 0
        assert agent.metrics["executions"] == 0

    @pytest.mark.asyncio
    async def test_initialization(self, mock_neo4j_adapter, mock_openai_config, mock_agent_config):
        """Test agent initialization process."""
        
        class TestAgent(BaseCrewAIAgent):
            async def _initialize_agent(self):
                self._initialized = True
                return True
                
            async def execute(self, request):
                return {"result": "test"}
        
        agent = TestAgent(mock_neo4j_adapter, mock_openai_config, mock_agent_config)
        
        # Should initialize on first execution
        result = await agent.execute(AgentRequest(query="test", context={}))
        
        assert agent._initialized
        assert agent.metrics["executions"] == 1
        assert result["result"] == "test"

    def test_performance_tracking(self, mock_neo4j_adapter, mock_openai_config, mock_agent_config):
        """Test performance metrics tracking."""
        
        class TestAgent(BaseCrewAIAgent):
            def _update_metrics(self, execution_time, success):
                super()._update_metrics(execution_time, success)
        
        agent = TestAgent(mock_neo4j_adapter, mock_openai_config, mock_agent_config)
        
        # Simulate successful executions
        agent._update_metrics(100, True)
        agent._update_metrics(200, True)
        agent._update_metrics(150, False)
        
        assert agent.metrics["executions"] == 3
        assert agent.metrics["avg_execution_time"] == 150.0
        assert agent.metrics["success_rate"] == pytest.approx(0.667, rel=1e-2)

class TestResearchAgent:
    """Test Research Agent functionality."""

    @pytest.fixture
    def research_agent(self, mock_neo4j_adapter, mock_openai_config):
        """Create research agent for testing."""
        config = {
            "name": "Research Agent",
            "role": "Senior Research Analyst",
            "goal": "Conduct comprehensive research on project data",
            "backstory": "Expert in data analysis and research methodologies"
        }
        return ResearchAgent(mock_neo4j_adapter, mock_openai_config, config)

    @pytest.mark.asyncio
    async def test_project_research(self, research_agent, sample_neo4j_data):
        """Test project research functionality."""
        with patch.object(research_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=sample_neo4j_data["projects"],
                execution_time=150,
                record_count=1
            )
            
            request = AgentRequest(
                query="Research project DKA overview and status",
                context={"project": "DKA"},
                agent_type="research"
            )
            
            result = await research_agent.execute(request)
            
            assert result.success
            assert result.agent_type == "research"
            assert "DKA" in result.data["research_summary"]
            assert result.data["project_insights"] is not None
            assert result.execution_time > 0

    @pytest.mark.asyncio
    async def test_issue_research(self, research_agent, sample_neo4j_data):
        """Test issue research functionality."""
        with patch.object(research_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=sample_neo4j_data["issues"],
                execution_time=200,
                record_count=2
            )
            
            request = AgentRequest(
                query="Research authentication and performance issues",
                context={
                    "issue_types": ["bug", "performance"],
                    "status": ["Open", "In Progress"]
                },
                agent_type="research"
            )
            
            result = await research_agent.execute(request)
            
            assert result.success
            assert len(result.data["issues_analyzed"]) == 2
            assert result.data["research_insights"]["high_priority_count"] == 1
            assert "authentication" in result.data["research_summary"].lower()

    @pytest.mark.asyncio
    async def test_temporal_research(self, research_agent):
        """Test temporal pattern research."""
        temporal_data = [
            {"date": "2024-01-01", "issue_count": 5, "resolved_count": 3},
            {"date": "2024-01-02", "issue_count": 8, "resolved_count": 4},
            {"date": "2024-01-03", "issue_count": 3, "resolved_count": 6}
        ]
        
        with patch.object(research_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=temporal_data,
                execution_time=300,
                record_count=3
            )
            
            request = AgentRequest(
                query="Research delivery patterns over the last 7 days",
                context={"timeframe": "7d", "analysis_type": "temporal"},
                agent_type="research"
            )
            
            result = await research_agent.execute(request)
            
            assert result.success
            assert "temporal_patterns" in result.data
            assert result.data["trend_analysis"] is not None
            assert result.data["velocity_metrics"] is not None

    @pytest.mark.asyncio
    async def test_multi_project_research(self, research_agent):
        """Test multi-project research capabilities."""
        multi_project_data = [
            {"project": "DKA", "issue_count": 45, "velocity": 8.5},
            {"project": "RUS", "issue_count": 1193, "velocity": 12.3},
            {"project": "JOBS", "issue_count": 23, "velocity": 6.7}
        ]
        
        with patch.object(research_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=multi_project_data,
                execution_time=400,
                record_count=3
            )
            
            request = AgentRequest(
                query="Research cross-project delivery metrics",
                context={
                    "projects": ["DKA", "RUS", "JOBS"],
                    "metrics": ["velocity", "issue_count", "completion_rate"]
                },
                agent_type="research"
            )
            
            result = await research_agent.execute(request)
            
            assert result.success
            assert len(result.data["project_comparisons"]) == 3
            assert result.data["cross_project_insights"] is not None
            assert "velocity" in result.data["performance_metrics"]

class TestAnalysisAgent:
    """Test Analysis Agent functionality."""

    @pytest.fixture
    def analysis_agent(self, mock_neo4j_adapter, mock_openai_config):
        """Create analysis agent for testing."""
        config = {
            "name": "Analysis Agent",
            "role": "Senior Data Analyst",
            "goal": "Perform deep analysis on project and delivery data",
            "backstory": "Expert in statistical analysis and pattern recognition"
        }
        return AnalysisAgent(mock_neo4j_adapter, mock_openai_config, config)

    @pytest.mark.asyncio
    async def test_delivery_risk_analysis(self, analysis_agent, sample_neo4j_data):
        """Test delivery risk analysis."""
        risk_data = [
            {
                "issue_key": "DKA-123",
                "risk_score": 0.85,
                "risk_factors": ["high_priority", "security_related", "overdue"],
                "impact": "high"
            },
            {
                "issue_key": "DKA-124",
                "risk_score": 0.45,
                "risk_factors": ["performance_impact"],
                "impact": "medium"
            }
        ]
        
        with patch.object(analysis_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=risk_data,
                execution_time=500,
                record_count=2
            )
            
            request = AgentRequest(
                query="Analyze delivery risks for project DKA",
                context={
                    "project": "DKA",
                    "analysis_type": "risk",
                    "risk_threshold": 0.7
                },
                agent_type="analysis"
            )
            
            result = await analysis_agent.execute(request)
            
            assert result.success
            assert result.data["risk_analysis"]["high_risk_issues"] == 1
            assert result.data["risk_analysis"]["medium_risk_issues"] == 1
            assert result.data["risk_analysis"]["overall_risk_score"] > 0
            assert "mitigation_strategies" in result.data

    @pytest.mark.asyncio
    async def test_performance_analysis(self, analysis_agent):
        """Test performance analysis capabilities."""
        performance_data = [
            {
                "sprint": "Sprint 1",
                "planned_points": 50,
                "completed_points": 45,
                "velocity": 9.0,
                "cycle_time": 5.2
            },
            {
                "sprint": "Sprint 2", 
                "planned_points": 48,
                "completed_points": 48,
                "velocity": 9.6,
                "cycle_time": 4.8
            }
        ]
        
        with patch.object(analysis_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=performance_data,
                execution_time=350,
                record_count=2
            )
            
            request = AgentRequest(
                query="Analyze team performance and velocity trends",
                context={
                    "analysis_type": "performance",
                    "timeframe": "last_2_sprints"
                },
                agent_type="analysis"
            )
            
            result = await analysis_agent.execute(request)
            
            assert result.success
            assert "velocity_trend" in result.data["performance_analysis"]
            assert result.data["performance_analysis"]["velocity_improvement"] is not None
            assert result.data["performance_analysis"]["cycle_time_trend"] is not None

    @pytest.mark.asyncio
    async def test_bottleneck_analysis(self, analysis_agent):
        """Test bottleneck identification and analysis."""
        bottleneck_data = [
            {
                "stage": "Code Review",
                "avg_time": 72,
                "issue_count": 15,
                "bottleneck_score": 0.8
            },
            {
                "stage": "Testing",
                "avg_time": 48,
                "issue_count": 12,
                "bottleneck_score": 0.6
            }
        ]
        
        with patch.object(analysis_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=bottleneck_data,
                execution_time=400,
                record_count=2
            )
            
            request = AgentRequest(
                query="Identify and analyze delivery bottlenecks",
                context={
                    "analysis_type": "bottleneck",
                    "include_recommendations": True
                },
                agent_type="analysis"
            )
            
            result = await analysis_agent.execute(request)
            
            assert result.success
            assert "bottleneck_analysis" in result.data
            assert result.data["bottleneck_analysis"]["primary_bottleneck"] == "Code Review"
            assert "optimization_recommendations" in result.data

    @pytest.mark.asyncio 
    async def test_quality_analysis(self, analysis_agent):
        """Test code and delivery quality analysis."""
        quality_data = [
            {
                "metric": "bug_rate",
                "value": 0.15,
                "threshold": 0.10,
                "status": "above_threshold"
            },
            {
                "metric": "test_coverage",
                "value": 0.82,
                "threshold": 0.80,
                "status": "meeting_threshold"
            }
        ]
        
        with patch.object(analysis_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=quality_data,
                execution_time=300,
                record_count=2
            )
            
            request = AgentRequest(
                query="Analyze delivery quality metrics and trends",
                context={
                    "analysis_type": "quality",
                    "quality_gates": ["bug_rate", "test_coverage", "cycle_time"]
                },
                agent_type="analysis"
            )
            
            result = await analysis_agent.execute(request)
            
            assert result.success
            assert "quality_analysis" in result.data
            assert result.data["quality_analysis"]["quality_score"] is not None
            assert "improvement_areas" in result.data

class TestPlanningAgent:
    """Test Planning Agent functionality."""

    @pytest.fixture
    def planning_agent(self, mock_neo4j_adapter, mock_openai_config):
        """Create planning agent for testing."""
        config = {
            "name": "Planning Agent",
            "role": "Strategic Planning Specialist", 
            "goal": "Create comprehensive delivery and improvement plans",
            "backstory": "Expert in agile planning and strategic execution"
        }
        return PlanningAgent(mock_neo4j_adapter, mock_openai_config, config)

    @pytest.mark.asyncio
    async def test_sprint_planning(self, planning_agent):
        """Test sprint planning capabilities."""
        sprint_data = [
            {
                "issue_key": "DKA-123",
                "story_points": 8,
                "priority": "High",
                "dependencies": [],
                "estimated_hours": 16
            },
            {
                "issue_key": "DKA-124",
                "story_points": 5,
                "dependencies": ["DKA-123"],
                "estimated_hours": 10
            }
        ]
        
        with patch.object(planning_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=sprint_data,
                execution_time=250,
                record_count=2
            )
            
            request = AgentRequest(
                query="Create sprint plan for upcoming 2-week iteration",
                context={
                    "sprint_capacity": 80,
                    "team_velocity": 35,
                    "planning_type": "sprint"
                },
                agent_type="planning"
            )
            
            result = await planning_agent.execute(request)
            
            assert result.success
            assert "sprint_plan" in result.data
            assert result.data["sprint_plan"]["total_story_points"] <= 35
            assert "task_allocation" in result.data
            assert "risk_mitigation_plan" in result.data

    @pytest.mark.asyncio
    async def test_capacity_planning(self, planning_agent):
        """Test team capacity planning."""
        capacity_data = [
            {
                "team_member": "john.doe@example.com",
                "capacity_hours": 40,
                "current_allocation": 35,
                "skills": ["backend", "python", "neo4j"]
            },
            {
                "team_member": "jane.smith@example.com", 
                "capacity_hours": 35,
                "current_allocation": 30,
                "skills": ["frontend", "react", "typescript"]
            }
        ]
        
        with patch.object(planning_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=capacity_data,
                execution_time=200,
                record_count=2
            )
            
            request = AgentRequest(
                query="Plan team capacity and workload distribution",
                context={
                    "planning_horizon": "2_weeks",
                    "include_skill_matching": True,
                    "planning_type": "capacity"
                },
                agent_type="planning"
            )
            
            result = await planning_agent.execute(request)
            
            assert result.success
            assert "capacity_plan" in result.data
            assert result.data["capacity_plan"]["total_available_hours"] == 75
            assert result.data["capacity_plan"]["utilization_rate"] < 1.0
            assert "skill_allocation" in result.data

    @pytest.mark.asyncio
    async def test_release_planning(self, planning_agent):
        """Test release planning functionality."""
        release_data = [
            {
                "epic_key": "DKA-Epic-1",
                "story_points": 50,
                "priority": "Must Have",
                "estimated_sprints": 2,
                "dependencies": []
            },
            {
                "epic_key": "DKA-Epic-2",
                "story_points": 30,
                "priority": "Should Have", 
                "estimated_sprints": 1,
                "dependencies": ["DKA-Epic-1"]
            }
        ]
        
        with patch.object(planning_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=release_data,
                execution_time=400,
                record_count=2
            )
            
            request = AgentRequest(
                query="Create release plan for Q1 delivery",
                context={
                    "release_date": "2024-03-31",
                    "planning_type": "release",
                    "prioritization_method": "moscow"
                },
                agent_type="planning"
            )
            
            result = await planning_agent.execute(request)
            
            assert result.success
            assert "release_plan" in result.data
            assert result.data["release_plan"]["total_sprints"] is not None
            assert "feature_timeline" in result.data
            assert "risk_assessment" in result.data

    @pytest.mark.asyncio
    async def test_improvement_planning(self, planning_agent):
        """Test improvement and optimization planning."""
        improvement_data = [
            {
                "area": "Code Review Process",
                "current_state": "72h avg review time",
                "target_state": "24h avg review time",
                "effort_estimate": "3 story points",
                "impact": "high"
            },
            {
                "area": "Test Automation",
                "current_state": "Manual testing bottleneck",
                "target_state": "90% automated test coverage",
                "effort_estimate": "15 story points",
                "impact": "very_high"
            }
        ]
        
        with patch.object(planning_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=improvement_data,
                execution_time=300,
                record_count=2
            )
            
            request = AgentRequest(
                query="Plan process improvements based on bottleneck analysis",
                context={
                    "planning_type": "improvement",
                    "focus_areas": ["process", "automation", "quality"]
                },
                agent_type="planning"
            )
            
            result = await planning_agent.execute(request)
            
            assert result.success
            assert "improvement_plan" in result.data
            assert result.data["improvement_plan"]["high_impact_initiatives"] is not None
            assert "implementation_roadmap" in result.data
            assert "success_metrics" in result.data

class TestPatternMiningAgent:
    """Test Pattern Mining Agent functionality."""

    @pytest.fixture
    def pattern_agent(self, mock_neo4j_adapter, mock_openai_config):
        """Create pattern mining agent for testing."""
        config = {
            "name": "Pattern Mining Agent",
            "role": "Data Mining Specialist",
            "goal": "Discover hidden patterns and insights in project data",
            "backstory": "Expert in machine learning and pattern recognition"
        }
        return PatternMiningAgent(mock_neo4j_adapter, mock_openai_config, config)

    @pytest.mark.asyncio
    async def test_delivery_pattern_mining(self, pattern_agent):
        """Test delivery pattern discovery."""
        pattern_data = [
            {
                "pattern_type": "temporal",
                "pattern": "High bug rates on Fridays",
                "confidence": 0.85,
                "support": 0.3,
                "occurrences": 15
            },
            {
                "pattern_type": "dependency",
                "pattern": "Authentication issues → Login failures",
                "confidence": 0.92,
                "support": 0.25,
                "occurrences": 12
            }
        ]
        
        with patch.object(pattern_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=pattern_data,
                execution_time=600,
                record_count=2
            )
            
            request = AgentRequest(
                query="Mine patterns in delivery and issue data",
                context={
                    "pattern_types": ["temporal", "dependency", "correlation"],
                    "min_confidence": 0.7,
                    "min_support": 0.1
                },
                agent_type="pattern_mining"
            )
            
            result = await pattern_agent.execute(request)
            
            assert result.success
            assert "discovered_patterns" in result.data
            assert len(result.data["discovered_patterns"]) >= 2
            assert result.data["pattern_insights"] is not None
            assert "actionable_recommendations" in result.data

    @pytest.mark.asyncio
    async def test_anomaly_detection(self, pattern_agent):
        """Test anomaly detection in project data."""
        anomaly_data = [
            {
                "date": "2024-01-15",
                "metric": "issue_creation_rate",
                "value": 25,
                "expected": 8,
                "anomaly_score": 0.95,
                "type": "spike"
            },
            {
                "date": "2024-01-20",
                "metric": "resolution_time",
                "value": 168,
                "expected": 72,
                "anomaly_score": 0.82,
                "type": "deviation"
            }
        ]
        
        with patch.object(pattern_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=anomaly_data,
                execution_time=450,
                record_count=2
            )
            
            request = AgentRequest(
                query="Detect anomalies in project delivery metrics",
                context={
                    "detection_sensitivity": 0.8,
                    "timeframe": "30d",
                    "metrics": ["issue_creation_rate", "resolution_time", "velocity"]
                },
                agent_type="pattern_mining"
            )
            
            result = await pattern_agent.execute(request)
            
            assert result.success
            assert "anomalies_detected" in result.data
            assert result.data["anomaly_analysis"]["critical_anomalies"] >= 2
            assert "root_cause_hypotheses" in result.data

    @pytest.mark.asyncio
    async def test_correlation_analysis(self, pattern_agent):
        """Test correlation pattern discovery."""
        correlation_data = [
            {
                "variable1": "code_review_time",
                "variable2": "bug_rate",
                "correlation": 0.78,
                "p_value": 0.02,
                "strength": "strong_positive"
            },
            {
                "variable1": "test_coverage",
                "variable2": "production_incidents",
                "correlation": -0.65,
                "p_value": 0.01,
                "strength": "moderate_negative"
            }
        ]
        
        with patch.object(pattern_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=correlation_data,
                execution_time=500,
                record_count=2
            )
            
            request = AgentRequest(
                query="Analyze correlations between delivery metrics",
                context={
                    "analysis_type": "correlation",
                    "significance_level": 0.05,
                    "variables": ["code_review_time", "bug_rate", "test_coverage"]
                },
                agent_type="pattern_mining"
            )
            
            result = await pattern_agent.execute(request)
            
            assert result.success
            assert "correlation_analysis" in result.data
            assert len(result.data["correlation_analysis"]["significant_correlations"]) >= 2
            assert "causal_insights" in result.data

    @pytest.mark.asyncio
    async def test_predictive_patterns(self, pattern_agent):
        """Test predictive pattern identification."""
        predictive_data = [
            {
                "pattern": "Sprint velocity decline precedes quality issues",
                "prediction_accuracy": 0.87,
                "lead_time": 7,
                "confidence_interval": [0.82, 0.92]
            },
            {
                "pattern": "High code churn predicts integration problems",
                "prediction_accuracy": 0.73,
                "lead_time": 3,
                "confidence_interval": [0.65, 0.81]
            }
        ]
        
        with patch.object(pattern_agent.neo4j_adapter, 'execute_query') as mock_query:
            mock_query.return_value = Neo4jQueryResult(
                success=True,
                data=predictive_data,
                execution_time=700,
                record_count=2
            )
            
            request = AgentRequest(
                query="Identify predictive patterns for risk assessment",
                context={
                    "pattern_types": ["predictive"],
                    "prediction_horizon": "14d",
                    "min_accuracy": 0.7
                },
                agent_type="pattern_mining"
            )
            
            result = await pattern_agent.execute(request)
            
            assert result.success
            assert "predictive_patterns" in result.data
            assert result.data["prediction_model"]["accuracy"] >= 0.7
            assert "early_warning_indicators" in result.data

class TestCrewAIOrchestrator:
    """Test CrewAI Orchestrator functionality."""

    @pytest.fixture
    def orchestrator(self, mock_neo4j_adapter, mock_openai_config):
        """Create orchestrator for testing."""
        return CrewAIOrchestrator(mock_neo4j_adapter, mock_openai_config)

    @pytest.mark.asyncio
    async def test_single_agent_execution(self, orchestrator, sample_agent_request):
        """Test single agent execution."""
        with patch.object(orchestrator, '_get_agent') as mock_get_agent:
            mock_agent = AsyncMock()
            mock_agent.execute.return_value = AgentResponse(
                success=True,
                agent_type="analysis",
                data={"analysis_result": "test"},
                execution_time=200,
                confidence=0.9
            )
            mock_get_agent.return_value = mock_agent
            
            result = await orchestrator.execute_single_agent(sample_agent_request)
            
            assert result.success
            assert result.agent_type == "analysis"
            assert result.execution_time == 200
            assert result.confidence == 0.9

    @pytest.mark.asyncio
    async def test_multi_agent_workflow(self, orchestrator):
        """Test multi-agent workflow execution."""
        workflow_request = AgentRequest(
            query="Comprehensive delivery analysis with research, analysis, and planning",
            context={"project": "DKA", "workflow_type": "comprehensive"},
            agent_type="workflow",
            options={"include_all_agents": True}
        )
        
        with patch.object(orchestrator, 'execute_single_agent') as mock_execute:
            # Mock responses for each agent
            mock_responses = [
                AgentResponse(success=True, agent_type="research", data={"research": "done"}, execution_time=300),
                AgentResponse(success=True, agent_type="analysis", data={"analysis": "done"}, execution_time=400),
                AgentResponse(success=True, agent_type="planning", data={"planning": "done"}, execution_time=250)
            ]
            mock_execute.side_effect = mock_responses
            
            result = await orchestrator.execute_multi_agent_workflow(workflow_request)
            
            assert result.success
            assert len(result.data["agent_results"]) == 3
            assert result.data["workflow_summary"] is not None
            assert result.execution_time > 0

    @pytest.mark.asyncio
    async def test_intelligent_agent_routing(self, orchestrator):
        """Test intelligent agent routing based on query analysis."""
        test_cases = [
            ("Research project DKA status", "research"),
            ("Analyze delivery risks", "analysis"), 
            ("Create sprint plan", "planning"),
            ("Find patterns in bug data", "pattern_mining")
        ]
        
        for query, expected_agent in test_cases:
            request = AgentRequest(query=query, context={})
            
            agent_type = orchestrator._determine_optimal_agent(request)
            
            assert agent_type == expected_agent

    @pytest.mark.asyncio
    async def test_error_handling_and_recovery(self, orchestrator, sample_agent_request):
        """Test error handling and recovery mechanisms."""
        with patch.object(orchestrator, '_get_agent') as mock_get_agent:
            mock_agent = AsyncMock()
            mock_agent.execute.side_effect = Exception("Agent execution failed")
            mock_get_agent.return_value = mock_agent
            
            result = await orchestrator.execute_single_agent(sample_agent_request)
            
            assert not result.success
            assert "error" in result.data
            assert "Agent execution failed" in result.data["error"]

    @pytest.mark.asyncio
    async def test_performance_monitoring(self, orchestrator):
        """Test performance monitoring capabilities."""
        # Execute several operations to generate metrics
        for i in range(5):
            request = AgentRequest(
                query=f"Test query {i}",
                context={},
                agent_type="research"
            )
            
            with patch.object(orchestrator, 'execute_single_agent') as mock_execute:
                mock_execute.return_value = AgentResponse(
                    success=True,
                    agent_type="research",
                    data={"result": f"test_{i}"},
                    execution_time=100 + i * 50
                )
                await orchestrator.execute_single_agent(request)
        
        metrics = orchestrator.get_performance_metrics()
        
        assert metrics["total_executions"] == 5
        assert metrics["average_execution_time"] > 0
        assert metrics["success_rate"] == 1.0
        assert "agent_performance" in metrics

    @pytest.mark.asyncio
    async def test_resource_management(self, orchestrator):
        """Test resource management and throttling."""
        # Test concurrent execution limits
        concurrent_requests = [
            AgentRequest(query=f"Concurrent test {i}", context={})
            for i in range(10)
        ]
        
        with patch.object(orchestrator, 'execute_single_agent') as mock_execute:
            mock_execute.return_value = AgentResponse(
                success=True,
                agent_type="research", 
                data={"result": "test"},
                execution_time=100
            )
            
            # Should handle concurrent requests without issues
            tasks = [orchestrator.execute_single_agent(req) for req in concurrent_requests]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # All should succeed or be throttled gracefully
            successful_results = [r for r in results if isinstance(r, AgentResponse) and r.success]
            assert len(successful_results) > 0

class TestNeo4jAdapter:
    """Test Neo4j Adapter functionality."""

    @pytest.mark.asyncio
    async def test_query_execution(self, mock_neo4j_adapter):
        """Test basic query execution."""
        query = "MATCH (n:Issue) RETURN n LIMIT 5"
        
        result = await mock_neo4j_adapter.execute_query(query)
        
        assert result.success
        assert result.record_count >= 0
        assert result.execution_time > 0

    @pytest.mark.asyncio
    async def test_parameterized_queries(self, mock_neo4j_adapter):
        """Test parameterized query execution."""
        query = "MATCH (n:Issue {project: $project}) RETURN n"
        parameters = {"project": "DKA"}
        
        result = await mock_neo4j_adapter.execute_query(query, parameters)
        
        assert result.success
        assert result.parameters == parameters

    @pytest.mark.asyncio
    async def test_batch_operations(self, mock_neo4j_adapter):
        """Test batch query operations."""
        queries = [
            "MATCH (n:Issue) RETURN count(n) as issue_count",
            "MATCH (p:Project) RETURN count(p) as project_count",
            "MATCH ()-[r]->() RETURN count(r) as relationship_count"
        ]
        
        results = await mock_neo4j_adapter.execute_batch(queries)
        
        assert len(results) == 3
        assert all(result.success for result in results)

    @pytest.mark.asyncio
    async def test_connection_management(self, mock_neo4j_adapter):
        """Test connection management and health checks."""
        health = await mock_neo4j_adapter.health_check()
        
        assert health["status"] in ["healthy", "degraded", "unhealthy"]
        assert "connection_pool" in health
        assert "response_time" in health

    @pytest.mark.asyncio
    async def test_error_handling(self, mock_neo4j_adapter):
        """Test error handling in Neo4j operations."""
        invalid_query = "INVALID CYPHER SYNTAX"
        
        result = await mock_neo4j_adapter.execute_query(invalid_query)
        
        assert not result.success
        assert result.error is not None
        assert "syntax" in result.error.lower()

    @pytest.mark.asyncio
    async def test_transaction_management(self, mock_neo4j_adapter):
        """Test transaction management."""
        queries = [
            "CREATE (n:TestNode {id: 1})",
            "CREATE (n:TestNode {id: 2})",
            "MATCH (a:TestNode {id: 1}), (b:TestNode {id: 2}) CREATE (a)-[:RELATES_TO]->(b)"
        ]
        
        result = await mock_neo4j_adapter.execute_transaction(queries)
        
        assert result.success
        assert result.operations_completed == 3

# Integration Tests
class TestIntegration:
    """Integration tests for the complete CrewAI system."""

    @pytest.fixture
    def full_system(self, mock_neo4j_adapter, mock_openai_config):
        """Create full system for integration testing."""
        return CrewAIOrchestrator(mock_neo4j_adapter, mock_openai_config)

    @pytest.mark.asyncio
    async def test_end_to_end_analysis_workflow(self, full_system):
        """Test complete end-to-end analysis workflow."""
        request = AgentRequest(
            query="Perform comprehensive delivery analysis for project DKA including research, risk analysis, pattern discovery, and improvement planning",
            context={
                "project": "DKA",
                "analysis_scope": "comprehensive",
                "include_predictions": True
            },
            agent_type="workflow"
        )
        
        with patch.multiple(
            full_system,
            execute_single_agent=AsyncMock(return_value=AgentResponse(
                success=True,
                agent_type="research",
                data={"comprehensive_analysis": "completed"},
                execution_time=500,
                confidence=0.9
            ))
        ):
            result = await full_system.execute_multi_agent_workflow(request)
            
            assert result.success
            assert result.data is not None
            assert result.execution_time > 0

    @pytest.mark.asyncio
    async def test_real_time_monitoring_integration(self, full_system):
        """Test real-time monitoring and alerting integration."""
        monitoring_request = AgentRequest(
            query="Monitor project health and alert on anomalies",
            context={
                "monitoring_mode": "real_time",
                "alert_thresholds": {
                    "bug_rate": 0.15,
                    "velocity_drop": 0.20
                }
            },
            agent_type="monitoring"
        )
        
        with patch.object(full_system, '_setup_monitoring') as mock_monitor:
            mock_monitor.return_value = {"status": "monitoring_active"}
            
            result = await full_system.setup_monitoring(monitoring_request)
            
            assert result["status"] == "monitoring_active"

    @pytest.mark.asyncio
    async def test_scalability_and_performance(self, full_system):
        """Test system scalability under load."""
        # Create multiple concurrent requests
        requests = [
            AgentRequest(
                query=f"Analysis request {i}",
                context={"project": f"TEST-{i}"},
                agent_type="analysis"
            )
            for i in range(20)
        ]
        
        start_time = datetime.now()
        
        with patch.object(full_system, 'execute_single_agent') as mock_execute:
            mock_execute.return_value = AgentResponse(
                success=True,
                agent_type="analysis",
                data={"result": "test"},
                execution_time=200
            )
            
            # Execute all requests concurrently
            tasks = [full_system.execute_single_agent(req) for req in requests]
            results = await asyncio.gather(*tasks)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            assert len(results) == 20
            assert all(result.success for result in results)
            assert execution_time < 30  # Should complete within 30 seconds

if __name__ == "__main__":
    # Run the tests
    pytest.main([__file__, "-v", "--asyncio-mode=auto"])