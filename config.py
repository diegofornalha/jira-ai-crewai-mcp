"""
Configuration for JIRA AI CrewAI Enhanced
Using MCP Neo4j for memory and knowledge graph
"""

import os
from pathlib import Path
from typing import List, Optional
from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with MCP Neo4j integration"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # Application
    app_name: str = Field(default="JIRA AI CrewAI Enhanced", description="Application name")
    version: str = Field(default="3.0.0", description="Application version")
    environment: str = Field(default="development", description="Environment")
    debug: bool = Field(default=True, description="Debug mode")

    # Server
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    log_level: str = Field(default="INFO", description="Log level")

    # Claude Code SDK
    claude_sdk_enabled: bool = Field(default=True, description="Enable Claude SDK")
    claude_sdk_working_dir: str = Field(default=".", description="Working directory")
    claude_sdk_permission_mode: str = Field(default="bypassPermissions", description="Permission mode")
    claude_sdk_verbose: int = Field(default=1, description="Verbose level")
    claude_sdk_streaming: bool = Field(default=True, description="Enable streaming")
    claude_sdk_allowed_tools: List[str] = Field(
        default=["Read", "Write", "Edit", "Bash", "Grep", "Glob"],
        description="Allowed Claude tools"
    )

    # MCP Neo4j Configuration (usando nosso próprio)
    mcp_neo4j_enabled: bool = Field(default=True, description="Use MCP Neo4j for memory")
    neo4j_uri: str = Field(default="neo4j://localhost:7687", description="Neo4j URI")
    neo4j_user: str = Field(default="neo4j", description="Neo4j user")
    neo4j_password: str = Field(..., description="Neo4j password")
    neo4j_database: str = Field(default="neo4j", description="Neo4j database")

    # JIRA Configuration (Enhanced with Jayrah)
    jira_url: str = Field(default="", description="JIRA instance URL")
    jira_username: str = Field(default="", description="JIRA username")
    jira_api_token: str = Field(default="", description="JIRA API token")
    jira_project_key: str = Field(default="", description="Default JIRA project")
    jira_api_version: str = Field(default="3", description="JIRA API version (2 or 3)")
    jira_auth_method: str = Field(default="basic", description="Auth method (basic or bearer)")
    jira_enable_cache: bool = Field(default=True, description="Enable JIRA caching")
    jira_cache_ttl: int = Field(default=300, description="Cache TTL in seconds")

    # CrewAI Configuration
    crewai_verbose: bool = Field(default=True, description="CrewAI verbose mode")
    crewai_memory: bool = Field(default=True, description="CrewAI memory enabled")
    crewai_cache: bool = Field(default=True, description="CrewAI cache enabled")
    crewai_max_iter: int = Field(default=25, description="Max iterations")
    crewai_max_execution_time: int = Field(default=300, description="Max execution time")

    # Redis Configuration (for caching)
    redis_url: str = Field(default="redis://localhost:6379/0", description="Redis URL")
    cache_enabled: bool = Field(default=True, description="Enable caching")
    cache_ttl: int = Field(default=3600, description="Cache TTL in seconds")

    # WebSocket Configuration
    ws_heartbeat_interval: int = Field(default=30, description="WebSocket heartbeat interval")
    ws_max_connections: int = Field(default=100, description="Max WebSocket connections")

    # Streamlit Configuration
    streamlit_port: int = Field(default=8501, description="Streamlit port")
    streamlit_theme: str = Field(default="dark", description="Streamlit theme")

    # Security
    api_key: Optional[str] = Field(default=None, description="API key for authentication")
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8501"],
        description="CORS origins"
    )

    # Monitoring
    metrics_enabled: bool = Field(default=True, description="Enable metrics")
    sentry_dsn: Optional[str] = Field(default=None, description="Sentry DSN")

    @property
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.environment.lower() == "development"

    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment.lower() == "production"

    @property
    def data_dir(self) -> Path:
        """Get data directory"""
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)
        return data_dir

    @property
    def logs_dir(self) -> Path:
        """Get logs directory"""
        logs_dir = Path("logs")
        logs_dir.mkdir(exist_ok=True)
        return logs_dir

    @property
    def neo4j_config(self) -> dict:
        """Get Neo4j configuration for MCP"""
        return {
            "uri": self.neo4j_uri,
            "auth": (self.neo4j_user, self.neo4j_password),
            "database": self.neo4j_database,
        }

    def get_mcp_tools(self) -> List[str]:
        """Get list of MCP tools to use"""
        tools = []

        # Neo4j Memory MCP tools
        if self.mcp_neo4j_enabled:
            tools.extend([
                "mcp__neo4j-memory__search_memories",
                "mcp__neo4j-memory__create_memory",
                "mcp__neo4j-memory__create_connection",
                "mcp__neo4j-memory__update_memory",
                "mcp__neo4j-memory__delete_memory",
                "mcp__neo4j-memory__get_context_for_task",
                "mcp__neo4j-memory__learn_from_result",
                "mcp__neo4j-memory__suggest_best_approach",
            ])

        return tools


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Export
__all__ = ["Settings", "get_settings"]