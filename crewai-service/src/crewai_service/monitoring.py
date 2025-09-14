"""
Monitoring and metrics collection for CrewAI microservice.
"""

import time
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from collections import defaultdict, deque

import structlog
from fastapi import FastAPI
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CollectorRegistry

logger = structlog.get_logger(__name__)


# Prometheus metrics
REGISTRY = CollectorRegistry()

# Request metrics
REQUEST_COUNT = Counter(
    'crewai_requests_total',
    'Total number of requests',
    ['method', 'endpoint', 'status'],
    registry=REGISTRY
)

REQUEST_DURATION = Histogram(
    'crewai_request_duration_seconds',
    'Request duration in seconds',
    ['method', 'endpoint'],
    registry=REGISTRY
)

# Task metrics
TASK_COUNT = Counter(
    'crewai_tasks_total',
    'Total number of tasks executed',
    ['task_type', 'agent', 'status'],
    registry=REGISTRY
)

TASK_DURATION = Histogram(
    'crewai_task_duration_seconds',
    'Task execution duration in seconds',
    ['task_type', 'agent'],
    registry=REGISTRY
)

# Agent metrics
AGENT_EXECUTION_COUNT = Counter(
    'crewai_agent_executions_total',
    'Total agent executions',
    ['agent_type', 'status'],
    registry=REGISTRY
)

AGENT_EXECUTION_DURATION = Histogram(
    'crewai_agent_execution_seconds',
    'Agent execution duration',
    ['agent_type'],
    registry=REGISTRY
)

# System metrics
ACTIVE_TASKS = Gauge(
    'crewai_active_tasks',
    'Number of currently active tasks',
    registry=REGISTRY
)

MEMORY_USAGE = Gauge(
    'crewai_memory_usage_bytes',
    'Memory usage in bytes',
    registry=REGISTRY
)

# Neo4j metrics
NEO4J_QUERY_COUNT = Counter(
    'crewai_neo4j_queries_total',
    'Total Neo4j queries',
    ['query_type', 'status'],
    registry=REGISTRY
)

NEO4J_QUERY_DURATION = Histogram(
    'crewai_neo4j_query_seconds',
    'Neo4j query duration',
    ['query_type'],
    registry=REGISTRY
)

# Bridge metrics
BRIDGE_REQUESTS = Counter(
    'crewai_bridge_requests_total',
    'Total bridge requests to TypeScript service',
    ['request_type', 'status'],
    registry=REGISTRY
)

BRIDGE_DURATION = Histogram(
    'crewai_bridge_request_seconds',
    'Bridge request duration',
    ['request_type'],
    registry=REGISTRY
)


class MetricsCollector:
    """Collects and manages service metrics."""
    
    def __init__(self):
        self.start_time = datetime.now()
        self.service_metrics = {
            "requests": {
                "total": 0,
                "success": 0,
                "error": 0,
                "avg_response_time": 0.0
            },
            "tasks": {
                "total": 0,
                "success": 0,
                "error": 0,
                "avg_execution_time": 0.0
            },
            "agents": {
                "research": {"executions": 0, "avg_time": 0.0, "success_rate": 0.0},
                "analysis": {"executions": 0, "avg_time": 0.0, "success_rate": 0.0},
                "planning": {"executions": 0, "avg_time": 0.0, "success_rate": 0.0},
                "pattern_mining": {"executions": 0, "avg_time": 0.0, "success_rate": 0.0}
            },
            "neo4j": {
                "queries": 0,
                "avg_query_time": 0.0,
                "connection_status": "unknown"
            },
            "bridge": {
                "requests": 0,
                "success_rate": 0.0,
                "avg_response_time": 0.0,
                "connection_status": "unknown"
            }
        }
        
        # Recent metrics for moving averages
        self.recent_response_times = deque(maxlen=100)
        self.recent_task_times = deque(maxlen=100)
        self.agent_times = defaultdict(lambda: deque(maxlen=50))
        
        # Error tracking
        self.error_log = deque(maxlen=50)
        self.warning_log = deque(maxlen=100)
    
    def record_request(
        self, 
        method: str, 
        endpoint: str, 
        status_code: int, 
        duration: float
    ) -> None:
        """Record HTTP request metrics."""
        # Prometheus metrics
        REQUEST_COUNT.labels(
            method=method, 
            endpoint=endpoint, 
            status=str(status_code)
        ).inc()
        
        REQUEST_DURATION.labels(
            method=method, 
            endpoint=endpoint
        ).observe(duration)
        
        # Internal metrics
        self.service_metrics["requests"]["total"] += 1
        if 200 <= status_code < 400:
            self.service_metrics["requests"]["success"] += 1
        else:
            self.service_metrics["requests"]["error"] += 1
        
        # Update response times
        self.recent_response_times.append(duration)
        if self.recent_response_times:
            self.service_metrics["requests"]["avg_response_time"] = sum(
                self.recent_response_times
            ) / len(self.recent_response_times)
    
    def record_task_execution(
        self,
        task_type: str,
        agent: str,
        duration: float,
        success: bool
    ) -> None:
        """Record task execution metrics."""
        status = "success" if success else "error"
        
        # Prometheus metrics
        TASK_COUNT.labels(
            task_type=task_type,
            agent=agent,
            status=status
        ).inc()
        
        TASK_DURATION.labels(
            task_type=task_type,
            agent=agent
        ).observe(duration)
        
        # Internal metrics
        self.service_metrics["tasks"]["total"] += 1
        if success:
            self.service_metrics["tasks"]["success"] += 1
        else:
            self.service_metrics["tasks"]["error"] += 1
        
        # Update task times
        self.recent_task_times.append(duration)
        if self.recent_task_times:
            self.service_metrics["tasks"]["avg_execution_time"] = sum(
                self.recent_task_times
            ) / len(self.recent_task_times)
    
    def record_agent_execution(
        self,
        agent_type: str,
        duration: float,
        success: bool
    ) -> None:
        """Record agent execution metrics."""
        status = "success" if success else "error"
        
        # Prometheus metrics
        AGENT_EXECUTION_COUNT.labels(
            agent_type=agent_type,
            status=status
        ).inc()
        
        AGENT_EXECUTION_DURATION.labels(
            agent_type=agent_type
        ).observe(duration)
        
        # Internal metrics
        if agent_type in self.service_metrics["agents"]:
            agent_metrics = self.service_metrics["agents"][agent_type]
            agent_metrics["executions"] += 1
            
            # Update agent-specific times
            self.agent_times[agent_type].append(duration)
            if self.agent_times[agent_type]:
                agent_metrics["avg_time"] = sum(
                    self.agent_times[agent_type]
                ) / len(self.agent_times[agent_type])
            
            # Calculate success rate (simplified)
            if success:
                current_rate = agent_metrics.get("success_rate", 0.0)
                executions = agent_metrics["executions"]
                agent_metrics["success_rate"] = (
                    (current_rate * (executions - 1) + 1.0) / executions
                )
    
    def record_neo4j_query(
        self,
        query_type: str,
        duration: float,
        success: bool
    ) -> None:
        """Record Neo4j query metrics."""
        status = "success" if success else "error"
        
        # Prometheus metrics
        NEO4J_QUERY_COUNT.labels(
            query_type=query_type,
            status=status
        ).inc()
        
        NEO4J_QUERY_DURATION.labels(
            query_type=query_type
        ).observe(duration)
        
        # Internal metrics
        self.service_metrics["neo4j"]["queries"] += 1
        
        # Update Neo4j connection status
        self.service_metrics["neo4j"]["connection_status"] = (
            "connected" if success else "error"
        )
    
    def record_bridge_request(
        self,
        request_type: str,
        duration: float,
        success: bool
    ) -> None:
        """Record TypeScript bridge request metrics."""
        status = "success" if success else "error"
        
        # Prometheus metrics
        BRIDGE_REQUESTS.labels(
            request_type=request_type,
            status=status
        ).inc()
        
        BRIDGE_DURATION.labels(
            request_type=request_type
        ).observe(duration)
        
        # Internal metrics
        self.service_metrics["bridge"]["requests"] += 1
        
        # Update bridge connection status
        self.service_metrics["bridge"]["connection_status"] = (
            "connected" if success else "error"
        )
    
    def record_error(self, error_type: str, error_message: str, context: Dict[str, Any]) -> None:
        """Record error for monitoring."""
        error_entry = {
            "timestamp": datetime.now().isoformat(),
            "type": error_type,
            "message": error_message,
            "context": context
        }
        
        self.error_log.append(error_entry)
        logger.error("Error recorded", **error_entry)
    
    def record_warning(self, warning_type: str, warning_message: str) -> None:
        """Record warning for monitoring."""
        warning_entry = {
            "timestamp": datetime.now().isoformat(),
            "type": warning_type,
            "message": warning_message
        }
        
        self.warning_log.append(warning_entry)
        logger.warning("Warning recorded", **warning_entry)
    
    def update_active_tasks(self, count: int) -> None:
        """Update active task count."""
        ACTIVE_TASKS.set(count)
    
    def update_memory_usage(self, bytes_used: int) -> None:
        """Update memory usage metric."""
        MEMORY_USAGE.set(bytes_used)
    
    def get_service_metrics(self) -> Dict[str, Any]:
        """Get current service metrics."""
        uptime = datetime.now() - self.start_time
        
        return {
            "service": {
                "name": "crewai-microservice",
                "version": "1.0.0",
                "uptime_seconds": uptime.total_seconds(),
                "start_time": self.start_time.isoformat(),
                "current_time": datetime.now().isoformat()
            },
            "metrics": self.service_metrics.copy(),
            "recent_errors": list(self.error_log),
            "recent_warnings": list(self.warning_log)
        }
    
    def get_health_summary(self) -> Dict[str, Any]:
        """Get health summary for monitoring."""
        total_requests = self.service_metrics["requests"]["total"]
        success_rate = 0.0
        if total_requests > 0:
            success_rate = self.service_metrics["requests"]["success"] / total_requests
        
        total_tasks = self.service_metrics["tasks"]["total"]
        task_success_rate = 0.0
        if total_tasks > 0:
            task_success_rate = self.service_metrics["tasks"]["success"] / total_tasks
        
        return {
            "healthy": success_rate >= 0.95 and task_success_rate >= 0.90,
            "success_rate": success_rate,
            "task_success_rate": task_success_rate,
            "error_count_last_hour": len([
                error for error in self.error_log
                if datetime.fromisoformat(error["timestamp"]) > datetime.now() - timedelta(hours=1)
            ]),
            "neo4j_connected": self.service_metrics["neo4j"]["connection_status"] == "connected",
            "bridge_connected": self.service_metrics["bridge"]["connection_status"] == "connected"
        }


# Global metrics collector instance
metrics_collector = MetricsCollector()


def setup_monitoring(app: FastAPI) -> None:
    """Setup monitoring middleware and endpoints."""
    
    @app.middleware("http")
    async def monitoring_middleware(request, call_next):
        """Middleware to collect request metrics."""
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Record metrics
        duration = time.time() - start_time
        metrics_collector.record_request(
            method=request.method,
            endpoint=request.url.path,
            status_code=response.status_code,
            duration=duration
        )
        
        return response
    
    # Add Prometheus metrics endpoint
    @app.get("/metrics")
    async def prometheus_metrics():
        """Prometheus metrics endpoint."""
        return generate_latest(REGISTRY)
    
    logger.info("Monitoring middleware and endpoints configured")


def get_metrics() -> Dict[str, Any]:
    """Get current service metrics."""
    return metrics_collector.get_service_metrics()


def get_health_summary() -> Dict[str, Any]:
    """Get health summary."""
    return metrics_collector.get_health_summary()


# Monitoring decorators
def monitor_task_execution(task_type: str, agent: str):
    """Decorator to monitor task execution."""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            success = False
            
            try:
                result = await func(*args, **kwargs)
                success = True
                return result
            except Exception as e:
                metrics_collector.record_error(
                    error_type="task_execution",
                    error_message=str(e),
                    context={"task_type": task_type, "agent": agent}
                )
                raise
            finally:
                duration = time.time() - start_time
                metrics_collector.record_task_execution(
                    task_type=task_type,
                    agent=agent,
                    duration=duration,
                    success=success
                )
        
        return wrapper
    return decorator


def monitor_agent_execution(agent_type: str):
    """Decorator to monitor agent execution."""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            success = False
            
            try:
                result = await func(*args, **kwargs)
                success = True
                return result
            except Exception as e:
                metrics_collector.record_error(
                    error_type="agent_execution",
                    error_message=str(e),
                    context={"agent_type": agent_type}
                )
                raise
            finally:
                duration = time.time() - start_time
                metrics_collector.record_agent_execution(
                    agent_type=agent_type,
                    duration=duration,
                    success=success
                )
        
        return wrapper
    return decorator


def monitor_neo4j_query(query_type: str):
    """Decorator to monitor Neo4j queries."""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            success = False
            
            try:
                result = await func(*args, **kwargs)
                success = True
                return result
            except Exception as e:
                metrics_collector.record_error(
                    error_type="neo4j_query",
                    error_message=str(e),
                    context={"query_type": query_type}
                )
                raise
            finally:
                duration = time.time() - start_time
                metrics_collector.record_neo4j_query(
                    query_type=query_type,
                    duration=duration,
                    success=success
                )
        
        return wrapper
    return decorator


def monitor_bridge_request(request_type: str):
    """Decorator to monitor bridge requests."""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            success = False
            
            try:
                result = await func(*args, **kwargs)
                success = True
                return result
            except Exception as e:
                metrics_collector.record_error(
                    error_type="bridge_request",
                    error_message=str(e),
                    context={"request_type": request_type}
                )
                raise
            finally:
                duration = time.time() - start_time
                metrics_collector.record_bridge_request(
                    request_type=request_type,
                    duration=duration,
                    success=success
                )
        
        return wrapper
    return decorator


# Utility functions for monitoring
def get_system_metrics() -> Dict[str, Any]:
    """Get system-level metrics."""
    import psutil
    import os
    
    try:
        process = psutil.Process(os.getpid())
        
        system_metrics = {
            "cpu_percent": process.cpu_percent(),
            "memory_info": {
                "rss": process.memory_info().rss,
                "vms": process.memory_info().vms,
                "percent": process.memory_percent()
            },
            "threads": process.num_threads(),
            "open_files": len(process.open_files()),
            "connections": len(process.connections())
        }
        
        # Update Prometheus gauge
        metrics_collector.update_memory_usage(process.memory_info().rss)
        
        return system_metrics
        
    except Exception as e:
        logger.error("Failed to get system metrics", error=str(e))
        return {"error": str(e)}


# Export monitoring components
__all__ = [
    "setup_monitoring",
    "get_metrics",
    "get_health_summary",
    "get_system_metrics",
    "metrics_collector",
    "monitor_task_execution",
    "monitor_agent_execution",
    "monitor_neo4j_query",
    "monitor_bridge_request"
]