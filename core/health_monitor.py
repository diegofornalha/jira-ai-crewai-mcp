"""
Health Monitor - Sistema completo de health checks
"""

import asyncio
from typing import Dict, Any, List
from datetime import datetime, timedelta
import time

import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

logger = structlog.get_logger(__name__)


class HealthMonitor:
    """Monitor de saúde para todos os componentes do sistema"""

    def __init__(self, enhanced_service):
        self.service = enhanced_service
        self.last_check = None
        self.check_history = []
        self.component_status = {}

    async def comprehensive_health_check(self) -> Dict[str, Any]:
        """Health check completo de todos os componentes"""
        start_time = time.time()
        health_report = {
            "timestamp": datetime.now().isoformat(),
            "status": "healthy",
            "components": {},
            "metrics": {},
            "errors": [],
            "warnings": []
        }

        # Check Jayrah/JIRA
        jayrah_health = await self._check_jayrah()
        health_report["components"]["jayrah"] = jayrah_health

        # Check Neo4j
        neo4j_health = await self._check_neo4j()
        health_report["components"]["neo4j"] = neo4j_health

        # Check Claude SDK
        claude_health = await self._check_claude()
        health_report["components"]["claude"] = claude_health

        # Check CrewAI
        crew_health = await self._check_crew()
        health_report["components"]["crew"] = crew_health

        # Check GraphRAG
        graphrag_health = await self._check_graphrag()
        health_report["components"]["graphrag"] = graphrag_health

        # Calculate overall status
        unhealthy_components = [
            name for name, status in health_report["components"].items()
            if status.get("status") == "unhealthy"
        ]

        if unhealthy_components:
            health_report["status"] = "unhealthy"
            health_report["errors"].append(
                f"Unhealthy components: {', '.join(unhealthy_components)}"
            )
        elif any(c.get("status") == "degraded" for c in health_report["components"].values()):
            health_report["status"] = "degraded"
            health_report["warnings"].append("Some components are degraded")

        # Performance metrics
        health_report["metrics"] = {
            "check_duration_ms": int((time.time() - start_time) * 1000),
            "total_components": len(health_report["components"]),
            "healthy_components": sum(
                1 for c in health_report["components"].values()
                if c.get("status") == "healthy"
            )
        }

        # Save check history
        self.last_check = health_report
        self.check_history.append(health_report)
        if len(self.check_history) > 100:
            self.check_history.pop(0)

        logger.info(
            "Health check completed",
            status=health_report["status"],
            duration_ms=health_report["metrics"]["check_duration_ms"]
        )

        return health_report

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def _check_jayrah(self) -> Dict[str, Any]:
        """Check Jayrah/JIRA connectivity"""
        try:
            start = time.time()

            # Test JIRA connection
            if hasattr(self.service, 'jira_client'):
                # Simple test - get server info
                test_result = await asyncio.to_thread(
                    self.service.jira_client.get_server_info
                )

                return {
                    "status": "healthy",
                    "response_time_ms": int((time.time() - start) * 1000),
                    "details": {
                        "connection": "established",
                        "api_available": True
                    }
                }
            else:
                return {
                    "status": "degraded",
                    "message": "JIRA client not initialized"
                }

        except Exception as e:
            logger.error(f"Jayrah health check failed: {e}")
            return {
                "status": "unhealthy",
                "error": str(e)
            }

    async def _check_neo4j(self) -> Dict[str, Any]:
        """Check Neo4j connectivity and performance"""
        try:
            start = time.time()

            if hasattr(self.service, 'neo4j'):
                # Test query
                result = await self.service.neo4j.execute_query(
                    "MATCH (n) RETURN count(n) as count LIMIT 1"
                )

                node_count = result[0]["count"] if result else 0

                return {
                    "status": "healthy",
                    "response_time_ms": int((time.time() - start) * 1000),
                    "details": {
                        "connected": True,
                        "node_count": node_count,
                        "database": self.service.settings.neo4j_database
                    }
                }
            else:
                return {
                    "status": "degraded",
                    "message": "Neo4j service not initialized"
                }

        except Exception as e:
            logger.error(f"Neo4j health check failed: {e}")
            return {
                "status": "unhealthy",
                "error": str(e)
            }

    async def _check_claude(self) -> Dict[str, Any]:
        """Check Claude SDK and MCP tools"""
        try:
            start = time.time()

            if hasattr(self.service, 'claude'):
                # Quick test
                health = await self.service.claude.health_check()

                return {
                    "status": health.get("status", "unknown"),
                    "response_time_ms": int((time.time() - start) * 1000),
                    "details": {
                        "has_memory": health.get("has_memory", False),
                        "mcp_tools_available": len(
                            self.service.settings.get_mcp_tools()
                        ) > 0
                    }
                }
            else:
                return {
                    "status": "degraded",
                    "message": "Claude service not initialized"
                }

        except Exception as e:
            logger.error(f"Claude health check failed: {e}")
            return {
                "status": "unhealthy",
                "error": str(e)
            }

    async def _check_crew(self) -> Dict[str, Any]:
        """Check CrewAI agents status"""
        try:
            if hasattr(self.service, 'crew'):
                # Get crew status
                agent_count = len(self.service.crew.agents) if hasattr(
                    self.service.crew, 'agents'
                ) else 0

                return {
                    "status": "healthy" if agent_count > 0 else "degraded",
                    "details": {
                        "agent_count": agent_count,
                        "ready": True
                    }
                }
            else:
                return {
                    "status": "degraded",
                    "message": "CrewAI service not initialized"
                }

        except Exception as e:
            logger.error(f"CrewAI health check failed: {e}")
            return {
                "status": "unhealthy",
                "error": str(e)
            }

    async def _check_graphrag(self) -> Dict[str, Any]:
        """Check GraphRAG service"""
        try:
            if hasattr(self.service, 'graphrag'):
                # Test search capability
                start = time.time()
                test_results = await self.service.graphrag.hybrid_search(
                    "test", max_results=1
                )

                return {
                    "status": "healthy",
                    "response_time_ms": int((time.time() - start) * 1000),
                    "details": {
                        "search_available": True,
                        "has_embeddings": len(test_results) >= 0
                    }
                }
            else:
                return {
                    "status": "degraded",
                    "message": "GraphRAG service not initialized"
                }

        except Exception as e:
            logger.error(f"GraphRAG health check failed: {e}")
            return {
                "status": "unhealthy",
                "error": str(e)
            }

    async def get_metrics(self) -> Dict[str, Any]:
        """Get system metrics and statistics"""
        metrics = {
            "uptime": self._calculate_uptime(),
            "last_check": self.last_check.get("timestamp") if self.last_check else None,
            "check_history_size": len(self.check_history),
            "component_summary": self._get_component_summary(),
            "performance": self._calculate_performance_metrics()
        }

        return metrics

    def _calculate_uptime(self) -> str:
        """Calculate system uptime"""
        if self.check_history:
            first_check = datetime.fromisoformat(self.check_history[0]["timestamp"])
            uptime = datetime.now() - first_check
            return str(uptime)
        return "0:00:00"

    def _get_component_summary(self) -> Dict[str, int]:
        """Get summary of component statuses"""
        if not self.last_check:
            return {}

        summary = {"healthy": 0, "degraded": 0, "unhealthy": 0}

        for component in self.last_check.get("components", {}).values():
            status = component.get("status", "unknown")
            if status in summary:
                summary[status] += 1

        return summary

    def _calculate_performance_metrics(self) -> Dict[str, float]:
        """Calculate performance metrics from history"""
        if not self.check_history:
            return {}

        recent_checks = self.check_history[-10:]  # Last 10 checks
        durations = [
            c["metrics"]["check_duration_ms"]
            for c in recent_checks
            if "metrics" in c
        ]

        if durations:
            return {
                "avg_check_duration_ms": sum(durations) / len(durations),
                "min_check_duration_ms": min(durations),
                "max_check_duration_ms": max(durations)
            }

        return {}

    async def run_diagnostic(self) -> Dict[str, Any]:
        """Run full system diagnostic"""
        logger.info("Starting system diagnostic...")

        diagnostic = {
            "timestamp": datetime.now().isoformat(),
            "health_check": await self.comprehensive_health_check(),
            "metrics": await self.get_metrics(),
            "recommendations": []
        }

        # Generate recommendations based on health
        if diagnostic["health_check"]["status"] == "unhealthy":
            diagnostic["recommendations"].append(
                "Critical: System is unhealthy. Check error logs immediately."
            )

        if diagnostic["health_check"]["status"] == "degraded":
            diagnostic["recommendations"].append(
                "Warning: Some components are degraded. Monitor closely."
            )

        # Check for slow components
        for name, component in diagnostic["health_check"]["components"].items():
            if component.get("response_time_ms", 0) > 1000:
                diagnostic["recommendations"].append(
                    f"Performance: {name} is responding slowly (>1s)"
                )

        logger.info(
            "Diagnostic completed",
            status=diagnostic["health_check"]["status"],
            recommendations=len(diagnostic["recommendations"])
        )

        return diagnostic


# Circuit Breaker implementation
class CircuitBreaker:
    """Circuit breaker for resilient operations"""

    def __init__(self, failure_threshold: int = 5, recovery_timeout: int = 60):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.last_failure_time = None
        self.state = "closed"  # closed, open, half-open

    async def call(self, func, *args, **kwargs):
        """Execute function with circuit breaker protection"""
        if self.state == "open":
            if self._should_attempt_reset():
                self.state = "half-open"
            else:
                raise Exception("Circuit breaker is open")

        try:
            result = await func(*args, **kwargs)
            self._on_success()
            return result

        except Exception as e:
            self._on_failure()
            raise e

    def _should_attempt_reset(self) -> bool:
        """Check if we should try to reset the circuit"""
        if self.last_failure_time:
            time_since_failure = time.time() - self.last_failure_time
            return time_since_failure >= self.recovery_timeout
        return False

    def _on_success(self):
        """Handle successful call"""
        self.failure_count = 0
        self.state = "closed"

    def _on_failure(self):
        """Handle failed call"""
        self.failure_count += 1
        self.last_failure_time = time.time()

        if self.failure_count >= self.failure_threshold:
            self.state = "open"
            logger.warning(
                "Circuit breaker opened",
                failures=self.failure_count
            )


# Export
__all__ = ["HealthMonitor", "CircuitBreaker"]