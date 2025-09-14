"""
Neo4j Service with MCP integration
Uses our MCP Neo4j for memory and GraphRAG
"""

import asyncio
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import json

from neo4j import AsyncGraphDatabase, AsyncDriver
import structlog

from config import Settings

logger = structlog.get_logger(__name__)


class Neo4jService:
    """Neo4j service using MCP for memory management"""

    def __init__(self, driver: AsyncDriver, settings: Settings):
        self.driver = driver
        self.settings = settings

    @classmethod
    async def create(cls, settings: Settings) -> 'Neo4jService':
        """Create Neo4j service instance"""
        try:
            driver = AsyncGraphDatabase.driver(
                settings.neo4j_uri,
                auth=(settings.neo4j_user, settings.neo4j_password),
                database=settings.neo4j_database
            )

            # Verify connection
            async with driver.session() as session:
                result = await session.run("RETURN 1 as test")
                await result.single()

            logger.info("Neo4j connection established")
            return cls(driver, settings)

        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise

    async def close(self):
        """Close Neo4j connection"""
        if self.driver:
            await self.driver.close()

    async def execute_cypher(self, query: str, parameters: Optional[Dict] = None) -> List[Dict]:
        """Execute Cypher query"""
        try:
            async with self.driver.session() as session:
                result = await session.run(query, parameters or {})
                records = await result.data()
                return records

        except Exception as e:
            logger.error(f"Cypher execution failed: {e}")
            raise

    async def create_jira_node(self, issue_data: Dict[str, Any]) -> bool:
        """Create JIRA issue node in Neo4j"""
        try:
            query = """
            MERGE (i:Issue {key: $key})
            SET i += $properties
            SET i.updated_at = datetime()
            RETURN i
            """

            properties = {
                "key": issue_data["key"],
                "summary": issue_data.get("summary", ""),
                "description": issue_data.get("description", ""),
                "status": issue_data.get("status", ""),
                "priority": issue_data.get("priority", ""),
                "issue_type": issue_data.get("issue_type", ""),
                "assignee": issue_data.get("assignee", ""),
                "reporter": issue_data.get("reporter", ""),
                "created": issue_data.get("created", ""),
                "updated": issue_data.get("updated", ""),
                "labels": json.dumps(issue_data.get("labels", [])),
                "story_points": issue_data.get("story_points", 0)
            }

            await self.execute_cypher(query, {"key": issue_data["key"], "properties": properties})

            # Create relationships
            await self._create_issue_relationships(issue_data)

            return True

        except Exception as e:
            logger.error(f"Failed to create JIRA node: {e}")
            return False

    async def _create_issue_relationships(self, issue_data: Dict[str, Any]):
        """Create relationships for JIRA issue"""
        try:
            # Sprint relationship
            if issue_data.get("sprint"):
                sprint_query = """
                MATCH (i:Issue {key: $issue_key})
                MERGE (s:Sprint {id: $sprint_id})
                SET s.name = $sprint_name
                MERGE (i)-[:IN_SPRINT]->(s)
                """
                await self.execute_cypher(sprint_query, {
                    "issue_key": issue_data["key"],
                    "sprint_id": issue_data["sprint"].get("id"),
                    "sprint_name": issue_data["sprint"].get("name")
                })

            # Epic relationship
            if issue_data.get("epic_link"):
                epic_query = """
                MATCH (i:Issue {key: $issue_key})
                MERGE (e:Epic {key: $epic_key})
                MERGE (i)-[:BELONGS_TO_EPIC]->(e)
                """
                await self.execute_cypher(epic_query, {
                    "issue_key": issue_data["key"],
                    "epic_key": issue_data["epic_link"]
                })

            # User relationships
            if issue_data.get("assignee"):
                assignee_query = """
                MATCH (i:Issue {key: $issue_key})
                MERGE (u:User {name: $user_name})
                MERGE (u)-[:ASSIGNED_TO]->(i)
                """
                await self.execute_cypher(assignee_query, {
                    "issue_key": issue_data["key"],
                    "user_name": issue_data["assignee"]
                })

        except Exception as e:
            logger.error(f"Failed to create relationships: {e}")

    async def find_similar_issues(self, issue_key: str, limit: int = 10) -> List[Dict]:
        """Find similar issues based on properties and relationships"""
        try:
            query = """
            MATCH (i1:Issue {key: $issue_key})
            MATCH (i2:Issue)
            WHERE i1 <> i2
            AND (
                i1.issue_type = i2.issue_type
                OR i1.priority = i2.priority
                OR EXISTS((i1)-[:IN_SPRINT]->(:Sprint)<-[:IN_SPRINT]-(i2))
                OR EXISTS((i1)-[:BELONGS_TO_EPIC]->(:Epic)<-[:BELONGS_TO_EPIC]-(i2))
            )
            WITH i1, i2,
                 CASE WHEN i1.issue_type = i2.issue_type THEN 3 ELSE 0 END +
                 CASE WHEN i1.priority = i2.priority THEN 2 ELSE 0 END +
                 CASE WHEN EXISTS((i1)-[:IN_SPRINT]->(:Sprint)<-[:IN_SPRINT]-(i2)) THEN 5 ELSE 0 END +
                 CASE WHEN EXISTS((i1)-[:BELONGS_TO_EPIC]->(:Epic)<-[:BELONGS_TO_EPIC]-(i2)) THEN 4 ELSE 0 END
                 AS similarity_score
            WHERE similarity_score > 0
            RETURN i2.key AS issue_key,
                   i2.summary AS summary,
                   i2.status AS status,
                   similarity_score
            ORDER BY similarity_score DESC
            LIMIT $limit
            """

            return await self.execute_cypher(query, {"issue_key": issue_key, "limit": limit})

        except Exception as e:
            logger.error(f"Failed to find similar issues: {e}")
            return []

    async def analyze_sprint_dependencies(self, sprint_id: str) -> Dict[str, Any]:
        """Analyze dependencies within a sprint"""
        try:
            # Get all issues in sprint
            issues_query = """
            MATCH (s:Sprint {id: $sprint_id})<-[:IN_SPRINT]-(i:Issue)
            RETURN i.key AS key, i.status AS status, i.priority AS priority
            """
            issues = await self.execute_cypher(issues_query, {"sprint_id": sprint_id})

            # Find blockers
            blockers_query = """
            MATCH (s:Sprint {id: $sprint_id})<-[:IN_SPRINT]-(blocked:Issue)
            MATCH (blocked)-[:BLOCKED_BY]->(blocker:Issue)
            RETURN blocked.key AS blocked_key,
                   blocker.key AS blocker_key,
                   blocker.status AS blocker_status
            """
            blockers = await self.execute_cypher(blockers_query, {"sprint_id": sprint_id})

            # Find critical path
            critical_query = """
            MATCH path = (s:Sprint {id: $sprint_id})<-[:IN_SPRINT]-(i:Issue)-[:DEPENDS_ON*]->(dep:Issue)
            WHERE i.priority = 'Critical' OR i.priority = 'High'
            RETURN i.key AS issue_key,
                   [n IN nodes(path) WHERE n:Issue | n.key] AS dependency_chain
            ORDER BY length(path) DESC
            LIMIT 5
            """
            critical_paths = await self.execute_cypher(critical_query, {"sprint_id": sprint_id})

            return {
                "total_issues": len(issues),
                "status_distribution": self._count_by_field(issues, "status"),
                "priority_distribution": self._count_by_field(issues, "priority"),
                "blockers": blockers,
                "critical_paths": critical_paths,
                "risk_score": self._calculate_risk_score(blockers, critical_paths)
            }

        except Exception as e:
            logger.error(f"Failed to analyze sprint dependencies: {e}")
            return {}

    def _count_by_field(self, items: List[Dict], field: str) -> Dict[str, int]:
        """Count items by field value"""
        counts = {}
        for item in items:
            value = item.get(field, "Unknown")
            counts[value] = counts.get(value, 0) + 1
        return counts

    def _calculate_risk_score(self, blockers: List, critical_paths: List) -> float:
        """Calculate risk score based on blockers and critical paths"""
        base_score = 0.0

        # Add risk for blockers
        base_score += len(blockers) * 0.2

        # Add risk for unresolved blockers
        unresolved = [b for b in blockers if b.get("blocker_status") != "Done"]
        base_score += len(unresolved) * 0.3

        # Add risk for long critical paths
        for path in critical_paths:
            chain_length = len(path.get("dependency_chain", []))
            if chain_length > 3:
                base_score += 0.25
            elif chain_length > 5:
                base_score += 0.5

        # Normalize to 0-1 range
        return min(1.0, base_score)

    async def create_knowledge_graph(self, entities: List[Dict], relationships: List[Dict]) -> bool:
        """Create knowledge graph from entities and relationships"""
        try:
            # Create entities
            for entity in entities:
                entity_query = """
                MERGE (e:Entity {id: $id})
                SET e += $properties
                SET e.created_at = datetime()
                """
                await self.execute_cypher(entity_query, {
                    "id": entity["id"],
                    "properties": entity
                })

            # Create relationships
            for rel in relationships:
                rel_query = """
                MATCH (e1:Entity {id: $from_id})
                MATCH (e2:Entity {id: $to_id})
                MERGE (e1)-[r:RELATES_TO {type: $rel_type}]->(e2)
                SET r.weight = $weight
                SET r.created_at = datetime()
                """
                await self.execute_cypher(rel_query, {
                    "from_id": rel["from"],
                    "to_id": rel["to"],
                    "rel_type": rel.get("type", "RELATES_TO"),
                    "weight": rel.get("weight", 1.0)
                })

            return True

        except Exception as e:
            logger.error(f"Failed to create knowledge graph: {e}")
            return False

    async def run_pagerank(self, label: str = "Issue") -> List[Dict]:
        """Run PageRank algorithm on nodes"""
        try:
            query = """
            CALL gds.graph.project.cypher(
                'pagerank_graph',
                'MATCH (n:' + $label + ') RETURN id(n) AS id',
                'MATCH (n)-[r]->(m) RETURN id(n) AS source, id(m) AS target'
            )
            YIELD graphName, nodeCount, relationshipCount

            CALL gds.pageRank.stream('pagerank_graph')
            YIELD nodeId, score
            WITH gds.util.asNode(nodeId) AS node, score
            RETURN node.key AS key, score
            ORDER BY score DESC
            LIMIT 20

            CALL gds.graph.drop('pagerank_graph')
            """

            # Note: This requires Neo4j Graph Data Science library
            # Fallback to simple degree centrality if GDS not available
            fallback_query = """
            MATCH (n:""" + label + """)<-[r]-()
            WITH n, count(r) AS degree
            RETURN n.key AS key, toFloat(degree) / 100.0 AS score
            ORDER BY degree DESC
            LIMIT 20
            """

            try:
                return await self.execute_cypher(query, {"label": label})
            except:
                logger.info("GDS not available, using degree centrality")
                return await self.execute_cypher(fallback_query)

        except Exception as e:
            logger.error(f"Failed to run PageRank: {e}")
            return []

    async def find_communities(self) -> List[Dict]:
        """Find communities in the graph"""
        try:
            query = """
            MATCH (n:Issue)-[r]-(m:Issue)
            WITH n, count(DISTINCT m) AS connections
            WHERE connections > 2
            MATCH (n)-[r]-(neighbor:Issue)
            WITH n, collect(DISTINCT neighbor.key) AS community
            RETURN n.key AS central_node,
                   size(community) AS community_size,
                   community[0..10] AS sample_members
            ORDER BY community_size DESC
            LIMIT 10
            """

            return await self.execute_cypher(query)

        except Exception as e:
            logger.error(f"Failed to find communities: {e}")
            return []

    async def get_graph_statistics(self) -> Dict[str, Any]:
        """Get graph database statistics"""
        try:
            # Node counts
            node_query = """
            MATCH (n)
            WITH labels(n) AS node_labels
            UNWIND node_labels AS label
            RETURN label, count(*) AS count
            ORDER BY count DESC
            """
            node_stats = await self.execute_cypher(node_query)

            # Relationship counts
            rel_query = """
            MATCH ()-[r]->()
            RETURN type(r) AS relationship_type, count(*) AS count
            ORDER BY count DESC
            """
            rel_stats = await self.execute_cypher(rel_query)

            # Graph density
            density_query = """
            MATCH (n)
            WITH count(n) AS node_count
            MATCH ()-[r]->()
            WITH node_count, count(r) AS rel_count
            RETURN node_count,
                   rel_count,
                   toFloat(rel_count) / (node_count * (node_count - 1)) AS density
            """
            density = await self.execute_cypher(density_query)

            return {
                "node_statistics": node_stats,
                "relationship_statistics": rel_stats,
                "graph_metrics": density[0] if density else {}
            }

        except Exception as e:
            logger.error(f"Failed to get graph statistics: {e}")
            return {}

    async def health_check(self) -> Dict[str, Any]:
        """Health check for Neo4j service"""
        try:
            async with self.driver.session() as session:
                result = await session.run("RETURN 1 as test")
                await result.single()

            # Get basic stats
            stats = await self.get_graph_statistics()

            return {
                "status": "healthy",
                "connected": True,
                "database": self.settings.neo4j_database,
                "node_count": sum(s["count"] for s in stats.get("node_statistics", [])),
                "has_mcp": self.settings.mcp_neo4j_enabled
            }

        except Exception as e:
            return {
                "status": "unhealthy",
                "connected": False,
                "error": str(e)
            }


# Export
__all__ = ["Neo4jService"]