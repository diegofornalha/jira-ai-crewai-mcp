"""
Pydantic models for CrewAI microservice.

Defines request/response models and data structures for the API.
"""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Union

from pydantic import BaseModel, Field, ConfigDict


# Enums
class TaskType(str, Enum):
    """Task types supported by CrewAI agents."""
    RESEARCH = "research"
    ANALYSIS = "analysis"
    PLANNING = "planning"
    PATTERN_MINING = "pattern_mining"
    DEEP_ANALYSIS = "deep_analysis"
    STRATEGIC_PLANNING = "strategic_planning"
    COMPREHENSIVE = "comprehensive"


class AgentType(str, Enum):
    """Available agent types."""
    RESEARCH = "research"
    ANALYSIS = "analysis"
    PLANNING = "planning"
    PATTERN_MINING = "pattern_mining"


class CrewType(str, Enum):
    """Available crew configurations."""
    RESEARCH_ANALYSIS = "research_analysis"
    STRATEGIC_PLANNING = "strategic_planning"
    ADVANCED_ANALYTICS = "advanced_analytics"
    COMPREHENSIVE = "comprehensive"


class ExecutionStatus(str, Enum):
    """Execution status values."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


# Base Models
class BaseResponse(BaseModel):
    """Base response model."""
    success: bool = Field(..., description="Whether the operation was successful")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")
    

class HealthCheckResponse(BaseResponse):
    """Health check response."""
    status: str = Field(..., description="Service health status")
    service: str = Field(..., description="Service name")
    version: str = Field(..., description="Service version")


# requisição Models
class CrewTaskRequest(BaseModel):
    """Request model for CrewAI task execution."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "task_type": "analysis",
                "task_description": "Analyze delivery patterns for DKA project",
                "project_keys": ["DKA", "RUS"],
                "session_id": "session_123",
                "crew_type": "research_analysis",
                "timeout": 300,
                "context": {"focus": "delivery_velocity"},
                "expected_output": "Detailed analysis with recommendations"
            }
        }
    )
    
    task_type: TaskType = Field(..., description="Type of task to execute")
    task_description: str = Field(..., description="Detailed description of the task")
    project_keys: List[str] = Field(default_factory=list, description="Relevant project keys")
    session_id: str = Field(..., description="Session identifier for tracking")
    crew_type: Optional[CrewType] = Field(None, description="Specific crew to use")
    timeout: Optional[int] = Field(300, description="Task timeout in seconds")
    context: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional context")
    expected_output: Optional[str] = Field(None, description="Expected output format")
    parameters: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Task-specific parameters")


class AgentExecutionRequest(BaseModel):
    """Request model for single agent execution."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "agent_type": "research",
                "task_data": {
                    "query": "authentication patterns",
                    "project_keys": ["AHW"],
                    "depth": "comprehensive"
                },
                "session_id": "session_123",
                "context": {"timeframe": "last_30_days"}
            }
        }
    )
    
    agent_type: AgentType = Field(..., description="Type of agent to execute")
    task_data: Dict[str, Any] = Field(..., description="Agent-specific task data")
    session_id: str = Field(..., description="Session identifier")
    context: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Execution context")
    timeout: Optional[int] = Field(180, description="Execution timeout in seconds")


class BridgeNotificationRequest(BaseModel):
    """Request model for TypeScript bridge notifications."""
    event_type: str = Field(..., description="Type of event")
    payload: Dict[str, Any] = Field(..., description="Event payload")
    session_id: Optional[str] = Field(None, description="Associated session ID")
    priority: str = Field("normal", description="Notification priority")


# resposta Models
class CrewTaskResponse(BaseResponse):
    """Response model for CrewAI task execution."""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "success": True,
                "task_id": "task_123_456789",
                "result": {
                    "analysis_type": "delivery_velocity",
                    "findings": ["Velocity improved 15% last sprint"],
                    "recommendations": ["Continue current practices"],
                    "confidence": 0.85
                },
                "execution_time": 45.2,
                "agents_used": ["research", "analysis"],
                "metadata": {
                    "crew_type": "research_analysis",
                    "task_count": 2,
                    "session_id": "session_123"
                },
                "timestamp": "2024-01-15T10:30:00Z"
            }
        }
    )
    
    task_id: str = Field(..., description="Unique task identifier")
    result: Optional[Dict[str, Any]] = Field(None, description="Task execution result")
    error: Optional[str] = Field(None, description="Error message if failed")
    execution_time: float = Field(..., description="Execution time in seconds")
    agents_used: List[str] = Field(default_factory=list, description="Agents that participated")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class AgentExecutionResponse(BaseResponse):
    """Response model for single agent execution."""
    agent_type: str = Field(..., description="Agent type that was executed")
    result: Optional[Dict[str, Any]] = Field(None, description="Execution result")
    error: Optional[str] = Field(None, description="Error message if failed")
    execution_time: float = Field(..., description="Execution time in seconds")
    session_id: str = Field(..., description="Session identifier")


class AgentStatusResponse(BaseModel):
    """Agent status information."""
    agent_type: str = Field(..., description="Agent type")
    status: str = Field(..., description="Agent status")
    initialized: bool = Field(..., description="Whether agent is initialized")
    execution_count: int = Field(..., description="Number of executions")
    last_execution: Optional[datetime] = Field(None, description="Last execution time")
    metrics: Dict[str, Any] = Field(default_factory=dict, description="Performance metrics")
    error: Optional[str] = Field(None, description="Last error if any")


class DetailedHealthResponse(BaseModel):
    """Detailed health check response."""
    status: str = Field(..., description="Overall service status")
    service: str = Field(..., description="Service name")
    version: str = Field(..., description="Service version")
    components: Dict[str, Any] = Field(..., description="Component health status")
    metrics: Dict[str, Any] = Field(default_factory=dict, description="Service metrics")
    timestamp: datetime = Field(default_factory=datetime.now, description="Health check timestamp")


class BridgeStatusResponse(BaseModel):
    """TypeScript bridge status response."""
    connected: bool = Field(..., description="Whether bridge is connected")
    typescript_service_url: str = Field(..., description="TypeScript service URL")
    last_ping: Optional[datetime] = Field(None, description="Last successful ping")
    connection_attempts: int = Field(0, description="Connection attempt count")
    error: Optional[str] = Field(None, description="Last connection error")


# Data Models
class ProjectSummary(BaseModel):
    """Project summary data model."""
    key: str = Field(..., description="Project key")
    name: str = Field(..., description="Project name")
    description: Optional[str] = Field(None, description="Project description")
    issue_count: int = Field(0, description="Total issue count")
    epic_count: int = Field(0, description="Epic count")
    last_updated: datetime = Field(..., description="Last update timestamp")


class IssueData(BaseModel):
    """Issue data model."""
    key: str = Field(..., description="Issue key")
    summary: str = Field(..., description="Issue summary")
    description: Optional[str] = Field(None, description="Issue description")
    status: str = Field(..., description="Issue status")
    issue_type: str = Field(..., description="Issue type")
    created: Optional[datetime] = Field(None, description="Created timestamp")
    updated: Optional[datetime] = Field(None, description="Updated timestamp")
    resolved: Optional[datetime] = Field(None, description="Resolved timestamp")
    assignee: Optional[str] = Field(None, description="Assignee")
    reporter: Optional[str] = Field(None, description="Reporter")
    project_key: str = Field(..., description="Project key")
    similarity_score: Optional[float] = Field(None, description="Similarity score for searches")


class PatternInsight(BaseModel):
    """Pattern analysis insight."""
    pattern_type: str = Field(..., description="Type of pattern detected")
    description: str = Field(..., description="Pattern description")
    confidence: float = Field(..., description="Confidence score (0-1)")
    frequency: Optional[str] = Field(None, description="Pattern frequency")
    impact: Optional[str] = Field(None, description="Impact level")
    recommendation: Optional[str] = Field(None, description="Recommended action")


class DeliveryMetrics(BaseModel):
    """Delivery velocity metrics."""
    project_key: str = Field(..., description="Project key")
    avg_cycle_time_days: Optional[float] = Field(None, description="Average cycle time in days")
    total_resolved: int = Field(0, description="Total resolved issues")
    velocity_trend: Optional[str] = Field(None, description="Velocity trend")
    last_sprint_velocity: Optional[float] = Field(None, description="Last sprint velocity")


class RiskAssessment(BaseModel):
    """Risk assessment data."""
    risk_type: str = Field(..., description="Type of risk")
    severity: str = Field(..., description="Risk severity")
    probability: float = Field(..., description="Risk probability (0-1)")
    impact: Optional[str] = Field(None, description="Potential impact")
    mitigation: Optional[str] = Field(None, description="Mitigation strategy")
    timeline: Optional[str] = Field(None, description="Risk timeline")


class TeamCapacity(BaseModel):
    """Team capacity information."""
    project_key: str = Field(..., description="Project key")
    team_members: List[Dict[str, Any]] = Field(default_factory=list, description="Team member data")
    total_assignments: int = Field(0, description="Total active assignments")
    utilization_rate: Optional[float] = Field(None, description="Team utilization rate")
    capacity_trend: Optional[str] = Field(None, description="Capacity trend")


class AnalysisResult(BaseModel):
    """Analysis result container."""
    analysis_type: str = Field(..., description="Type of analysis performed")
    insights: List[PatternInsight] = Field(default_factory=list, description="Generated insights")
    metrics: Dict[str, Any] = Field(default_factory=dict, description="Quantitative metrics")
    recommendations: List[str] = Field(default_factory=list, description="Action recommendations")
    confidence: float = Field(..., description="Overall confidence score")
    data_points: int = Field(0, description="Number of data points analyzed")


class ResearchResult(BaseModel):
    """Research task result."""
    research_type: str = Field(..., description="Type of research conducted")
    findings: List[str] = Field(default_factory=list, description="Research findings")
    sources: List[str] = Field(default_factory=list, description="Data sources used")
    context: Dict[str, Any] = Field(default_factory=dict, description="Research context")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations")
    confidence: float = Field(..., description="Research confidence score")


class PlanningResult(BaseModel):
    """Planning task result."""
    plan_type: str = Field(..., description="Type of plan created")
    objectives: List[str] = Field(default_factory=list, description="Plan objectives")
    timeline: str = Field(..., description="Plan timeline")
    milestones: List[Dict[str, Any]] = Field(default_factory=list, description="Key milestones")
    resources: Dict[str, Any] = Field(default_factory=dict, description="Resource requirements")
    risks: List[RiskAssessment] = Field(default_factory=list, description="Identified risks")
    success_metrics: List[str] = Field(default_factory=list, description="Success metrics")


class PatternMiningResult(BaseModel):
    """Pattern mining result."""
    mining_type: str = Field(..., description="Type of pattern mining")
    discovered_patterns: List[PatternInsight] = Field(default_factory=list, description="Discovered patterns")
    anomalies: List[Dict[str, Any]] = Field(default_factory=list, description="Detected anomalies")
    correlations: List[Dict[str, Any]] = Field(default_factory=list, description="Found correlations")
    predictions: List[str] = Field(default_factory=list, description="Predictive insights")
    confidence: float = Field(..., description="Overall confidence score")


# erro Models
class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")
    request_id: Optional[str] = Field(None, description="Request identifier")


class ValidationError(BaseModel):
    """Validation error model."""
    field: str = Field(..., description="Field with validation error")
    message: str = Field(..., description="Validation error message")
    invalid_value: Any = Field(None, description="Invalid value provided")


# Configuração Models
class AgentConfig(BaseModel):
    """Agent configuration model."""
    agent_type: str = Field(..., description="Agent type")
    enabled: bool = Field(True, description="Whether agent is enabled")
    max_iter: int = Field(25, description="Maximum iterations")
    max_execution_time: int = Field(300, description="Maximum execution time")
    verbose: bool = Field(True, description="Verbose output")
    allow_delegation: bool = Field(False, description="Allow delegation to other agents")
    backstory: Optional[str] = Field(None, description="Agent backstory")
    tools: List[str] = Field(default_factory=list, description="Available tools")


class ServiceMetrics(BaseModel):
    """Service performance metrics."""
    total_requests: int = Field(0, description="Total requests processed")
    successful_requests: int = Field(0, description="Successful requests")
    failed_requests: int = Field(0, description="Failed requests")
    avg_response_time: float = Field(0.0, description="Average response time")
    active_tasks: int = Field(0, description="Currently active tasks")
    agent_utilization: Dict[str, float] = Field(default_factory=dict, description="Agent utilization rates")
    uptime: float = Field(0.0, description="Service uptime in seconds")
    last_reset: datetime = Field(default_factory=datetime.now, description="Last metrics reset")


# exportar todos models
__all__ = [
    # Enums
    "TaskType",
    "AgentType", 
    "CrewType",
    "ExecutionStatus",
    
    # requisição Models
    "CrewTaskRequest",
    "AgentExecutionRequest",
    "BridgeNotificationRequest",
    
    # resposta Models
    "BaseResponse",
    "HealthCheckResponse",
    "CrewTaskResponse",
    "AgentExecutionResponse",
    "AgentStatusResponse",
    "DetailedHealthResponse",
    "BridgeStatusResponse",
    
    # Data Models
    "ProjectSummary",
    "IssueData",
    "PatternInsight",
    "DeliveryMetrics",
    "RiskAssessment",
    "TeamCapacity",
    "AnalysisResult",
    "ResearchResult",
    "PlanningResult",
    "PatternMiningResult",
    
    # erro Models
    "ErrorResponse",
    "ValidationError",
    
    # Configuração Models
    "AgentConfig",
    "ServiceMetrics"
]