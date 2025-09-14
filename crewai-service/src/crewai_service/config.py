"""
Configuration settings for CrewAI microservice.
"""

from functools import lru_cache
from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Service Configuration
    service_name: str = Field(default="crewai-microservice", description="Service name")
    version: str = Field(default="1.0.0", description="Service version")
    environment: str = Field(default="development", description="Environment (development/staging/production)")
    
    # Server Configuration
    host: str = Field(default="0.0.0.0", description="Host to bind the server")
    port: int = Field(default=8001, description="Port to bind the server")
    log_level: str = Field(default="INFO", description="Logging level")
    
    # CORS Configuration
    allowed_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"],
        description="Allowed CORS origins"
    )
    
    # Neo4j Configuration
    neo4j_uri: str = Field(..., description="Neo4j database URI")
    neo4j_user: str = Field(default="neo4j", description="Neo4j username")
    neo4j_password: str = Field(..., description="Neo4j password")
    neo4j_database: str = Field(default="neo4j", description="Neo4j database name")
    neo4j_max_connection_pool_size: int = Field(default=50, description="Neo4j max connections")
    
    # Claude Code SDK Configuration
    claude_sdk_enabled: bool = Field(default=True, description="Enable Claude Code SDK")
    claude_sdk_working_dir: str = Field(default=".", description="Working directory for Claude SDK")
    claude_sdk_permission_mode: str = Field(default="bypassPermissions", description="Permission mode for automation")
    claude_sdk_streaming: bool = Field(default=True, description="Enable streaming responses")
    claude_sdk_verbose: int = Field(default=1, description="Verbose level (0-3)")
    claude_sdk_allowed_tools: List[str] = Field(
        default=["Read", "Write", "Edit", "Bash", "Grep", "Glob"],
        description="Allowed tools for Claude SDK"
    )
    
    # CrewAI Configuration
    crewai_verbose: bool = Field(default=True, description="CrewAI verbose mode")
    crewai_memory: bool = Field(default=True, description="CrewAI memory enabled")
    crewai_cache: bool = Field(default=True, description="CrewAI cache enabled")
    crewai_max_iter: int = Field(default=25, description="CrewAI max iterations")
    crewai_max_execution_time: int = Field(default=300, description="CrewAI max execution time (seconds)")
    
    # Task Queue Configuration (Redis/Celery)
    redis_url: str = Field(default="redis://localhost:6379/0", description="Redis URL for task queue")
    task_queue_enabled: bool = Field(default=True, description="Enable task queue")
    
    # TypeScript Bridge Configuration
    typescript_service_url: str = Field(
        default="http://localhost:3000",
        description="TypeScript service base URL"
    )
    bridge_enabled: bool = Field(default=True, description="Enable TypeScript bridge")
    bridge_timeout: int = Field(default=30, description="Bridge request timeout (seconds)")
    bridge_retry_attempts: int = Field(default=3, description="Bridge retry attempts")
    
    # Performance Configuration
    max_concurrent_tasks: int = Field(default=10, description="Maximum concurrent tasks")
    task_timeout: int = Field(default=600, description="Task timeout (seconds)")
    cache_enabled: bool = Field(default=True, description="Enable caching")
    cache_ttl: int = Field(default=3600, description="Cache TTL (seconds)")
    
    # Monitoring Configuration
    metrics_enabled: bool = Field(default=True, description="Enable metrics collection")
    monitoring_port: int = Field(default=8002, description="Metrics/monitoring port")
    
    # Agent Configuration
    research_agent_enabled: bool = Field(default=True, description="Enable research agent")
    analysis_agent_enabled: bool = Field(default=True, description="Enable analysis agent")
    planning_agent_enabled: bool = Field(default=True, description="Enable planning agent")
    pattern_mining_agent_enabled: bool = Field(default=True, description="Enable pattern mining agent")
    
    # Security Configuration
    api_key_header: str = Field(default="X-API-Key", description="API key header name")
    api_key: Optional[str] = Field(default=None, description="API key for authentication")
    
    # Development Configuration
    debug: bool = Field(default=False, description="Debug mode")
    reload: bool = Field(default=False, description="Auto-reload on code changes")
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment.lower() == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment.lower() == "production"
    
    @property
    def neo4j_config(self) -> dict:
        """Get Neo4j connection configuration."""
        return {
            "uri": self.neo4j_uri,
            "auth": (self.neo4j_user, self.neo4j_password),
            "database": self.neo4j_database,
            "max_connection_pool_size": self.neo4j_max_connection_pool_size,
        }
    
    @property
    def claude_sdk_config(self) -> dict:
        """Get Claude Code SDK configuration."""
        return {
            "enabled": self.claude_sdk_enabled,
            "working_dir": self.claude_sdk_working_dir,
            "permission_mode": self.claude_sdk_permission_mode,
            "streaming": self.claude_sdk_streaming,
            "verbose": self.claude_sdk_verbose,
            "allowed_tools": self.claude_sdk_allowed_tools,
        }
    
    @property
    def crewai_config(self) -> dict:
        """Get CrewAI configuration."""
        return {
            "verbose": self.crewai_verbose,
            "memory": self.crewai_memory,
            "cache": self.crewai_cache,
            "max_iter": self.crewai_max_iter,
            "max_execution_time": self.crewai_max_execution_time,
        }
    
    def get_agent_config(self, agent_type: str) -> dict:
        """Get configuration for a specific agent type."""
        base_config = {
            "verbose": self.crewai_verbose,
            "max_iter": self.crewai_max_iter,
            "max_execution_time": self.crewai_max_execution_time,
        }
        
        # Agent-specific configurations
        if agent_type == "research":
            base_config.update({
                "allow_delegation": True,
                "backstory": "Expert researcher specializing in deep analysis of software development patterns",
            })
        elif agent_type == "analysis":
            base_config.update({
                "allow_delegation": False,
                "backstory": "Senior data analyst with expertise in pattern recognition and insights",
            })
        elif agent_type == "planning":
            base_config.update({
                "allow_delegation": True,
                "backstory": "Strategic planning expert with deep understanding of project management",
            })
        elif agent_type == "pattern_mining":
            base_config.update({
                "allow_delegation": False,
                "backstory": "Advanced pattern mining specialist with machine learning expertise",
            })
        
        return base_config


@lru_cache()
def get_settings() -> Settings:
    """Get cached application settings."""
    return Settings()


# Configuration validation
def validate_config(settings: Settings) -> None:
    """Validate configuration settings."""
    errors = []
    
    # Required fields validation
    if not settings.neo4j_uri:
        errors.append("NEO4J_URI is required")
    
    if not settings.neo4j_password:
        errors.append("NEO4J_PASSWORD is required")
    
    # OpenAI API key validation removed - not defined in this config
    
    # Port validation
    if not (1024 <= settings.port <= 65535):
        errors.append("PORT must be between 1024 and 65535")
    
    if not (1024 <= settings.monitoring_port <= 65535):
        errors.append("MONITORING_PORT must be between 1024 and 65535")
    
    # Performance settings validation
    if settings.max_concurrent_tasks <= 0:
        errors.append("MAX_CONCURRENT_TASKS must be positive")
    
    if settings.task_timeout <= 0:
        errors.append("TASK_TIMEOUT must be positive")
    
    # Environment validation
    valid_environments = ["development", "staging", "production"]
    if settings.environment not in valid_environments:
        errors.append(f"ENVIRONMENT must be one of: {', '.join(valid_environments)}")
    
    if errors:
        raise ValueError(f"Configuration validation failed: {'; '.join(errors)}")


# Initialize and validate settings on module import
try:
    _settings = get_settings()
    validate_config(_settings)
except Exception as e:
    # Log error but don't crash the module import
    import logging
    logging.error(f"Configuration error: {e}")
    # Re-raise in production to fail fast
    if getattr(_settings, 'is_production', False):
        raise