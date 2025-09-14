"""
Claude Service with MCP Neo4j integration
Uses Claude Code SDK with our MCP Neo4j for memory
"""

import json
from typing import Any, Dict, List, Optional, AsyncGenerator
from pathlib import Path
from datetime import datetime

import structlog
from claude_code_sdk import ClaudeCodeOptions, ClaudeSDKClient, query
from claude_code_sdk.types import AssistantMessage, TextBlock

from config import Settings

logger = structlog.get_logger(__name__)


class ClaudeService:
    """Claude service with MCP Neo4j memory integration"""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.options = self._create_options()

    def _create_options(self) -> ClaudeCodeOptions:
        """Create Claude options with MCP tools"""
        # Get MCP tools from settings
        mcp_tools = self.settings.get_mcp_tools()

        # Combine with standard tools
        all_tools = self.settings.claude_sdk_allowed_tools + mcp_tools

        return ClaudeCodeOptions(
            cwd=self.settings.claude_sdk_working_dir,
            permission_mode=self.settings.claude_sdk_permission_mode,
            verbose_level=self.settings.claude_sdk_verbose,
            streaming=self.settings.claude_sdk_streaming,
            allowed_tools=all_tools,
            add_dirs=[str(self.settings.data_dir)]
        )

    async def query_with_memory(self, prompt: str, save_to_memory: bool = True) -> str:
        """
        Query Claude with MCP Neo4j memory context
        """
        try:
            # First, get context from Neo4j memory
            context_prompt = f"""
            Use mcp__neo4j-memory__get_context_for_task to get relevant context for:
            {prompt}

            Then answer the question using the context and your knowledge.
            """

            messages = []
            async for msg in query(prompt=context_prompt, options=self.options):
                if isinstance(msg, AssistantMessage):
                    for block in msg.content:
                        if isinstance(block, TextBlock):
                            messages.append(block.text)

            result = "\n".join(messages)

            # Save to memory if requested
            if save_to_memory:
                await self.save_to_memory(prompt, result)

            return result

        except Exception as e:
            logger.error(f"Query with memory failed: {e}")
            raise

    async def save_to_memory(self, task: str, result: str, success: bool = True):
        """Save learning to Neo4j memory"""
        try:
            save_prompt = f"""
            Use mcp__neo4j-memory__learn_from_result to save this learning:
            Task: {task}
            Result: {result}
            Success: {success}
            Category: jira_ai_operation
            """

            async for msg in query(prompt=save_prompt, options=self.options):
                pass  # Just execute, don't need response

            logger.info("Saved to Neo4j memory", task=task[:50])

        except Exception as e:
            logger.error(f"Failed to save to memory: {e}")

    async def suggest_approach(self, task: str) -> Dict[str, Any]:
        """Get best approach suggestion from memory"""
        try:
            suggest_prompt = f"""
            Use mcp__neo4j-memory__suggest_best_approach for task:
            {task}

            Return the suggestions as JSON.
            """

            messages = []
            async for msg in query(prompt=suggest_prompt, options=self.options):
                if isinstance(msg, AssistantMessage):
                    for block in msg.content:
                        if isinstance(block, TextBlock):
                            messages.append(block.text)

            response = "\n".join(messages)

            try:
                return json.loads(response)
            except json.JSONDecodeError:
                return {"suggestion": response}

        except Exception as e:
            logger.error(f"Failed to get suggestion: {e}")
            return {"error": str(e)}

    async def analyze_jira_issue(self, issue_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze JIRA issue with memory context"""
        prompt = f"""
        Analyze this JIRA issue using any relevant memories:

        Issue: {issue_data.get('key')}
        Summary: {issue_data.get('summary')}
        Description: {issue_data.get('description')}
        Status: {issue_data.get('status')}
        Priority: {issue_data.get('priority')}

        First search for similar issues in memory, then provide:
        1. Risk assessment
        2. Time estimation
        3. Dependencies
        4. Recommendations

        Return as JSON.
        """

        result = await self.query_with_memory(prompt)

        try:
            return json.loads(result)
        except json.JSONDecodeError:
            return {"analysis": result}

    async def create_memory_graph(self, entities: List[Dict[str, Any]]) -> bool:
        """Create knowledge graph in Neo4j memory"""
        try:
            for entity in entities:
                # Create memory node
                create_prompt = f"""
                Use mcp__neo4j-memory__create_memory to create:
                Label: {entity.get('type', 'Learning')}
                Properties: {json.dumps(entity)}
                """

                async for msg in query(prompt=create_prompt, options=self.options):
                    pass

            # Create connections between related entities
            for i, entity1 in enumerate(entities):
                for entity2 in entities[i+1:]:
                    if self._are_related(entity1, entity2):
                        connect_prompt = f"""
                        Use mcp__neo4j-memory__create_connection to connect:
                        From: {entity1.get('name')}
                        To: {entity2.get('name')}
                        Type: RELATES_TO
                        """

                        async for msg in query(prompt=connect_prompt, options=self.options):
                            pass

            return True

        except Exception as e:
            logger.error(f"Failed to create memory graph: {e}")
            return False

    def _are_related(self, entity1: Dict, entity2: Dict) -> bool:
        """Check if two entities are related"""
        # Simple heuristic - check for common properties
        common_keys = set(entity1.keys()) & set(entity2.keys())
        for key in common_keys:
            if entity1[key] == entity2[key]:
                return True
        return False

    async def search_memories(self, query_text: str, label: Optional[str] = None) -> List[Dict]:
        """Search memories in Neo4j"""
        try:
            search_prompt = f"""
            Use mcp__neo4j-memory__search_memories to find:
            Query: {query_text}
            {f'Label: {label}' if label else ''}
            Limit: 20

            Return the results as JSON array.
            """

            messages = []
            async for msg in query(prompt=search_prompt, options=self.options):
                if isinstance(msg, AssistantMessage):
                    for block in msg.content:
                        if isinstance(block, TextBlock):
                            messages.append(block.text)

            response = "\n".join(messages)

            try:
                return json.loads(response)
            except json.JSONDecodeError:
                return []

        except Exception as e:
            logger.error(f"Memory search failed: {e}")
            return []

    async def stream_query(self, prompt: str) -> AsyncGenerator[str, None]:
        """Stream query responses"""
        try:
            async for msg in query(prompt=prompt, options=self.options):
                if isinstance(msg, AssistantMessage):
                    for block in msg.content:
                        if isinstance(block, TextBlock):
                            yield block.text

        except Exception as e:
            logger.error(f"Streaming failed: {e}")
            yield f"Error: {str(e)}"

    async def health_check(self) -> Dict[str, Any]:
        """Health check for Claude service"""
        try:
            # Quick test query
            test_prompt = "Return 'OK' if you can access Neo4j memory tools."
            result = await self.query_with_memory(test_prompt, save_to_memory=False)

            return {
                "status": "healthy" if "OK" in result else "degraded",
                "has_memory": self.settings.mcp_neo4j_enabled,
                "response": result[:100]
            }

        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e)
            }


# Export
__all__ = ["ClaudeService"]