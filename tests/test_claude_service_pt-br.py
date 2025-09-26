"""
Tests for Claude Service with MCP Neo4j - 100% coverage
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch, MagicMock
import json
from claude_code_sdk.types import AssistantMessage, TextBlock

from core.claude_service import ClaudeService
from config import Settings


class TestClaudeService:
    """Complete test coverage for Claude service with MCP Neo4j"""

    @pytest.fixture
    def settings(self):
        """Mock settings with MCP configuration"""
        settings = Mock(spec=Settings)
        settings.claude_sdk_working_dir = "."
        settings.claude_sdk_permission_mode = "bypassPermissions"
        settings.claude_sdk_verbose = 1
        settings.claude_sdk_streaming = True
        settings.claude_sdk_allowed_tools = ["Read", "Write", "Edit"]
        settings.mcp_neo4j_enabled = True
        settings.data_dir = Mock(return_value="/tmp/data")
        settings.get_mcp_tools = Mock(return_value=[
            "mcp__neo4j-memory__search_memories",
            "mcp__neo4j-memory__create_memory",
            "mcp__neo4j-memory__get_context_for_task",
            "mcp__neo4j-memory__learn_from_result",
            "mcp__neo4j-memory__suggest_best_approach"
        ])
        return settings

    @pytest.fixture
    def claude_service(self, settings):
        """Create ClaudeService with mocked dependencies"""
        with patch('core.claude_service.query') as mock_query:
            service = ClaudeService(settings)
            service.mock_query = mock_query
            return service

    @pytest.mark.asyncio
    async def test_query_with_memory(self, claude_service):
        """Test querying with MCP Neo4j memory context"""
        # Mock query resposta
        mock_msg = Mock(spec=AssistantMessage)
        mock_block = Mock(spec=TextBlock)
        mock_block.text = "Response with context from Neo4j memory"
        mock_msg.content = [mock_block]

        async def query_generator(*args, **kwargs):
            yield mock_msg

        with patch('core.claude_service.query', query_generator):
            result = await claude_service.query_with_memory(
                "Test query",
                save_to_memory=True
            )

            # verificar
            assert "Response with context" in result
            assert "Neo4j memory" in result

    @pytest.mark.asyncio
    async def test_save_to_memory(self, claude_service):
        """Test saving learning to Neo4j memory"""
        # Mock query for saving
        async def query_generator(*args, **kwargs):
            mock_msg = Mock(spec=AssistantMessage)
            mock_block = Mock(spec=TextBlock)
            mock_block.text = "Saved to memory"
            mock_msg.content = [mock_block]
            yield mock_msg

        with patch('core.claude_service.query', query_generator):
            await claude_service.save_to_memory(
                task="Test task",
                result="Test result",
                success=True
            )

            # No exception means sucesso

    @pytest.mark.asyncio
    async def test_suggest_approach(self, claude_service):
        """Test getting approach suggestions from memory"""
        # Mock suggestion resposta
        mock_msg = Mock(spec=AssistantMessage)
        mock_block = Mock(spec=TextBlock)
        mock_block.text = json.dumps({
            "suggestion": "Use pattern X",
            "confidence": 0.85,
            "similar_cases": ["Case A", "Case B"]
        })
        mock_msg.content = [mock_block]

        async def query_generator(*args, **kwargs):
            yield mock_msg

        with patch('core.claude_service.query', query_generator):
            result = await claude_service.suggest_approach("Complex task")

            # verificar
            assert result["suggestion"] == "Use pattern X"
            assert result["confidence"] == 0.85
            assert len(result["similar_cases"]) == 2

    @pytest.mark.asyncio
    async def test_analyze_jira_issue(self, claude_service):
        """Test JIRA issue analysis with memory context"""
        # Mock analysis resposta
        mock_msg = Mock(spec=AssistantMessage)
        mock_block = Mock(spec=TextBlock)
        mock_block.text = json.dumps({
            "risk_assessment": "Medium risk",
            "time_estimation": "3 days",
            "dependencies": ["AUTH-1", "DB-2"],
            "recommendations": ["Review auth module", "Add tests"]
        })
        mock_msg.content = [mock_block]

        async def query_generator(*args, **kwargs):
            yield mock_msg

        with patch('core.claude_service.query', query_generator):
            issue_data = {
                "key": "TEST-1",
                "summary": "Authentication bug",
                "description": "Users cannot login",
                "status": "Open",
                "priority": "High"
            }

            result = await claude_service.analyze_jira_issue(issue_data)

            # verificar
            assert result["risk_assessment"] == "Medium risk"
            assert result["time_estimation"] == "3 days"
            assert len(result["dependencies"]) == 2
            assert len(result["recommendations"]) == 2

    @pytest.mark.asyncio
    async def test_create_memory_graph(self, claude_service):
        """Test creating knowledge graph in Neo4j memory"""
        # Mock query for criar e conectar
        async def query_generator(*args, **kwargs):
            mock_msg = Mock(spec=AssistantMessage)
            mock_block = Mock(spec=TextBlock)
            mock_block.text = "Memory created"
            mock_msg.content = [mock_block]
            yield mock_msg

        with patch('core.claude_service.query', query_generator):
            entities = [
                {"name": "Entity1", "type": "Issue", "project": "TEST"},
                {"name": "Entity2", "type": "Epic", "project": "TEST"},
                {"name": "Entity3", "type": "Story", "epic": "Entity2"}
            ]

            result = await claude_service.create_memory_graph(entities)

            # verificar
            assert result is True

    @pytest.mark.asyncio
    async def test_search_memories(self, claude_service):
        """Test searching memories in Neo4j"""
        # Mock buscar resposta
        mock_msg = Mock(spec=AssistantMessage)
        mock_block = Mock(spec=TextBlock)
        mock_block.text = json.dumps([
            {"id": "1", "name": "Memory 1", "type": "Learning"},
            {"id": "2", "name": "Memory 2", "type": "Pattern"}
        ])
        mock_msg.content = [mock_block]

        async def query_generator(*args, **kwargs):
            yield mock_msg

        with patch('core.claude_service.query', query_generator):
            results = await claude_service.search_memories(
                "authentication issues",
                label="Learning"
            )

            # verificar
            assert len(results) == 2
            assert results[0]["name"] == "Memory 1"
            assert results[1]["type"] == "Pattern"

    @pytest.mark.asyncio
    async def test_stream_query(self, claude_service):
        """Test streaming query responses"""
        # Mock streaming resposta
        messages = ["Part 1", "Part 2", "Part 3"]

        async def query_generator(*args, **kwargs):
            for msg_text in messages:
                mock_msg = Mock(spec=AssistantMessage)
                mock_block = Mock(spec=TextBlock)
                mock_block.text = msg_text
                mock_msg.content = [mock_block]
                yield mock_msg

        with patch('core.claude_service.query', query_generator):
            collected = []
            async for chunk in claude_service.stream_query("Stream test"):
                collected.append(chunk)

            # verificar
            assert len(collected) == 3
            assert collected == messages

    @pytest.mark.asyncio
    async def test_health_check(self, claude_service):
        """Test Claude service health check"""
        # Mock health verificar resposta
        mock_msg = Mock(spec=AssistantMessage)
        mock_block = Mock(spec=TextBlock)
        mock_block.text = "OK - Neo4j memory tools accessible"
        mock_msg.content = [mock_block]

        async def query_generator(*args, **kwargs):
            yield mock_msg

        with patch('core.claude_service.query', query_generator):
            health = await claude_service.health_check()

            # verificar
            assert health["status"] == "healthy"
            assert health["has_memory"] is True
            assert "OK" in health["response"]

    def test_create_options(self, claude_service):
        """Test Claude options creation with MCP tools"""
        options = claude_service.options

        # verificar opções
        assert options.cwd == claude_service.settings.claude_sdk_working_dir
        assert options.permission_mode == "bypassPermissions"
        assert options.verbose_level == 1
        assert options.streaming is True

        # verificar MCP tools are included
        all_tools = options.allowed_tools
        assert "mcp__neo4j-memory__search_memories" in all_tools
        assert "mcp__neo4j-memory__create_memory" in all_tools
        assert "Read" in all_tools  # Standard tool

    def test_are_related(self, claude_service):
        """Test entity relationship detection"""
        entity1 = {"name": "Issue1", "project": "TEST", "type": "Bug"}
        entity2 = {"name": "Issue2", "project": "TEST", "type": "Story"}
        entity3 = {"name": "Issue3", "project": "PROD", "type": "Bug"}

        # Same projeto - related
        assert claude_service._are_related(entity1, entity2) is True

        # Different projeto but same type - related
        assert claude_service._are_related(entity1, entity3) is True

        # No common properties
        entity4 = {"name": "Issue4", "epic": "Epic1"}
        entity5 = {"name": "Issue5", "sprint": "Sprint1"}
        assert claude_service._are_related(entity4, entity5) is False

    @pytest.mark.asyncio
    async def test_error_handling_query(self, claude_service):
        """Test error handling in query with memory"""
        async def error_generator(*args, **kwargs):
            raise Exception("Claude API error")

        with patch('core.claude_service.query', error_generator):
            with pytest.raises(Exception) as exc_info:
                await claude_service.query_with_memory("Test query")

            assert "Claude API error" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_error_handling_save(self, claude_service):
        """Test error handling in save to memory"""
        async def error_generator(*args, **kwargs):
            raise Exception("Neo4j save failed")

        with patch('core.claude_service.query', error_generator):
            # Should não raise, just log erro
            await claude_service.save_to_memory(
                "Test task",
                "Test result",
                success=False
            )

    @pytest.mark.asyncio
    async def test_json_decode_fallback(self, claude_service):
        """Test JSON decode fallback for non-JSON responses"""
        # Mock non-JSON resposta
        mock_msg = Mock(spec=AssistantMessage)
        mock_block = Mock(spec=TextBlock)
        mock_block.text = "Plain text response, not JSON"
        mock_msg.content = [mock_block]

        async def query_generator(*args, **kwargs):
            yield mock_msg

        with patch('core.claude_service.query', query_generator):
            result = await claude_service.suggest_approach("Test task")

            # Should retorna as dict com suggestion key
            assert "suggestion" in result
            assert "Plain text response" in result["suggestion"]

    @pytest.mark.asyncio
    async def test_empty_search_results(self, claude_service):
        """Test handling empty search results"""
        # Mock empty results
        mock_msg = Mock(spec=AssistantMessage)
        mock_block = Mock(spec=TextBlock)
        mock_block.text = "No results found"
        mock_msg.content = [mock_block]

        async def query_generator(*args, **kwargs):
            yield mock_msg

        with patch('core.claude_service.query', query_generator):
            results = await claude_service.search_memories("nonexistent")

            # Should retorna empty lista
            assert results == []

    @pytest.mark.asyncio
    async def test_multiple_content_blocks(self, claude_service):
        """Test handling multiple content blocks in response"""
        # Mock multiple blocks
        mock_msg = Mock(spec=AssistantMessage)
        blocks = [
            Mock(spec=TextBlock, text="Part 1"),
            Mock(spec=TextBlock, text="Part 2"),
            Mock(spec=TextBlock, text="Part 3")
        ]
        for block in blocks:
            block.text = block.text
        mock_msg.content = blocks

        async def query_generator(*args, **kwargs):
            yield mock_msg

        with patch('core.claude_service.query', query_generator):
            result = await claude_service.query_with_memory(
                "Test query",
                save_to_memory=False
            )

            # Should concatenate todos blocks
            assert "Part 1" in result
            assert "Part 2" in result
            assert "Part 3" in result

    @pytest.mark.asyncio
    async def test_mcp_tools_integration(self, claude_service):
        """Test MCP tools are properly configured"""
        # verificar MCP tools in opções
        tools = claude_service.settings.get_mcp_tools()

        assert len(tools) == 5
        assert all(tool.startswith("mcp__neo4j-memory__") for tool in tools)

        # verificar they're added para Claude opções
        all_tools = claude_service.options.allowed_tools
        for tool in tools:
            assert tool in all_tools


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=core.claude_service"])