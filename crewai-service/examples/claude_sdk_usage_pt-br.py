# !/usr/bin/env python3
"""
Example of using Claude Code SDK integration in the CrewAI service.
This replaces the previous Anthropic API usage.
"""

import asyncio
from pathlib import Path
import json

# adicionar parent diretório para path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.crewai_service.claude_sdk_integration import (
    ClaudeSDKService,
    ClaudeCrewAIAdapter,
    create_claude_service
)


async def demo_simple_query():
    """Demonstrate simple query to Claude."""
    print("\n=== Simple Query Demo ===")

    service = create_claude_service()

    prompt = "Analyze this sprint: 10 stories completed, 3 in progress, 2 blocked. What's the sprint health?"
    response = await service.simple_query(prompt)

    print(f"Prompt: {prompt}")
    print(f"Response: {response}")


async def demo_jira_analysis():
    """Demonstrate JIRA data analysis."""
    print("\n=== JIRA Analysis Demo ===")

    service = create_claude_service()

    # Sample JIRA data
    jira_data = {
        "sprint_name": "Sprint 42",
        "stories": {
            "completed": 10,
            "in_progress": 3,
            "blocked": 2,
            "todo": 5
        },
        "velocity": {
            "current": 45,
            "average": 40
        },
        "blockers": [
            "API dependency not ready",
            "Waiting for design approval"
        ]
    }

    # Analyze sprint health
    analysis = await service.analyze_jira_data(jira_data, "sprint_health")
    print(f"Sprint Health Analysis:")
    print(json.dumps(analysis, indent=2))

    # Generate recommendations
    recommendations = await service.generate_recommendations(jira_data)
    print(f"\nRecommendations:")
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec}")


async def demo_crewai_integration():
    """Demonstrate CrewAI agent integration."""
    print("\n=== CrewAI Agent Integration Demo ===")

    service = create_claude_service()
    adapter = ClaudeCrewAIAdapter(service)

    # Research agent tarefa
    research_task = "Research best practices for sprint planning in agile teams"
    research_context = {
        "team_size": 8,
        "sprint_length": "2 weeks",
        "current_challenges": ["estimation accuracy", "scope creep"]
    }

    response = await adapter.process_agent_request(
        "research",
        research_task,
        research_context
    )
    print(f"Research Agent Response:")
    print(response[:500] + "..." if len(response) > 500 else response)

    # Analysis agent tarefa
    analysis_task = "Analyze team velocity trends over last 5 sprints"
    analysis_context = {
        "velocities": [35, 38, 40, 42, 45],
        "team_changes": "Added 2 new developers in Sprint 3"
    }

    response = await adapter.process_agent_request(
        "analysis",
        analysis_task,
        analysis_context
    )
    print(f"\nAnalysis Agent Response:")
    print(response[:500] + "..." if len(response) > 500 else response)


async def demo_streaming():
    """Demonstrate streaming responses."""
    print("\n=== Streaming Response Demo ===")

    service = create_claude_service()

    prompt = "List 5 key metrics for measuring agile team performance"

    print(f"Prompt: {prompt}")
    print("Streaming response:")

    async for chunk in service.streaming_query(prompt):
        print(chunk, end="", flush=True)
    print()  # New line after streaming


async def demo_pattern_analysis():
    """Demonstrate pattern analysis in JIRA issues."""
    print("\n=== Pattern Analysis Demo ===")

    service = create_claude_service()

    issues_data = {
        "total_issues": 50,
        "issue_types": {
            "bug": 20,
            "story": 15,
            "task": 10,
            "epic": 5
        },
        "resolution_times": {
            "bug": "2.5 days avg",
            "story": "5 days avg",
            "task": "1 day avg"
        },
        "recurring_labels": ["backend", "api", "performance"],
        "blocked_reasons": {
            "dependency": 8,
            "unclear_requirements": 5,
            "resource_unavailable": 3
        }
    }

    analysis = await service.analyze_jira_data(issues_data, "issue_patterns")
    print("Issue Pattern Analysis:")
    print(json.dumps(analysis, indent=2))


async def main():
    """Run all demos."""
    print("=" * 60)
    print("Claude Code SDK Integration Examples")
    print("=" * 60)

    try:
        # executar todos demos
        await demo_simple_query()
        await demo_jira_analysis()
        await demo_crewai_integration()
        await demo_streaming()
        await demo_pattern_analysis()

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()

    print("\n" + "=" * 60)
    print("All demos completed!")
    print("=" * 60)


if __name__ == "__main__":
    # executar the async principal função
    asyncio.run(main())