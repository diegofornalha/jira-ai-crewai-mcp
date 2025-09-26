# CLAUDE.md

Guidance for Claude Code quando working com the Jira AI Bot repositório.

## 🎯 projeto Visão Geral

**Jira AI Bot** - Neo4j-primeiro intelligent entrega intelligence system com AI-powered insights e GraphRAG semantic buscar.

### atual Status (September 2025)
- **produção**: https://jira-ai-hlcakgjvu-notromrais-projects.vercel.app/
- **Arquitetura**: Neo4j-primeiro com GraphRAG (migrated de Jira-primeiro)
- **banco de dados**: 7,277 nodes, 1,409 MintEntity issues, 11 ativo projects
- **Languages**: Hebrew e English content support
- **Quality**: Zero TypeScript erros, comprehensive teste coverage

### Core pilha
- **Backend**: TypeScript, Node.js, Express.js
- **banco de dados**: Neo4j AuraDB com vector embeddings (texto-embedding-3-large, 3072 dimensions)
- **AI**: OpenRouter (Claude 3.5 Sonnet), Mastra Agent System
- **Implantação**: Vercel Serverless funções
- **Real-tempo**: Socket.IO WebSockets

## 🏗️ Arquitetura

### Neo4j-primeiro Data Flow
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

### projeto Structure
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

## 🚀 Começando

### Pré-requisitos
- Node.js ≥ 18.0.0
- Neo4j AuraDB instance
- Jira API access
- OpenRouter API key

### Quick Configuração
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

### obrigatório Environment variáveis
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

## 💻 desenvolvimento comandos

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

## 🔌 Referência da API

### primário Endpoints

#### POST /api/query
principal endpoint com intelligent routing e full Jira/Neo4j integração.
- **entrada**: `{ query: string, sessionId?: string }`
- **Recursos**: Mastra-Lite routing, semantic buscar, multi-projeto support
- **resposta**: AI-enhanced insights com source attribution

#### POST /api/mastra-agent
Direct access para specialized agents.
- **Agents**: entrega-intelligence, risk-assessment, equipe-analysis, projeto-health, semantic-buscar
- **entrada**: `{ message: string, agent?: string, options?: object }`

#### GET /api/health
System health e connectivity status.

#### GET /api/monitoramento
Comprehensive desempenho painel com Vercel-specific insights.

## 🤖 Mastra Agent System

### Available Agents
1. **entrega Intelligence** - Velocity métricas e entrega insights
2. **Risk Assessment** - Risk analysis e mitigation strategies
3. **equipe Analysis** - Capacity planning e workload otimização
4. **projeto Health** - Overall health indicators e recommendations
5. **Semantic buscar** - Knowledge gráfico exploration
6. **General Purpose** - Fallback for unclassified queries

### Sample Queries
```
"Analyze delivery risks in DKA project"
"What are our velocity trends in RUS localization?"
"Find issues similar to authentication problems"
"Show team capacity and workload"
"What patterns exist in our blockers?"
```

## 🧠 Neo4j GraphRAG Recursos

### Vector buscar Configuração
- **Index**: mint_entity_embeddings_simple
- **Model**: texto-embedding-3-large (3072 dimensions)
- **Similarity**: Cosine similarity com hybrid scoring
- **Threshold**: 0.7 mínimo similarity score

### Knowledge gráfico Structure
- **MintEntity nodes**: Issues, Projects, Epics, Stories, Bugs
- **Relationships**: projeto linkages, epic hierarchies, dependencies
- **Embeddings**: Automated generation for semantic buscar

## 📊 produção Projects

ativo projects com varying problema counts:
- **BBW** - Backend workflows
- **SHTRM** - Stream processing
- **AHW** - autenticação hub
- **DKA** - Delek Motors backend
- **JOBS** - trabalho processing system
- **AL** - análise layer
- **ANA** - análise platform
- **MAI** - AI integração
- **SENSE8** - Mobile application
- **BUA** - Business análise
- **RUS** - Russian localização (1,193 ativo issues)

## 🔧 MCP integração

### Configured Servers

#### Serena MCP (ativo)
IDE assistant com projeto memória e intelligent code navigation.
- **Memories**: 32 ativo projeto context memories
- **Recursos**: Symbol buscar, Documentação, persistent context

#### Neo4j MCP memória (ativo)
Conversation memória com gráfico armazenamento.
- **Context Retention**: >90% across sessions
- **Recursos**: Entity relationships, semantic buscar

## 🚨 Troubleshooting

### Common Issues

#### Connection Problems
```bash
npm test                    # Test all connections
npm run neo4j:health       # Test Neo4j
npm run timetracking:test  # Test time tracking
```

#### desempenho Issues
- verificar `/api/monitoring` for métricas
- Review Vercel função logs
- Monitor cold iniciar frequency
- verificar banco de dados query desempenho

#### MCP Issues
- Ensure servers configured in Claude Code
- verificar `.mcp.json` for correct paths
- verificar environment variáveis accessible

### Quick Fixes
1. **504 Timeouts**: verificar Vercel função timeout configurações
2. **Empty Results**: verificar projeto exists in Neo4j (use real projects like DKA, RUS)
3. **autenticação erros**: validar API tokens in environment variáveis
4. **Vector buscar Failures**: Ensure embeddings index is created e populated

## 📈 desempenho métricas

- **resposta Times**: 350ms-11s (complexity-dependent)
- **sucesso Rate**: 100% for valid requests
- **Intent Recognition**: 95% accuracy
- **Context Retention**: >90% conversation memória
- **Vector buscar**: 0.7+ similarity threshold
- **banco de dados tamanho**: 7,277 nodes, 1,409 MintEntities

## ✅ recente Achievements (Sept 2025)

1. **Neo4j-primeiro migração**: Completed transition de Jira-primeiro para Neo4j-primeiro Arquitetura
2. **Vector Index Creation**: mint_entity_embeddings_simple com optimal desempenho
3. **memória Arquitetura atualizar**: Migrated de LibSQL para Neo4j MCP memória for serverless compatibilidade
4. **produção validação**: Confirmed todos systems operational com real data
5. **Code Cleanup**: 60% reduction in duplication, zero TypeScript erros

---

**For detailed Documentação, Veja o `docs/` diretório.**