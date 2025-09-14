"""
TypeScript Bridge Service

Handles communication between the CrewAI Python microservice
and the existing TypeScript Mastra.ai system.
"""

import asyncio
import json
from datetime import datetime
from typing import Dict, List, Optional, Any, Union

import structlog
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from .config import Settings
from .utils import measure_execution_time, retry_with_backoff, safe_json_dumps, safe_json_loads

logger = structlog.get_logger(__name__)


class TypeScriptBridge:
    """Bridge service for TypeScript integration."""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.typescript_url = settings.typescript_service_url
        self.timeout = settings.bridge_timeout
        self.retry_attempts = settings.bridge_retry_attempts
        
        # Connection state
        self._connected = False
        self._last_ping = None
        self._connection_attempts = 0
        
        # HTTP client
        self._client: Optional[httpx.AsyncClient] = None
        
        # Message queue for reliability
        self._message_queue = asyncio.Queue()
        self._queue_processor_task = None
    
    async def connect(self) -> None:
        """Initialize connection to TypeScript service."""
        try:
            logger.info("🔗 Connecting to TypeScript service", url=self.typescript_url)
            
            # Initialize HTTP client
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(self.timeout),
                limits=httpx.Limits(max_keepalive_connections=20, max_connections=100)
            )
            
            # Test connection
            await self._test_connection()
            
            # Start message queue processor
            if self.settings.bridge_enabled:
                self._queue_processor_task = asyncio.create_task(self._process_message_queue())
            
            self._connected = True
            logger.info("✅ TypeScript bridge connected successfully")
            
        except Exception as e:
            logger.error("❌ Failed to connect TypeScript bridge", error=str(e))
            self._connection_attempts += 1
            raise
    
    async def disconnect(self) -> None:
        """Disconnect from TypeScript service."""
        try:
            logger.info("🔌 Disconnecting TypeScript bridge...")
            
            # Stop queue processor
            if self._queue_processor_task and not self._queue_processor_task.done():
                self._queue_processor_task.cancel()
                try:
                    await self._queue_processor_task
                except asyncio.CancelledError:
                    pass
            
            # Close HTTP client
            if self._client:
                await self._client.aclose()
                self._client = None
            
            self._connected = False
            logger.info("✅ TypeScript bridge disconnected")
            
        except Exception as e:
            logger.error("❌ Error disconnecting TypeScript bridge", error=str(e))
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def _test_connection(self) -> None:
        """Test connection to TypeScript service."""
        try:
            if not self._client:
                raise RuntimeError("HTTP client not initialized")
            
            # Ping TypeScript service
            response = await self._client.get(f"{self.typescript_url}/api/health")
            response.raise_for_status()
            
            self._last_ping = datetime.now()
            logger.debug("TypeScript service ping successful")
            
        except Exception as e:
            logger.error("TypeScript service ping failed", error=str(e))
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform health check on bridge connection."""
        return {
            "healthy": self._connected and self._client is not None,
            "connected": self._connected,
            "typescript_service_url": self.typescript_url,
            "last_ping": self._last_ping.isoformat() if self._last_ping else None,
            "connection_attempts": self._connection_attempts,
            "queue_size": self._message_queue.qsize(),
            "timestamp": datetime.now().isoformat()
        }
    
    async def get_status(self) -> Dict[str, Any]:
        """Get bridge status information."""
        status = await self.health_check()
        
        # Add additional status info
        status.update({
            "bridge_enabled": self.settings.bridge_enabled,
            "timeout": self.timeout,
            "retry_attempts": self.retry_attempts,
            "queue_processor_running": (
                self._queue_processor_task is not None and 
                not self._queue_processor_task.done()
            )
        })
        
        return status
    
    @measure_execution_time
    async def send_notification(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Send notification to TypeScript service."""
        if not self.settings.bridge_enabled:
            logger.debug("Bridge disabled, skipping notification")
            return {"success": True, "message": "Bridge disabled"}
        
        try:
            message = {
                "type": "crewai_notification",
                "timestamp": datetime.now().isoformat(),
                "payload": payload
            }
            
            # Add to queue for reliable delivery
            await self._message_queue.put(message)
            
            logger.debug("Notification queued for TypeScript service", payload_type=payload.get("type"))
            
            return {
                "success": True,
                "message": "Notification queued for delivery",
                "queue_size": self._message_queue.qsize()
            }
            
        except Exception as e:
            logger.error("Failed to queue notification", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    @measure_execution_time
    async def request_typescript_analysis(self, query: str, session_id: str) -> Dict[str, Any]:
        """Request analysis from TypeScript Mastra system."""
        if not self._connected or not self._client:
            raise RuntimeError("TypeScript bridge not connected")
        
        try:
            payload = {
                "query": query,
                "sessionId": session_id,
                "source": "crewai_microservice",
                "timestamp": datetime.now().isoformat()
            }
            
            response = await self._client.post(
                f"{self.typescript_url}/api/query",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            
            result = response.json()
            logger.info("TypeScript analysis completed", session_id=session_id)
            
            return {
                "success": True,
                "result": result,
                "execution_time": response.elapsed.total_seconds()
            }
            
        except Exception as e:
            logger.error("TypeScript analysis failed", session_id=session_id, error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    @measure_execution_time
    async def sync_agent_results(self, agent_type: str, results: Dict[str, Any]) -> Dict[str, Any]:
        """Sync agent results with TypeScript system."""
        if not self._connected or not self._client:
            logger.warning("TypeScript bridge not connected, skipping sync")
            return {"success": False, "error": "Bridge not connected"}
        
        try:
            payload = {
                "agent_type": agent_type,
                "results": results,
                "timestamp": datetime.now().isoformat(),
                "source": "crewai_microservice"
            }
            
            response = await self._client.post(
                f"{self.typescript_url}/api/agent-sync",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            
            result = response.json()
            logger.debug("Agent results synced with TypeScript", agent_type=agent_type)
            
            return {
                "success": True,
                "result": result
            }
            
        except Exception as e:
            logger.error("Failed to sync agent results", agent_type=agent_type, error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_typescript_context(self, session_id: str) -> Dict[str, Any]:
        """Get context from TypeScript system for a session."""
        if not self._connected or not self._client:
            return {"context": {}, "error": "Bridge not connected"}
        
        try:
            response = await self._client.get(
                f"{self.typescript_url}/api/context/{session_id}"
            )
            response.raise_for_status()
            
            context = response.json()
            logger.debug("Retrieved TypeScript context", session_id=session_id)
            
            return {
                "success": True,
                "context": context
            }
            
        except Exception as e:
            logger.warning("Failed to get TypeScript context", session_id=session_id, error=str(e))
            return {
                "success": False,
                "context": {},
                "error": str(e)
            }
    
    async def notify_task_completion(self, task_id: str, results: Dict[str, Any]) -> None:
        """Notify TypeScript system of task completion."""
        notification = {
            "type": "task_completion",
            "task_id": task_id,
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
        await self.send_notification(notification)
    
    async def notify_agent_status_change(self, agent_type: str, status: str, details: Dict[str, Any]) -> None:
        """Notify TypeScript system of agent status change."""
        notification = {
            "type": "agent_status_change",
            "agent_type": agent_type,
            "status": status,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        
        await self.send_notification(notification)
    
    async def _process_message_queue(self) -> None:
        """Background task to process message queue."""
        logger.info("📡 Starting message queue processor")
        
        while True:
            try:
                # Wait for message with timeout
                try:
                    message = await asyncio.wait_for(
                        self._message_queue.get(), 
                        timeout=5.0
                    )
                except asyncio.TimeoutError:
                    continue
                
                # Process message
                await self._send_message_to_typescript(message)
                
                # Mark task as done
                self._message_queue.task_done()
                
            except asyncio.CancelledError:
                logger.info("Message queue processor cancelled")
                break
            except Exception as e:
                logger.error("Error in message queue processor", error=str(e))
                await asyncio.sleep(5)  # Back off on error
    
    @retry_with_backoff(max_retries=3, backoff_factor=2.0)
    async def _send_message_to_typescript(self, message: Dict[str, Any]) -> None:
        """Send individual message to TypeScript service."""
        if not self._client or not self._connected:
            logger.warning("Cannot send message: bridge not connected")
            return
        
        try:
            response = await self._client.post(
                f"{self.typescript_url}/api/notifications",
                json=message,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            
            logger.debug("Message sent to TypeScript service", message_type=message.get("type"))
            
        except Exception as e:
            logger.error("Failed to send message to TypeScript", error=str(e))
            raise
    
    # Utility Methods
    async def ping_typescript_service(self) -> bool:
        """Ping TypeScript service to check availability."""
        try:
            await self._test_connection()
            return True
        except Exception:
            return False
    
    async def get_typescript_health(self) -> Dict[str, Any]:
        """Get health status from TypeScript service."""
        if not self._client or not self._connected:
            return {"healthy": False, "error": "Bridge not connected"}
        
        try:
            response = await self._client.get(f"{self.typescript_url}/api/health")
            response.raise_for_status()
            
            health_data = response.json()
            return {
                "healthy": True,
                "typescript_health": health_data,
                "response_time": response.elapsed.total_seconds()
            }
            
        except Exception as e:
            logger.error("Failed to get TypeScript health", error=str(e))
            return {
                "healthy": False,
                "error": str(e)
            }
    
    async def register_crewai_capabilities(self) -> Dict[str, Any]:
        """Register CrewAI microservice capabilities with TypeScript system."""
        if not self._client or not self._connected:
            return {"success": False, "error": "Bridge not connected"}
        
        try:
            capabilities = {
                "service_name": "crewai-microservice",
                "version": "1.0.0",
                "agents": [
                    {
                        "type": "research",
                        "capabilities": ["deep_research", "comprehensive_research", "pattern_discovery"]
                    },
                    {
                        "type": "analysis", 
                        "capabilities": ["delivery_velocity", "risk_assessment", "team_performance", "pattern_detection"]
                    },
                    {
                        "type": "planning",
                        "capabilities": ["strategic_planning", "sprint_planning", "release_planning", "roadmap_creation"]
                    },
                    {
                        "type": "pattern_mining",
                        "capabilities": ["delivery_patterns", "quality_patterns", "collaboration_patterns", "anomaly_detection"]
                    }
                ],
                "endpoints": {
                    "crew_execute": "/crew/execute",
                    "agent_execute": "/agent/execute", 
                    "research": "/research/execute",
                    "pattern_mining": "/analysis/pattern-mining"
                }
            }
            
            response = await self._client.post(
                f"{self.typescript_url}/api/register-service",
                json=capabilities,
                headers={"Content-Type": "application/json"}
            )
            response.raise_for_status()
            
            result = response.json()
            logger.info("CrewAI capabilities registered with TypeScript system")
            
            return {
                "success": True,
                "registration": result
            }
            
        except Exception as e:
            logger.error("Failed to register CrewAI capabilities", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }


# Bridge utility functions
def create_typescript_compatible_response(crewai_result: Dict[str, Any]) -> Dict[str, Any]:
    """Convert CrewAI response to TypeScript-compatible format."""
    return {
        "source": "crewai",
        "timestamp": datetime.now().isoformat(),
        "data": crewai_result,
        "format_version": "1.0"
    }


def extract_session_context(typescript_context: Dict[str, Any]) -> Dict[str, Any]:
    """Extract relevant context from TypeScript system response."""
    return {
        "user_preferences": typescript_context.get("user", {}),
        "session_history": typescript_context.get("history", []),
        "project_context": typescript_context.get("projects", []),
        "previous_queries": typescript_context.get("queries", [])
    }


# Export bridge components
__all__ = [
    "TypeScriptBridge",
    "create_typescript_compatible_response", 
    "extract_session_context"
]