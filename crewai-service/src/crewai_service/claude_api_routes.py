"""
FastAPI routes for Claude Code SDK integration.
Exposes Claude SDK functionality as HTTP endpoints for TypeScript frontend.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Any, Dict, List, Optional
import json
from pathlib import Path

import structlog

from .claude_sdk_integration import (
    ClaudeSDKService,
    ClaudeCrewAIAdapter,
    create_claude_service
)

logger = structlog.get_logger(__name__)

# Create router
router = APIRouter(prefix="/claude", tags=["claude"])

# Initialize Claude service
claude_service = create_claude_service()
claude_adapter = ClaudeCrewAIAdapter(claude_service)


# Request/Response models
class QueryRequest(BaseModel):
    prompt: str
    options: Optional[Dict[str, Any]] = None


class AnalyzeRequest(BaseModel):
    data: Dict[str, Any]
    analysisType: str


class RecommendationRequest(BaseModel):
    context: Dict[str, Any]


class AgentRequest(BaseModel):
    agentType: str
    task: str
    context: Dict[str, Any]


class QueryResponse(BaseModel):
    text: str
    model: Optional[str] = "claude-code-sdk"
    cost: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class AnalysisResponse(BaseModel):
    analysisType: str
    result: Any
    rawText: Optional[bool] = False
    confidence: Optional[float] = None


# Routes
@router.post("/query", response_model=QueryResponse)
async def query_claude(request: QueryRequest):
    """Send a simple query to Claude."""
    try:
        response = await claude_service.simple_query(request.prompt)
        return QueryResponse(text=response)
    except Exception as e:
        logger.error("Query failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def stream_claude(request: QueryRequest):
    """Stream a response from Claude."""
    try:
        async def generate():
            async for chunk in claude_service.streaming_query(request.prompt):
                yield chunk.encode('utf-8')

        return StreamingResponse(generate(), media_type="text/plain")
    except Exception as e:
        logger.error("Streaming failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_data(request: AnalyzeRequest):
    """Analyze JIRA data using Claude."""
    try:
        result = await claude_service.analyze_jira_data(
            request.data,
            request.analysisType
        )
        return AnalysisResponse(**result)
    except Exception as e:
        logger.error("Analysis failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/recommendations")
async def generate_recommendations(request: RecommendationRequest):
    """Generate recommendations based on context."""
    try:
        recommendations = await claude_service.generate_recommendations(
            request.context
        )
        return {"recommendations": recommendations}
    except Exception as e:
        logger.error("Recommendation generation failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/agent")
async def process_agent(request: AgentRequest):
    """Process a CrewAI agent request through Claude."""
    try:
        response = await claude_adapter.process_agent_request(
            request.agentType,
            request.task,
            request.context
        )
        return {"response": response}
    except Exception as e:
        logger.error("Agent processing failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/extract-entities")
async def extract_entities(text: str):
    """Extract entities from text."""
    try:
        prompt = f"""Extract entities from the following text and return as JSON:
        {text}

        Return entities with properties: name, type, description"""

        response = await claude_service.simple_query(prompt)

        try:
            entities = json.loads(response)
            return {"entities": entities}
        except json.JSONDecodeError:
            return {"entities": []}
    except Exception as e:
        logger.error("Entity extraction failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/summarize")
async def summarize_text(text: str, max_length: Optional[int] = None):
    """Summarize text."""
    try:
        prompt = f"Summarize the following text{f' in {max_length} words or less' if max_length else ''}:\n{text}"
        response = await claude_service.simple_query(prompt)
        return {"summary": response}
    except Exception as e:
        logger.error("Summarization failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/text2cypher")
async def text_to_cypher(question: str, schema: Optional[str] = None):
    """Convert natural language to Cypher query."""
    try:
        prompt = f"""Convert this question to a Neo4j Cypher query:
        Question: {question}
        {f'Schema: {schema}' if schema else ''}

        Return only the Cypher query without explanation."""

        response = await claude_service.simple_query(prompt)
        return {"cypher": response}
    except Exception as e:
        logger.error("Text to Cypher conversion failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze-patterns")
async def analyze_patterns(data: Dict[str, Any]):
    """Analyze patterns in data."""
    try:
        prompt = f"""Analyze patterns in the following data:
        {json.dumps(data, indent=2)}

        Identify trends, anomalies, and insights. Return as JSON."""

        response = await claude_service.simple_query(prompt)

        try:
            patterns = json.loads(response)
            return {"patterns": patterns}
        except json.JSONDecodeError:
            return {"analysis": response}
    except Exception as e:
        logger.error("Pattern analysis failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Test Claude SDK is accessible
        test_response = await claude_service.simple_query("Hello")
        return {
            "status": "healthy",
            "service": "claude-sdk",
            "test_response": bool(test_response)
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "service": "claude-sdk",
            "error": str(e)
        }


# Export router
__all__ = ["router"]