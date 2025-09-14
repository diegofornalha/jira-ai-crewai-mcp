#!/usr/bin/env python3
"""
JIRA AI CrewAI Enhanced - Main Application
Complete Python implementation with Claude Code SDK
"""

import os
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
import structlog

# Import our services
from core.claude_service import ClaudeService
from core.jira_service import JiraService
from core.neo4j_service import Neo4jService
from core.crew_service import CrewService
from core.graphrag_service import GraphRAGService
from api.routes import api_router
from api.websocket_manager import WebSocketManager
from config import Settings, get_settings

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.dev.ConsoleRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Global services
services: Dict[str, Any] = {}
ws_manager = WebSocketManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    logger.info("🚀 Starting JIRA AI CrewAI Enhanced...")

    # Get settings
    settings = get_settings()

    # Initialize services
    try:
        services['claude'] = ClaudeService(settings)
        services['jira'] = JiraService(settings)
        services['neo4j'] = await Neo4jService.create(settings)
        services['crew'] = CrewService(services['claude'], settings)
        services['graphrag'] = GraphRAGService(services['neo4j'], services['claude'])

        # Store in app state
        app.state.services = services
        app.state.ws_manager = ws_manager
        app.state.settings = settings

        logger.info("✅ All services initialized successfully")

    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        raise

    yield

    # Cleanup
    logger.info("👋 Shutting down services...")

    if 'neo4j' in services:
        await services['neo4j'].close()

    logger.info("Shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="JIRA AI CrewAI Enhanced",
    description="Complete Python implementation powered by Claude Code SDK",
    version="3.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api")

# Mount static files
static_path = Path(__file__).parent / "static"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")


@app.get("/")
async def root():
    """Root endpoint with service info"""
    return {
        "service": "JIRA AI CrewAI Enhanced",
        "version": "3.0.0",
        "status": "operational",
        "powered_by": "Claude Code SDK",
        "features": [
            "JIRA Integration",
            "Neo4j GraphRAG",
            "CrewAI Agents",
            "Real-time WebSocket",
            "Streamlit UI"
        ],
        "endpoints": {
            "api_docs": "/docs",
            "health": "/health",
            "metrics": "/metrics",
            "ui": "http://localhost:8501"  # Streamlit
        }
    }


@app.get("/health")
async def health_check():
    """Comprehensive health check"""
    health_status = {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {}
    }

    # Check each service
    for name, service in services.items():
        try:
            if hasattr(service, 'health_check'):
                health_status["services"][name] = await service.health_check()
            else:
                health_status["services"][name] = {"status": "operational"}
        except Exception as e:
            health_status["services"][name] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health_status["status"] = "degraded"

    return health_status


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
    from fastapi.responses import Response

    metrics_data = generate_latest()
    return Response(content=metrics_data, media_type=CONTENT_TYPE_LATEST)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await ws_manager.connect(websocket)

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()

            # Process based on message type
            if data.get("type") == "subscribe":
                await ws_manager.subscribe(websocket, data.get("channel"))

            elif data.get("type") == "unsubscribe":
                await ws_manager.unsubscribe(websocket, data.get("channel"))

            elif data.get("type") == "message":
                # Broadcast to channel
                await ws_manager.broadcast(
                    data.get("message"),
                    channel=data.get("channel")
                )

    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


@app.get("/dashboard")
async def dashboard():
    """Simple HTML dashboard"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>JIRA AI Dashboard</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                margin: 40px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            .container {
                background: rgba(255,255,255,0.1);
                padding: 30px;
                border-radius: 10px;
                backdrop-filter: blur(10px);
            }
            h1 { color: white; }
            .status {
                padding: 10px;
                background: rgba(0,255,0,0.2);
                border-radius: 5px;
                margin: 10px 0;
            }
            .feature {
                padding: 8px;
                margin: 5px 0;
                background: rgba(255,255,255,0.1);
                border-radius: 3px;
            }
            a { color: #ffd700; text-decoration: none; }
            a:hover { text-decoration: underline; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 JIRA AI CrewAI Enhanced</h1>
            <div class="status">✅ System Operational</div>

            <h2>Features</h2>
            <div class="feature">📊 JIRA Integration</div>
            <div class="feature">🧠 Claude Code SDK</div>
            <div class="feature">🗃️ Neo4j GraphRAG</div>
            <div class="feature">🤖 CrewAI Agents</div>
            <div class="feature">⚡ Real-time Updates</div>

            <h2>Quick Links</h2>
            <p><a href="/docs">📚 API Documentation</a></p>
            <p><a href="/health">🏥 Health Status</a></p>
            <p><a href="http://localhost:8501">🎨 Streamlit UI</a></p>
            <p><a href="/metrics">📈 Metrics</a></p>

            <h2>WebSocket Test</h2>
            <div id="ws-status">Disconnected</div>
            <button onclick="connectWS()">Connect WebSocket</button>

            <script>
                let ws = null;

                function connectWS() {
                    ws = new WebSocket('ws://localhost:8000/ws');

                    ws.onopen = () => {
                        document.getElementById('ws-status').innerText = '✅ Connected';
                        ws.send(JSON.stringify({
                            type: 'subscribe',
                            channel: 'updates'
                        }));
                    };

                    ws.onmessage = (event) => {
                        console.log('Message:', event.data);
                    };

                    ws.onclose = () => {
                        document.getElementById('ws-status').innerText = '❌ Disconnected';
                    };
                }
            </script>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


def main():
    """Main entry point"""
    settings = get_settings()

    uvicorn.run(
        "app:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )


if __name__ == "__main__":
    main()