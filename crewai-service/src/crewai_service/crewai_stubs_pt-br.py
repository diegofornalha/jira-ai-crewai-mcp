"""
Stub implementations of CrewAI classes for testing without CrewAI dependency
"""

from typing import Any, Dict, List, Optional, Union
from unittest.mock import AsyncMock


class Agent:
    """Stub CrewAI Agent class"""
    
    def __init__(self, 
                 role: str = "agent",
                 goal: str = "Complete tasks",
                 backstory: str = "An AI agent",
                 verbose: bool = True,
                 allow_delegation: bool = False,
                 tools: Optional[List] = None,
                 * *kwargs):
        self.role = role
        self.goal = goal
        self.backstory = backstory
        self.verbose = verbose
        self.allow_delegation = allow_delegation
        self.tools = tools or []
        self.kwargs = kwargs
    
    def execute(self, task: str) -> str:
        return f"Agent {self.role} completed task: {task}"


class Task:
    """Stub CrewAI Task class"""
    
    def __init__(self,
                 description: str,
                 agent: Agent,
                 expected_output: str = "Task completed",
                 tools: Optional[List] = None,
                 * *kwargs):
        self.description = description
        self.agent = agent
        self.expected_output = expected_output
        self.tools = tools or []
        self.kwargs = kwargs
    
    def execute(self) -> str:
        return f"Task completed: {self.description}"


class Crew:
    """Stub CrewAI Crew class"""
    
    def __init__(self,
                 agents: List[Agent],
                 tasks: List[Task],
                 verbose: bool = True,
                 memory: bool = True,
                 cache: bool = True,
                 max_iter: int = 25,
                 * *kwargs):
        self.agents = agents
        self.tasks = tasks
        self.verbose = verbose
        self.memory = memory
        self.cache = cache
        self.max_iter = max_iter
        self.kwargs = kwargs
    
    def kickoff(self, inputs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute crew tasks"""
        results = []
        for task in self.tasks:
            result = task.execute()
            results.append(result)
        
        return {
            "output": "\n".join(results),
            "status": "completed",
            "task_count": len(self.tasks),
            "inputs": inputs or {}
        }
    
    async def kickoff_async(self, inputs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute crew tasks asynchronously"""
        return self.kickoff(inputs)


class LLM:
    """Stub LLM class"""
    
    def __init__(self, model: str = "gpt-4", api_key: str = "test", **kwargs):
        self.model = model
        self.api_key = api_key
        self.kwargs = kwargs
    
    def generate(self, prompt: str) -> str:
        return f"Generated response for: {prompt[:50]}..."


# Tool stub
class BaseTool:
    """Stub base tool class"""
    
    def __init__(self, name: str = "tool", description: str = "A tool"):
        self.name = name
        self.description = description
    
    def run(self, *args, **kwargs) -> Any:
        return f"Tool {self.name} executed with args: {args}, kwargs: {kwargs}"


# processo stub  
class Process:
    """Stub Process enum"""
    sequential = "sequential"
    hierarchical = "hierarchical"