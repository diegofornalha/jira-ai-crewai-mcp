"""
Pytest configuration and shared fixtures for CrewAI service tests.
"""

import pytest
import asyncio
from typing import AsyncGenerator
from unittest.mock import AsyncMock, Mock
import os
import sys

# Add the source directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from crewai_service.config import Settings
from crewai_service.neo4j_adapter import Neo4jAdapter


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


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
    """Mock Neo4j driver for testing."""
    driver = AsyncMock()
    session = AsyncMock()
    
    # Configure session mock
    session.run = AsyncMock()
    session.close = AsyncMock()
    
    # Configure driver mock
    driver.session.return_value.__aenter__ = AsyncMock(return_value=session)
    driver.session.return_value.__aexit__ = AsyncMock(return_value=None)
    driver.close = AsyncMock()
    
    return driver


@pytest.fixture
async def neo4j_adapter(mock_neo4j_driver, mock_settings) -> AsyncGenerator[Neo4jAdapter, None]:
    """Create Neo4j adapter for testing."""
    adapter = Neo4jAdapter(mock_settings)
    adapter._driver = mock_neo4j_driver
    
    yield adapter
    
    # Cleanup
    if hasattr(adapter, 'close'):
        await adapter.close()


# Pytest configuration
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", 
        "asyncio: mark test as async"
    )
    config.addinivalue_line(
        "markers",
        "integration: mark test as integration test"
    )
    config.addinivalue_line(
        "markers", 
        "slow: mark test as slow running"
    )


def pytest_collection_modifyitems(config, items):
    """Automatically mark async tests."""
    for item in items:
        if asyncio.iscoroutinefunction(item.function):
            item.add_marker(pytest.mark.asyncio)