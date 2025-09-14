"""
Utility functions for CrewAI microservice.
"""

import asyncio
import json
import time
import functools
from datetime import datetime
from typing import Any, Dict, Optional, Callable, Union
from pathlib import Path

import structlog


logger = structlog.get_logger(__name__)


def measure_execution_time(func: Callable) -> Callable:
    """Decorator to measure function execution time."""
    if asyncio.iscoroutinefunction(func):
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                execution_time = time.time() - start_time
                logger.debug(
                    "Function executed",
                    function=func.__name__,
                    execution_time=execution_time
                )
                return result
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(
                    "Function failed",
                    function=func.__name__,
                    execution_time=execution_time,
                    error=str(e)
                )
                raise
        return async_wrapper
    else:
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                logger.debug(
                    "Function executed",
                    function=func.__name__,
                    execution_time=execution_time
                )
                return result
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(
                    "Function failed",
                    function=func.__name__,
                    execution_time=execution_time,
                    error=str(e)
                )
                raise
        return sync_wrapper


def safe_json_loads(data: Union[str, bytes], default: Any = None) -> Any:
    """Safely parse JSON with fallback."""
    try:
        if isinstance(data, bytes):
            data = data.decode('utf-8')
        return json.loads(data)
    except (json.JSONDecodeError, UnicodeDecodeError, TypeError) as e:
        logger.warning("Failed to parse JSON", data=str(data)[:100], error=str(e))
        return default


def safe_json_dumps(data: Any, indent: Optional[int] = None) -> str:
    """Safely serialize to JSON with datetime handling."""
    def json_serializer(obj):
        """JSON serializer for objects not serializable by default json code"""
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif hasattr(obj, '__dict__'):
            return obj.__dict__
        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")
    
    try:
        return json.dumps(data, default=json_serializer, indent=indent)
    except (TypeError, ValueError) as e:
        logger.warning("Failed to serialize JSON", error=str(e))
        return "{}"


def setup_logging(log_level: str = "INFO") -> None:
    """Setup structured logging configuration."""
    structlog.configure(
        processors=[
            structlog.contextmanagers.clear_contextvars,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="ISO"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def validate_project_key(project_key: str) -> bool:
    """Validate project key format."""
    if not project_key:
        return False
    
    # Basic validation: 2-10 uppercase letters/numbers
    import re
    pattern = r'^[A-Z0-9]{2,10}$'
    return bool(re.match(pattern, project_key))


def sanitize_query(query: str, max_length: int = 1000) -> str:
    """Sanitize user query for safe processing."""
    if not query:
        return ""
    
    # Remove potentially harmful content
    import re
    
    # Remove HTML tags
    query = re.sub(r'<[^>]+>', '', query)
    
    # Remove SQL injection patterns (basic)
    dangerous_patterns = [
        r';\s*(drop|delete|update|insert|alter)\s+',
        r'union\s+select',
        r'--\s*',
        r'/\*.*?\*/',
    ]
    
    for pattern in dangerous_patterns:
        query = re.sub(pattern, '', query, flags=re.IGNORECASE)
    
    # Limit length
    if len(query) > max_length:
        query = query[:max_length] + "..."
    
    return query.strip()


def format_duration(seconds: float) -> str:
    """Format duration in human readable format."""
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.0f}s"
    else:
        hours = int(seconds // 3600)
        remaining_minutes = int((seconds % 3600) // 60)
        return f"{hours}h {remaining_minutes}m"


def calculate_confidence_score(
    data_points: int,
    quality_score: float = 1.0,
    completeness: float = 1.0,
    recency: float = 1.0
) -> float:
    """Calculate confidence score based on multiple factors."""
    # Base confidence from data points (logarithmic scaling)
    import math
    
    if data_points <= 0:
        return 0.0
    
    # Logarithmic scaling for data points (diminishing returns)
    data_confidence = min(1.0, math.log10(data_points + 1) / 2.0)
    
    # Combine all factors with weights
    weights = {
        'data': 0.4,
        'quality': 0.3,
        'completeness': 0.2,
        'recency': 0.1
    }
    
    confidence = (
        weights['data'] * data_confidence +
        weights['quality'] * quality_score +
        weights['completeness'] * completeness +
        weights['recency'] * recency
    )
    
    return min(1.0, max(0.0, confidence))


def chunk_list(lst: list, chunk_size: int) -> list:
    """Split list into chunks of specified size."""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def merge_dicts(*dicts: dict) -> dict:
    """Merge multiple dictionaries, with later ones taking precedence."""
    result = {}
    for d in dicts:
        if d:
            result.update(d)
    return result


def get_nested_value(data: dict, path: str, default: Any = None) -> Any:
    """Get nested value from dictionary using dot notation."""
    keys = path.split('.')
    current = data
    
    try:
        for key in keys:
            if isinstance(current, dict):
                current = current[key]
            else:
                return default
        return current
    except (KeyError, TypeError):
        return default


def set_nested_value(data: dict, path: str, value: Any) -> None:
    """Set nested value in dictionary using dot notation."""
    keys = path.split('.')
    current = data
    
    for key in keys[:-1]:
        if key not in current:
            current[key] = {}
        current = current[key]
    
    current[keys[-1]] = value


def retry_with_backoff(
    max_retries: int = 3,
    backoff_factor: float = 1.0,
    exceptions: tuple = (Exception,)
):
    """Decorator for retrying functions with exponential backoff."""
    def decorator(func: Callable) -> Callable:
        if asyncio.iscoroutinefunction(func):
            @functools.wraps(func)
            async def async_wrapper(*args, **kwargs):
                last_exception = None
                
                for attempt in range(max_retries + 1):
                    try:
                        return await func(*args, **kwargs)
                    except exceptions as e:
                        last_exception = e
                        if attempt == max_retries:
                            break
                        
                        delay = backoff_factor * (2 ** attempt)
                        logger.warning(
                            "Function failed, retrying",
                            function=func.__name__,
                            attempt=attempt + 1,
                            delay=delay,
                            error=str(e)
                        )
                        await asyncio.sleep(delay)
                
                raise last_exception
            return async_wrapper
        else:
            @functools.wraps(func)
            def sync_wrapper(*args, **kwargs):
                last_exception = None
                
                for attempt in range(max_retries + 1):
                    try:
                        return func(*args, **kwargs)
                    except exceptions as e:
                        last_exception = e
                        if attempt == max_retries:
                            break
                        
                        delay = backoff_factor * (2 ** attempt)
                        logger.warning(
                            "Function failed, retrying",
                            function=func.__name__,
                            attempt=attempt + 1,
                            delay=delay,
                            error=str(e)
                        )
                        time.sleep(delay)
                
                raise last_exception
            return sync_wrapper
    return decorator


class AsyncCache:
    """Simple async cache with TTL support."""
    
    def __init__(self, default_ttl: int = 3600):
        self._cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if key not in self._cache:
            return None
        
        entry = self._cache[key]
        if datetime.now().timestamp() > entry['expires']:
            del self._cache[key]
            return None
        
        return entry['value']
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set value in cache."""
        ttl = ttl or self.default_ttl
        self._cache[key] = {
            'value': value,
            'expires': datetime.now().timestamp() + ttl
        }
    
    async def delete(self, key: str) -> None:
        """Delete key from cache."""
        self._cache.pop(key, None)
    
    async def clear(self) -> None:
        """Clear entire cache."""
        self._cache.clear()
    
    def size(self) -> int:
        """Get cache size."""
        return len(self._cache)


def parse_time_window(time_window: str) -> int:
    """Parse time window string to days."""
    if not time_window:
        return 90  # Default
    
    time_window = time_window.lower().strip()
    
    if time_window.endswith('d'):
        return int(time_window[:-1])
    elif time_window.endswith('w'):
        return int(time_window[:-1]) * 7
    elif time_window.endswith('m'):
        return int(time_window[:-1]) * 30
    elif time_window.endswith('y'):
        return int(time_window[:-1]) * 365
    else:
        # Assume days if no unit
        try:
            return int(time_window)
        except ValueError:
            return 90


def generate_task_id(session_id: str, timestamp: Optional[datetime] = None) -> str:
    """Generate unique task ID."""
    if timestamp is None:
        timestamp = datetime.now()
    
    # Use timestamp and session ID for uniqueness
    timestamp_str = str(int(timestamp.timestamp() * 1000))
    return f"{session_id}_{timestamp_str}"


def extract_keywords(text: str, max_keywords: int = 10) -> list:
    """Extract keywords from text using simple heuristics."""
    import re
    from collections import Counter
    
    if not text:
        return []
    
    # Convert to lowercase and remove special characters
    text = re.sub(r'[^\w\s]', ' ', text.lower())
    
    # Split into words
    words = text.split()
    
    # Filter out common stop words and short words
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these',
        'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him',
        'her', 'us', 'them'
    }
    
    filtered_words = [
        word for word in words 
        if word not in stop_words and len(word) > 2
    ]
    
    # Count word frequencies
    word_counts = Counter(filtered_words)
    
    # Return most common words
    return [word for word, count in word_counts.most_common(max_keywords)]


def validate_environment_config() -> Dict[str, Any]:
    """Validate environment configuration."""
    import os
    
    validation_results = {
        "valid": True,
        "errors": [],
        "warnings": [],
        "missing_optional": []
    }
    
    # Required environment variables
    required_vars = [
        "NEO4J_URI",
        "NEO4J_PASSWORD"
    ]

    # Optional environment variables
    optional_vars = [
        "CLAUDE_SDK_WORKING_DIR",
        "REDIS_URL",
        "TYPESCRIPT_SERVICE_URL"
    ]
    
    # Check required variables
    for var in required_vars:
        if not os.getenv(var):
            validation_results["errors"].append(f"Required environment variable {var} is not set")
            validation_results["valid"] = False
    
    # Check optional variables
    for var in optional_vars:
        if not os.getenv(var):
            validation_results["missing_optional"].append(var)
    
    # Validate specific formats
    neo4j_uri = os.getenv("NEO4J_URI", "")
    if neo4j_uri and not neo4j_uri.startswith(("neo4j://", "neo4j+s://", "bolt://", "bolt+s://")):
        validation_results["warnings"].append("NEO4J_URI should start with neo4j://, neo4j+s://, bolt://, or bolt+s://")
    
    return validation_results


# Async context manager for resource cleanup
class AsyncResourceManager:
    """Context manager for async resources with cleanup."""
    
    def __init__(self, resource_factory: Callable, cleanup_func: Callable):
        self.resource_factory = resource_factory
        self.cleanup_func = cleanup_func
        self.resource = None
    
    async def __aenter__(self):
        self.resource = await self.resource_factory()
        return self.resource
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.resource and self.cleanup_func:
            try:
                await self.cleanup_func(self.resource)
            except Exception as e:
                logger.error("Error during resource cleanup", error=str(e))


# Export utility functions
__all__ = [
    "measure_execution_time",
    "safe_json_loads",
    "safe_json_dumps", 
    "setup_logging",
    "validate_project_key",
    "sanitize_query",
    "format_duration",
    "calculate_confidence_score",
    "chunk_list",
    "merge_dicts",
    "get_nested_value",
    "set_nested_value",
    "retry_with_backoff",
    "AsyncCache",
    "parse_time_window",
    "generate_task_id",
    "extract_keywords",
    "validate_environment_config",
    "AsyncResourceManager"
]