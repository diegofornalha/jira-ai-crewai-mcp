# CLAUDE.md

Guidance for Claude Code when working with the Jira AI Bot repository.

## 🎯 Project Overview

**Jira AI Bot** - Neo4j-first intelligent delivery intelligence system with AI-powered insights and GraphRAG semantic search.

### Current Status (September 2025)
- **Production**: https://jira-ai-hlcakgjvu-notromrais-projects.vercel.app/
- **Architecture**: Neo4j-first with GraphRAG (migrated from Jira-first)
- **Database**: 7,277 nodes, 1,409 MintEntity issues, 11 active projects
- **Languages**: Hebrew and English content support
- **Quality**: Zero TypeScript errors, comprehensive test coverage

### Core Stack
- **Backend**: TypeScript, Node.js, Express.js
- **Database**: Neo4j AuraDB with vector embeddings (text-embedding-3-large, 3072 dimensions)
- **AI**: OpenRouter (Claude 3.5 Sonnet), Mastra Agent System
- **Deployment**: Vercel Serverless Functions
- **Real-time**: Socket.IO WebSockets

## 🏗️ Architecture

### Neo4j-First Data Flow
```
User Query → Mastra-Lite Router (85% confidence)
    ↓
Neo4j GraphRAG (1,409 MintEntity nodes)
    ↓
Vector Similarity Search (mint_entity_embeddings_simple index)
    ↓
AI Synthesis (Claude 3.5 Sonnet)
    ↓
Knowledge-Enhanced Response
```

### Project Structure
```
src/
├── agents/           # Mastra Agent System (6 specialized agents)
├── services/         # Core business logic
│   ├── neo4j-service.ts              # Basic graph operations
│   ├── neo4j-query-service.ts        # Enhanced query patterns
│   ├── neo4j-graphrag-service.ts     # Vector embeddings & semantic search
│   ├── mint-knowledge-ingestion.ts   # Multi-project ingestion pipeline
│   └── ai-service.ts                 # OpenRouter AI integration
├── chatbot-server.ts # Express + Socket.IO server
└── cli tools...      # Various CLI utilities

api/
├── query.ts          # Primary endpoint with Mastra routing
├── mastra-agent.ts   # Direct agent system access
├── health.ts         # System health monitoring
└── monitoring.ts     # Performance metrics dashboard

tests/
├── api/              # API endpoint tests
├── integration/      # Integration tests
└── scripts/          # Test utilities
```

## 🚀 Getting Started

### Prerequisites
- Node.js ≥ 18.0.0
- Neo4j AuraDB instance
- Jira API access
- OpenRouter API key

### Quick Setup
```bash
# Install and configure
npm install
cp .env.example .env
# Edit .env with credentials

# Initialize and start
npm run neo4j:setup
npm run chat
# Access at http://localhost:3000
```

### Required Environment Variables
```bash
# Critical for full functionality
JIRA_DOMAIN=your-domain.atlassian.net
JIRA_EMAIL=your@email.com
JIRA_API_TOKEN=your-token

NEO4J_URI=neo4j+s://instance.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password

OPENROUTER_API_KEY=your-key
OPENAI_API_KEY=your-key

# Optional enhancements
CLOCKWORK_API_KEY=time-tracking
# Note: LibSQL no longer used - memory provided by Neo4j MCP Memory
```

## 💻 Development Commands

### Core Operations
```bash
npm run build         # Build TypeScript
npm run dev          # Development mode
npm test             # Test connections
npm run chat         # Start chatbot server
```

### Knowledge Management
```bash
npm run knowledge:list-projects     # List Jira projects
npm run knowledge:ingest PROJECT    # Ingest specific project
npm run knowledge:ingest-all        # Ingest all projects
npm run knowledge:stats             # Graph statistics
```

### Neo4j Operations
```bash
npm run neo4j:query          # Interactive query interface
npm run neo4j:patterns       # Available query patterns
npm run neo4j:health         # Health check
npm run neo4j:stats          # Database statistics
```

## 🔌 API Reference

### Primary Endpoints

#### POST /api/query
Main endpoint with intelligent routing and full Jira/Neo4j integration.
- **Input**: `{ query: string, sessionId?: string }`
- **Features**: Mastra-Lite routing, semantic search, multi-project support
- **Response**: AI-enhanced insights with source attribution

#### POST /api/mastra-agent
Direct access to specialized agents.
- **Agents**: delivery-intelligence, risk-assessment, team-analysis, project-health, semantic-search
- **Input**: `{ message: string, agent?: string, options?: object }`

#### GET /api/health
System health and connectivity status.

#### GET /api/monitoring
Comprehensive performance dashboard with Vercel-specific insights.

## 🤖 Mastra Agent System

### Available Agents
1. **Delivery Intelligence** - Velocity metrics and delivery insights
2. **Risk Assessment** - Risk analysis and mitigation strategies
3. **Team Analysis** - Capacity planning and workload optimization
4. **Project Health** - Overall health indicators and recommendations
5. **Semantic Search** - Knowledge graph exploration
6. **General Purpose** - Fallback for unclassified queries

### Sample Queries
```
"Analyze delivery risks in DKA project"
"What are our velocity trends in RUS localization?"
"Find issues similar to authentication problems"
"Show team capacity and workload"
"What patterns exist in our blockers?"
```

## 🧠 Neo4j GraphRAG Features

### Vector Search Configuration
- **Index**: mint_entity_embeddings_simple
- **Model**: text-embedding-3-large (3072 dimensions)
- **Similarity**: Cosine similarity with hybrid scoring
- **Threshold**: 0.7 minimum similarity score

### Knowledge Graph Structure
- **MintEntity nodes**: Issues, Projects, Epics, Stories, Bugs
- **Relationships**: Project linkages, epic hierarchies, dependencies
- **Embeddings**: Automated generation for semantic search

## 📊 Production Projects

Active projects with varying issue counts:
- **BBW** - Backend workflows
- **SHTRM** - Stream processing
- **AHW** - Authentication hub
- **DKA** - Delek Motors backend
- **JOBS** - Job processing system
- **AL** - Analytics layer
- **ANA** - Analytics platform
- **MAI** - AI integration
- **SENSE8** - Mobile application
- **BUA** - Business analytics
- **RUS** - Russian localization (1,193 active issues)

## 🔧 MCP Integration

### Configured Servers

#### Serena MCP (Active)
IDE assistant with project memory and intelligent code navigation.
- **Memories**: 32 active project context memories
- **Features**: Symbol search, documentation, persistent context

#### Neo4j MCP Memory (Active)
Conversation memory with graph storage.
- **Context Retention**: >90% across sessions
- **Features**: Entity relationships, semantic search

## 🚨 Troubleshooting

### Common Issues

#### Connection Problems
```bash
npm test                    # Test all connections
npm run neo4j:health       # Test Neo4j
npm run timetracking:test  # Test time tracking
```

#### Performance Issues
- Check `/api/monitoring` for metrics
- Review Vercel function logs
- Monitor cold start frequency
- Verify database query performance

#### MCP Issues
- Ensure servers configured in Claude Code
- Check `.mcp.json` for correct paths
- Verify environment variables accessible

### Quick Fixes
1. **504 Timeouts**: Check Vercel function timeout settings
2. **Empty Results**: Verify project exists in Neo4j (use real projects like DKA, RUS)
3. **Authentication Errors**: Validate API tokens in environment variables
4. **Vector Search Failures**: Ensure embeddings index is created and populated

## 📈 Performance Metrics

- **Response Times**: 350ms-11s (complexity-dependent)
- **Success Rate**: 100% for valid requests
- **Intent Recognition**: 95% accuracy
- **Context Retention**: >90% conversation memory
- **Vector Search**: 0.7+ similarity threshold
- **Database Size**: 7,277 nodes, 1,409 MintEntities

## ✅ Recent Achievements (Sept 2025)

1. **Neo4j-First Migration**: Completed transition from Jira-first to Neo4j-first architecture
2. **Vector Index Creation**: mint_entity_embeddings_simple with optimal performance
3. **Memory Architecture Update**: Migrated from LibSQL to Neo4j MCP Memory for serverless compatibility
4. **Production Validation**: Confirmed all systems operational with real data
5. **Code Cleanup**: 60% reduction in duplication, zero TypeScript errors

---

**For detailed documentation, see the `docs/` directory.**