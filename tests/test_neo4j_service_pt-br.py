"""
Tests for Neo4j Service - 100% coverage
"""

import pytest
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime
import json

from core.neo4j_service import Neo4jService
from config import Settings


class TestNeo4jService:
    """Complete test coverage for Neo4j service"""

    @pytest.fixture
    def settings(self):
        """Mock settings"""
        settings = Mock(spec=Settings)
        settings.neo4j_uri = "neo4j://localhost:7687"
        settings.neo4j_user = "neo4j"
        settings.neo4j_password = "password"
        settings.neo4j_database = "neo4j"
        settings.mcp_neo4j_enabled = True
        return settings

    @pytest.fixture
    def neo4j_service(self, settings):
        """Create Neo4jService with mocked driver"""
        with patch('neo4j.GraphDatabase.driver') as mock_driver:
            mock_driver_instance = Mock()
            mock_driver.return_value = mock_driver_instance

            service = Neo4jService(settings)
            service.driver = mock_driver_instance

            return service

    @pytest.mark.asyncio
    async def test_create_node(self, neo4j_service):
        """Test node creation"""
        # Mock session e transaction
        mock_session = Mock()
        mock_tx = Mock()

        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.execute_write = Mock(return_value={
            "id": "node_123",
            "labels": ["TestLabel"],
            "properties": {"name": "Test Node"}
        })

        # criar node
        result = await neo4j_service.create_node(
            label="TestLabel",
            properties={"name": "Test Node", "created": "2024-01-13"}
        )

        # verificar
        assert result["id"] == "node_123"
        assert "TestLabel" in result["labels"]
        mock_session.execute_write.assert_called_once()

    @pytest.mark.asyncio
    async def test_execute_query(self, neo4j_service):
        """Test query execution"""
        # Mock session
        mock_session = Mock()
        mock_result = Mock()
        mock_result.data = Mock(return_value=[
            {"count": 100, "label": "Issue"},
            {"count": 50, "label": "Epic"}
        ])

        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.run = Mock(return_value=mock_result)

        # Execute query
        result = await neo4j_service.execute_query(
            "MATCH (n) RETURN count(n) as count, labels(n)[0] as label",
            parameters={}
        )

        # verificar
        assert len(result) == 2
        assert result[0]["count"] == 100
        mock_session.run.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_relationship(self, neo4j_service):
        """Test relationship creation"""
        mock_session = Mock()
        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.execute_write = Mock(return_value={
            "created": True,
            "type": "RELATES_TO"
        })

        # criar relationship
        result = await neo4j_service.create_relationship(
            from_id="node_1",
            to_id="node_2",
            relationship_type="RELATES_TO",
            properties={"weight": 0.8}
        )

        # verificar
        assert result["created"] is True
        assert result["type"] == "RELATES_TO"
        mock_session.execute_write.assert_called_once()

    @pytest.mark.asyncio
    async def test_update_node(self, neo4j_service):
        """Test node update"""
        mock_session = Mock()
        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.execute_write = Mock(return_value={
            "updated": True,
            "properties": {"name": "Updated Node", "modified": "2024-01-13"}
        })

        # atualizar node
        result = await neo4j_service.update_node(
            node_id="node_123",
            properties={"name": "Updated Node", "modified": "2024-01-13"}
        )

        # verificar
        assert result["updated"] is True
        assert result["properties"]["name"] == "Updated Node"

    @pytest.mark.asyncio
    async def test_delete_node(self, neo4j_service):
        """Test node deletion"""
        mock_session = Mock()
        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.execute_write = Mock(return_value={"deleted": True})

        # excluir node
        result = await neo4j_service.delete_node("node_123")

        # verificar
        assert result["deleted"] is True
        mock_session.execute_write.assert_called_once()

    @pytest.mark.asyncio
    async def test_search_nodes(self, neo4j_service):
        """Test node search"""
        mock_session = Mock()
        mock_result = Mock()
        mock_result.data = Mock(return_value=[
            {"node": {"id": "1", "name": "Node 1", "type": "Issue"}},
            {"node": {"id": "2", "name": "Node 2", "type": "Epic"}}
        ])

        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.run = Mock(return_value=mock_result)

        # buscar nodes
        results = await neo4j_service.search(
            label="Issue",
            properties={"status": "Open"},
            limit=10
        )

        # verificar
        assert len(results) == 2
        assert results[0]["node"]["id"] == "1"

    @pytest.mark.asyncio
    async def test_get_node_by_id(self, neo4j_service):
        """Test getting node by ID"""
        mock_session = Mock()
        mock_result = Mock()
        mock_result.single = Mock(return_value={
            "node": {"id": "node_123", "name": "Test Node"}
        })

        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.run = Mock(return_value=mock_result)

        # Get node
        node = await neo4j_service.get_node_by_id("node_123")

        # verificar
        assert node["node"]["id"] == "node_123"
        mock_session.run.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_relationships(self, neo4j_service):
        """Test getting relationships"""
        mock_session = Mock()
        mock_result = Mock()
        mock_result.data = Mock(return_value=[
            {"rel": {"type": "BLOCKS", "properties": {"severity": "high"}}},
            {"rel": {"type": "DEPENDS_ON", "properties": {}}}
        ])

        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.run = Mock(return_value=mock_result)

        # Get relationships
        relationships = await neo4j_service.get_relationships(
            node_id="node_123",
            direction="OUTGOING"
        )

        # verificar
        assert len(relationships) == 2
        assert relationships[0]["rel"]["type"] == "BLOCKS"

    @pytest.mark.asyncio
    async def test_batch_create_nodes(self, neo4j_service):
        """Test batch node creation"""
        mock_session = Mock()
        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.execute_write = Mock(return_value=[
            {"id": "node_1"},
            {"id": "node_2"},
            {"id": "node_3"}
        ])

        # Batch criar
        nodes_data = [
            {"label": "Issue", "properties": {"name": "Issue 1"}},
            {"label": "Issue", "properties": {"name": "Issue 2"}},
            {"label": "Issue", "properties": {"name": "Issue 3"}}
        ]

        results = await neo4j_service.batch_create_nodes(nodes_data)

        # verificar
        assert len(results) == 3
        assert results[0]["id"] == "node_1"

    @pytest.mark.asyncio
    async def test_cypher_query_builder(self, neo4j_service):
        """Test Cypher query builder"""
        # teste MATCH query
        query = neo4j_service.build_match_query(
            label="Issue",
            properties={"status": "Open"},
            return_fields=["n.id", "n.name"]
        )

        assert "MATCH (n:Issue" in query
        assert "status: $status" in query
        assert "RETURN n.id, n.name" in query

        # teste criar query
        query = neo4j_service.build_create_query(
            label="Issue",
            properties={"name": "New Issue"}
        )

        assert "CREATE (n:Issue" in query
        assert "name: $name" in query

    @pytest.mark.asyncio
    async def test_index_management(self, neo4j_service):
        """Test index creation and management"""
        mock_session = Mock()
        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.run = Mock()

        # criar index
        await neo4j_service.create_index(
            label="Issue",
            property_key="key",
            index_name="issue_key_index"
        )

        # verificar index creation query was executar
        mock_session.run.assert_called()
        call_args = mock_session.run.call_args[0][0]
        assert "CREATE INDEX" in call_args or "CREATE CONSTRAINT" in call_args

    @pytest.mark.asyncio
    async def test_constraint_management(self, neo4j_service):
        """Test constraint creation"""
        mock_session = Mock()
        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.run = Mock()

        # criar uniqueness constraint
        await neo4j_service.create_constraint(
            label="Issue",
            property_key="key",
            constraint_type="UNIQUE"
        )

        # verificar
        mock_session.run.assert_called()
        call_args = mock_session.run.call_args[0][0]
        assert "CREATE CONSTRAINT" in call_args

    @pytest.mark.asyncio
    async def test_graph_algorithms(self, neo4j_service):
        """Test graph algorithm execution"""
        mock_session = Mock()
        mock_result = Mock()
        mock_result.data = Mock(return_value=[
            {"nodeId": "1", "score": 0.95},
            {"nodeId": "2", "score": 0.82}
        ])

        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.run = Mock(return_value=mock_result)

        # executar PageRank
        results = await neo4j_service.run_algorithm(
            algorithm="pagerank",
            parameters={"iterations": 20, "dampingFactor": 0.85}
        )

        # verificar
        assert len(results) == 2
        assert results[0]["score"] == 0.95

    @pytest.mark.asyncio
    async def test_transaction_handling(self, neo4j_service):
        """Test transaction commit and rollback"""
        mock_session = Mock()
        mock_tx = Mock()

        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.begin_transaction = Mock(return_value=mock_tx)

        # teste successful transaction
        async def success_operation(tx):
            tx.run("CREATE (n:Test)")
            return {"created": True}

        result = await neo4j_service.execute_transaction(success_operation)
        assert result["created"] is True

        # teste failed transaction com rollback
        async def failed_operation(tx):
            tx.run("CREATE (n:Test)")
            raise Exception("Operation failed")

        with pytest.raises(Exception):
            await neo4j_service.execute_transaction(failed_operation)

    @pytest.mark.asyncio
    async def test_connection_pool(self, neo4j_service):
        """Test connection pool management"""
        # verificar pool Configuração
        assert neo4j_service.driver is not None

        # teste pool stats
        stats = neo4j_service.get_pool_stats()
        assert "connections" in stats or stats == {}

    @pytest.mark.asyncio
    async def test_error_handling(self, neo4j_service):
        """Test error handling"""
        mock_session = Mock()
        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.run = Mock(side_effect=Exception("Neo4j error"))

        # Should handle e re-raise
        with pytest.raises(Exception) as exc_info:
            await neo4j_service.execute_query("INVALID QUERY")

        assert "Neo4j error" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_backup_and_restore(self, neo4j_service):
        """Test backup and restore operations"""
        mock_session = Mock()
        mock_result = Mock()
        mock_result.data = Mock(return_value=[
            {"node": {"id": "1", "data": "test"}}
        ])

        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.run = Mock(return_value=mock_result)

        # exportar data
        backup_data = await neo4j_service.export_subgraph(
            label="Issue",
            limit=100
        )

        # verificar
        assert len(backup_data) == 1
        assert backup_data[0]["node"]["id"] == "1"

    @pytest.mark.asyncio
    async def test_health_check(self, neo4j_service):
        """Test Neo4j health check"""
        mock_session = Mock()
        mock_result = Mock()
        mock_result.single = Mock(return_value={"version": "5.0.0"})

        neo4j_service.driver.session = Mock(return_value=mock_session)
        mock_session.run = Mock(return_value=mock_result)

        # verificar health
        health = await neo4j_service.health_check()

        # verificar
        assert health["status"] == "healthy"
        assert "version" in health

    def test_close_connection(self, neo4j_service):
        """Test closing Neo4j connection"""
        mock_driver = Mock()
        neo4j_service.driver = mock_driver

        # fechar connection
        neo4j_service.close()

        # verificar
        mock_driver.close.assert_called_once()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=core.neo4j_service"])