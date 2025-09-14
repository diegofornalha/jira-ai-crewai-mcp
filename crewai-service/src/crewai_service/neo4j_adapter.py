"""
Neo4j Adapter for CrewAI Microservice

Provides high-level interface for Neo4j graph database operations
specifically designed for CrewAI agents and advanced analytics.
"""

import asyncio
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta

import structlog
from neo4j import AsyncDriver, AsyncSession, Record
from neo4j.exceptions import ServiceUnavailable, TransactionError

logger = structlog.get_logger(__name__)


class Neo4jAdapter:
    """High-level Neo4j adapter for CrewAI operations."""
    
    def __init__(self, driver: AsyncDriver, database: str = "neo4j"):
        self.driver = driver
        self.database = database
        self._connection_verified = False
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform health check on Neo4j connection."""
        try:
            async with self.driver.session(database=self.database) as session:
                result = await session.run("RETURN 1 as health_check")
                await result.single()
                
            self._connection_verified = True
            return {
                "connected": True,
                "database": self.database,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error("Neo4j health check failed", error=str(e))
            return {
                "connected": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test Neo4j connection with detailed diagnostics."""
        try:
            async with self.driver.session(database=self.database) as session:
                # Test basic connectivity
                result = await session.run("RETURN 1 as test")
                await result.single()
                
                # Get database info
                db_info = await session.run("""
                    CALL dbms.components() YIELD name, versions, edition
                    RETURN name, versions[0] as version, edition
                """)
                components = [record.data() async for record in db_info]
                
                # Get node counts
                count_result = await session.run("MATCH (n) RETURN count(n) as total_nodes")
                node_count = (await count_result.single())["total_nodes"]
                
                return {
                    "connected": True,
                    "database": self.database,
                    "components": components,
                    "total_nodes": node_count,
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error("Neo4j connection test failed", error=str(e))
            return {
                "connected": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    # Project Operations
    async def get_project_summary(self, project_key: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive project summary."""
        try:
            async with self.driver.session(database=self.database) as session:
                query = """
                MATCH (p:Project {key: $project_key})
                OPTIONAL MATCH (p)<-[:BELONGS_TO]-(i:MintEntity)
                WITH p, count(i) as issue_count
                OPTIONAL MATCH (p)<-[:BELONGS_TO]-(epic:MintEntity {issueType: 'Epic'})
                WITH p, issue_count, count(epic) as epic_count
                RETURN p {
                    .key, .name, .description,
                    issue_count: issue_count,
                    epic_count: epic_count,
                    last_updated: datetime()
                } as project
                """
                
                result = await session.run(query, project_key=project_key)
                record = await result.single()
                
                return record["project"] if record else None
                
        except Exception as e:
            logger.error("Failed to get project summary", project_key=project_key, error=str(e))
            return None
    
    async def get_project_analytics(self, project_key: str) -> Optional[Dict[str, Any]]:
        """Get project analytics data."""
        try:
            async with self.driver.session(database=self.database) as session:
                query = """
                MATCH (p:Project {key: $project_key})
                OPTIONAL MATCH (p)<-[:BELONGS_TO]-(i:MintEntity)
                WITH p, collect(i) as issues
                RETURN p {
                    .key, .name,
                    total_issues: size(issues),
                    status_distribution: apoc.map.groupByMulti(issues, 'status'),
                    type_distribution: apoc.map.groupByMulti(issues, 'issueType'),
                    last_analyzed: datetime()
                } as analytics
                """
                
                result = await session.run(query, project_key=project_key)
                record = await result.single()
                
                return record["analytics"] if record else None
                
        except Exception as e:
            logger.error("Failed to get project analytics", project_key=project_key, error=str(e))
            return None
    
    async def get_project_current_state(self, project_key: str) -> Optional[Dict[str, Any]]:
        """Get current state of project for planning."""
        try:
            async with self.driver.session(database=self.database) as session:
                query = """
                MATCH (p:Project {key: $project_key})
                OPTIONAL MATCH (p)<-[:BELONGS_TO]-(active:MintEntity)
                WHERE active.status IN ['In Progress', 'To Do', 'Selected for Development']
                WITH p, collect(active) as active_issues
                OPTIONAL MATCH (p)<-[:BELONGS_TO]-(done:MintEntity)
                WHERE done.status IN ['Done', 'Closed', 'Resolved']
                WITH p, active_issues, collect(done) as completed_issues
                RETURN {
                    project_key: p.key,
                    active_work: size(active_issues),
                    completed_work: size(completed_issues),
                    completion_rate: CASE 
                        WHEN size(active_issues) + size(completed_issues) > 0 
                        THEN toFloat(size(completed_issues)) / (size(active_issues) + size(completed_issues))
                        ELSE 0.0
                    END,
                    current_sprint_items: [i IN active_issues WHERE i.sprint IS NOT NULL | i.key],
                    last_updated: datetime()
                } as state
                """
                
                result = await session.run(query, project_key=project_key)
                record = await result.single()
                
                return record["state"] if record else None
                
        except Exception as e:
            logger.error("Failed to get project current state", project_key=project_key, error=str(e))
            return None
    
    # Issue Operations
    async def search_similar_issues(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search for issues similar to query using vector similarity."""
        try:
            async with self.driver.session(database=self.database) as session:
                # Use vector similarity search if available
                vector_query = """
                CALL db.index.vector.queryNodes('mint_entity_embeddings_simple', 10, $query_embedding)
                YIELD node, score
                RETURN node {
                    .key, .summary, .description, .status, .issueType,
                    similarity_score: score
                } as issue
                ORDER BY score DESC
                LIMIT $limit
                """
                
                # Fallback to text search
                text_query = """
                MATCH (i:MintEntity)
                WHERE i.summary CONTAINS $query OR i.description CONTAINS $query
                RETURN i {
                    .key, .summary, .description, .status, .issueType,
                    similarity_score: 0.5
                } as issue
                LIMIT $limit
                """
                
                # For now, use text search (vector search would need embedding generation)
                result = await session.run(text_query, query=query, limit=limit)
                issues = [record["issue"] async for record in result]
                
                return issues
                
        except Exception as e:
            logger.error("Failed to search similar issues", query=query, error=str(e))
            return []
    
    async def get_issues_for_analysis(self, project_keys: List[str], limit: int = 500) -> List[Dict[str, Any]]:
        """Get issues for analysis purposes."""
        try:
            async with self.driver.session(database=self.database) as session:
                query = """
                MATCH (p:Project)
                WHERE p.key IN $project_keys
                MATCH (p)<-[:BELONGS_TO]-(i:MintEntity)
                RETURN i {
                    .key, .summary, .description, .status, .issueType,
                    .created, .updated, .resolved,
                    project_key: p.key,
                    has_embedding: EXISTS(i.embedding)
                } as issue
                ORDER BY i.updated DESC
                LIMIT $limit
                """
                
                result = await session.run(query, project_keys=project_keys, limit=limit)
                issues = [record["issue"] async for record in result]
                
                return issues
                
        except Exception as e:
            logger.error("Failed to get issues for analysis", project_keys=project_keys, error=str(e))
            return []
    
    # Analytics Operations
    async def get_delivery_patterns(self, project_keys: List[str]) -> List[Dict[str, Any]]:
        """Get delivery patterns for projects."""
        try:
            async with self.driver.session(database=self.database) as session:
                query = """
                MATCH (p:Project)
                WHERE p.key IN $project_keys
                MATCH (p)<-[:BELONGS_TO]-(i:MintEntity)
                WHERE i.resolved IS NOT NULL
                WITH p, i, 
                     duration.between(datetime(i.created), datetime(i.resolved)) as cycle_time
                RETURN {
                    project_key: p.key,
                    avg_cycle_time_days: avg(cycle_time.days),
                    total_resolved: count(i),
                    pattern_type: 'delivery_velocity'
                } as pattern
                """
                
                result = await session.run(query, project_keys=project_keys)
                patterns = [record["pattern"] async for record in result]
                
                return patterns
                
        except Exception as e:
            logger.error("Failed to get delivery patterns", project_keys=project_keys, error=str(e))
            return []
    
    async def get_velocity_metrics(self, project_keys: List[str]) -> Dict[str, Any]:
        """Get velocity metrics for projects."""
        try:
            async with self.driver.session(database=self.database) as session:
                query = """
                MATCH (p:Project)
                WHERE p.key IN $project_keys
                MATCH (p)<-[:BELONGS_TO]-(i:MintEntity)
                WHERE i.resolved IS NOT NULL
                WITH p, i,
                     date(datetime(i.resolved)) as resolved_date
                WITH p, resolved_date, count(i) as issues_per_day
                WITH p, collect({date: resolved_date, count: issues_per_day}) as daily_velocity
                RETURN {
                    project_key: p.key,
                    daily_velocity: daily_velocity,
                    avg_daily_velocity: avg([d IN daily_velocity | d.count]),
                    total_resolved: size(daily_velocity)
                } as metrics
                """
                
                result = await session.run(query, project_keys=project_keys)
                records = [record["metrics"] async for record in result]
                
                # Aggregate results
                return {
                    "projects": records,
                    "total_projects": len(records),
                    "analysis_date": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error("Failed to get velocity metrics", project_keys=project_keys, error=str(e))
            return {}
    
    # Team Operations
    async def get_team_capacity(self, project_keys: List[str]) -> Dict[str, Any]:
        """Get team capacity information."""
        try:
            async with self.driver.session(database=self.database) as session:
                query = """
                MATCH (p:Project)
                WHERE p.key IN $project_keys
                MATCH (p)<-[:BELONGS_TO]-(i:MintEntity)
                WHERE i.assignee IS NOT NULL
                WITH p, i.assignee as assignee, count(i) as assigned_count
                RETURN {
                    project_key: p.key,
                    team_members: collect({
                        assignee: assignee,
                        assigned_issues: assigned_count
                    }),
                    total_assignments: sum(assigned_count)
                } as capacity
                """
                
                result = await session.run(query, project_keys=project_keys)
                records = [record["capacity"] async for record in result]
                
                return {
                    "projects": records,
                    "analysis_date": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error("Failed to get team capacity", project_keys=project_keys, error=str(e))
            return {}
    
    # Advanced Analytics
    async def get_comprehensive_project_data(self, project_key: str, time_window: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive project data for pattern mining."""
        try:
            # Parse time window (e.g., "90d", "30d", "1y")
            if time_window.endswith('d'):
                days = int(time_window[:-1])
                cutoff_date = datetime.now() - timedelta(days=days)
            else:
                cutoff_date = datetime.now() - timedelta(days=90)  # Default
            
            async with self.driver.session(database=self.database) as session:
                query = """
                MATCH (p:Project {key: $project_key})
                OPTIONAL MATCH (p)<-[:BELONGS_TO]-(i:MintEntity)
                WHERE datetime(i.updated) >= $cutoff_date
                WITH p, collect(i) as recent_issues
                RETURN {
                    project_key: p.key,
                    issues: [i IN recent_issues | i {
                        .key, .summary, .status, .issueType,
                        .created, .updated, .resolved,
                        .assignee, .reporter
                    }],
                    commits: [],  // Would need git integration
                    deployments: [],  // Would need deployment data
                    team_activities: []  // Would need activity tracking
                } as data
                """
                
                result = await session.run(
                    query, 
                    project_key=project_key, 
                    cutoff_date=cutoff_date
                )
                record = await result.single()
                
                return record["data"] if record else None
                
        except Exception as e:
            logger.error(
                "Failed to get comprehensive project data", 
                project_key=project_key, 
                error=str(e)
            )
            return None
    
    # Utility Operations
    async def execute_custom_query(self, query: str, parameters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Execute custom Cypher query."""
        try:
            async with self.driver.session(database=self.database) as session:
                result = await session.run(query, parameters or {})
                records = [record.data() async for record in result]
                return records
                
        except Exception as e:
            logger.error("Failed to execute custom query", query=query[:100], error=str(e))
            return []
    
    async def get_database_statistics(self) -> Dict[str, Any]:
        """Get database statistics."""
        try:
            async with self.driver.session(database=self.database) as session:
                # Get node counts by label
                labels_query = """
                CALL db.labels() YIELD label
                CALL apoc.cypher.run('MATCH (n:`' + label + '`) RETURN count(n) as count', {})
                YIELD value
                RETURN label, value.count as count
                """
                
                result = await session.run(labels_query)
                label_counts = {record["label"]: record["count"] async for record in result}
                
                # Get relationship counts
                rel_query = """
                CALL db.relationshipTypes() YIELD relationshipType
                CALL apoc.cypher.run('MATCH ()-[r:`' + relationshipType + '`]-() RETURN count(r) as count', {})
                YIELD value
                RETURN relationshipType, value.count as count
                """
                
                rel_result = await session.run(rel_query)
                rel_counts = {record["relationshipType"]: record["count"] async for record in rel_result}
                
                return {
                    "node_counts": label_counts,
                    "relationship_counts": rel_counts,
                    "database": self.database,
                    "timestamp": datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error("Failed to get database statistics", error=str(e))
            return {"error": str(e)}
    
    async def close(self):
        """Close the Neo4j driver connection."""
        if self.driver:
            await self.driver.close()
            logger.info("Neo4j adapter closed")