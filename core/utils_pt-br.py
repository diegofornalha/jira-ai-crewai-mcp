"""
Utility functions for the JIRA AI CrewAI MCP system
"""

import functools
import time
from typing import Any, Callable
import structlog

# Logger
log = structlog.get_logger(__name__)


def cache(ttl: int = 300):
    """
    Simple cache decorator with TTL (time to live)

    Args:
        ttl: Time to live in seconds (default 5 minutes)
    """
    def decorator(func: Callable) -> Callable:
        cache_data = {}
        cache_time = {}

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # criar cache key de argumentos
            cache_key = str(args) + str(kwargs)

            # verificar se cached e não expired
            if cache_key in cache_data:
                if time.time() - cache_time[cache_key] < ttl:
                    log.debug(f"Cache hit for {func.__name__}")
                    return cache_data[cache_key]

            # Call função e cache resultado
            result = func(*args, **kwargs)
            cache_data[cache_key] = result
            cache_time[cache_key] = time.time()

            log.debug(f"Cache miss for {func.__name__}, caching result")
            return result

        # adicionar cache limpar método
        def clear_cache():
            cache_data.clear()
            cache_time.clear()
            log.info(f"Cache cleared for {func.__name__}")

        wrapper.clear_cache = clear_cache
        return wrapper

    return decorator


def retry(max_attempts: int = 3, delay: float = 1.0):
    """
    Retry decorator for handling transient failures

    Args:
        max_attempts: Maximum number of retry attempts
        delay: Delay between retries in seconds
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        log.warning(
                            f"Attempt {attempt + 1} failed for {func.__name__}: {e}. "
                            f"Retrying in {delay} seconds..."
                        )
                        time.sleep(delay)
                    else:
                        log.error(f"All attempts failed for {func.__name__}: {e}")

            raise last_exception

        return wrapper

    return decorator


def format_jira_date(date_str: str) -> str:
    """Format JIRA date string for display"""
    if not date_str:
        return ""

    # JIRA dates are typically in ISO format
    try:
        from datetime import datetime
        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        return dt.strftime("%Y-%m-%d %H:%M")
    except:
        return date_str


def sanitize_jql(query: str) -> str:
    """Sanitize JQL query to prevent injection"""
    # Basic sanitização - escape special characters
    sanitized = query.replace('"', '\\"')
    sanitized = sanitized.replace("'", "\\'")
    return sanitized


def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to specified length with ellipsis"""
    if not text:
        return ""

    if len(text) <= max_length:
        return text

    return text[:max_length - 3] + "..."


def calculate_velocity(completed_points: int, committed_points: int) -> float:
    """Calculate sprint velocity percentage"""
    if committed_points == 0:
        return 0.0

    return (completed_points / committed_points) * 100


def estimate_completion(current_velocity: float, remaining_days: int) -> float:
    """Estimate completion probability based on velocity"""
    if remaining_days <= 0:
        return current_velocity / 100

    # simples linear projection
    daily_required = (100 - current_velocity) / remaining_days

    if daily_required > 20:  # More than 20% per day is unlikely
        return 0.3
    elif daily_required > 10:
        return 0.6
    else:
        return 0.85


class JiraCache:
    """Simple cache for JIRA operations"""

    def __init__(self, ttl: int = 300):
        self.ttl = ttl
        self._cache = {}
        self._timestamps = {}

    def get(self, key: str) -> Any:
        """Get item from cache"""
        if key in self._cache:
            if time.time() - self._timestamps.get(key, 0) < self.ttl:
                return self._cache[key]
        return None

    def set(self, key: str, value: Any):
        """Set item in cache"""
        self._cache[key] = value
        self._timestamps[key] = time.time()

    def clear(self):
        """Clear cache"""
        self._cache.clear()
        self._timestamps.clear()


# adicionar JiraCache para cache função namespace for compatibilidade
cache.JiraCache = JiraCache


# exportar todos utilities
__all__ = [
    'cache',
    'retry',
    'log',
    'format_jira_date',
    'sanitize_jql',
    'truncate_text',
    'calculate_velocity',
    'estimate_completion',
    'JiraCache'
]