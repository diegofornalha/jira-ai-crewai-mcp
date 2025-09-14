# Guia de Configuração Inicial - Jira AI Bot

## 🚀 Configuração Rápida (5 minutos)

Este guia te levará de zero a um Jira AI Bot funcionando em produção em menos de 5 minutos.

### Pré-requisitos
- Node.js ≥ 18.0.0
- Conta Neo4j AuraDB
- Acesso admin ao Jira
- Conta OpenRouter
- Claude Code (para integração MCP)

## 🔧 Configuração do Ambiente

### 1. Clonagem e Instalação
```bash
# Clone o repositório
git clone <seu-repo-url>
cd jira-ai-crewai-enhanced

# Instale dependências
npm install

# Copie template de configuração
cp .env.example .env
```

### 2. Configuração de Variáveis de Ambiente

#### Edite o arquivo `.env`:

```bash
# === CONFIGURAÇÃO OBRIGATÓRIA ===

# Neo4j AuraDB (Grafo de Conhecimento)
NEO4J_URI=neo4j+s://YOUR_INSTANCE.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_secure_password

# Jira Integration (API v2)
JIRA_DOMAIN=your-company.atlassian.net
JIRA_EMAIL=your.email@company.com
JIRA_API_TOKEN=your_jira_api_token

# OpenRouter AI (Claude 3.5 Sonnet)
OPENROUTER_API_KEY=sk-or-v1-your-key-here

# === CONFIGURAÇÃO OPCIONAL ===

# OpenAI (para embeddings)
OPENAI_API_KEY=sk-your-openai-key

# Clockwork Pro (time tracking - opcional)
CLOCKWORK_API_KEY=your_clockwork_key

# Configurações de Desenvolvimento
NODE_ENV=development
LOG_LEVEL=info
```

### 3. Configuração Neo4j AuraDB

#### Criar Instância Neo4j:
1. Acesse [Neo4j AuraDB](https://console.neo4j.io/)
2. Crie nova instância (Tier gratuito disponível)
3. Anote credenciais de conexão
4. Configure no `.env`

#### Criar Índice Vetorial:
```cypher
-- Execute no Neo4j Browser
CREATE VECTOR INDEX mint_entity_embeddings_simple
FOR (n:MintEntity)
ON (n.embedding)
OPTIONS {
  indexConfig: {
    `vector.dimensions`: 3072,
    `vector.similarity_function`: 'cosine'
  }
};

-- Verificar criação
SHOW INDEXES;
```

### 4. Configuração Jira API

#### Criar Token API:
1. Acesse: `https://your-domain.atlassian.net/secure/ViewProfile.jspa`
2. Clique em "Security" → "Create and manage API tokens"
3. Crie novo token com nome "Jira AI Bot"
4. Copie token para `.env`

#### Testar Conexão:
```bash
npm run test:jira
# Deve mostrar: ✅ Jira connection successful
```

### 5. Configuração OpenRouter

#### Obter API Key:
1. Registre-se em [OpenRouter.ai](https://openrouter.ai/)
2. Gere API key
3. Configure no `.env`

#### Testar IA:
```bash
npm run test:ai
# Deve mostrar: ✅ AI service connected
```

## 🧠 Configuração MCP Memory

### Para Usuários Claude Code:

#### 1. Configurar Servidor Neo4j MCP Memory
```json
// .mcp.json (raiz do projeto)
{
  "neo4j-memory": {
    "type": "stdio",
    "command": "uvx",
    "args": [
      "mcp-neo4j-memory",
      "--db-url", "neo4j+s://YOUR_INSTANCE.databases.neo4j.io",
      "--username", "neo4j",
      "--password", "YOUR_PASSWORD"
    ]
  }
}
```

#### 2. Verificar Integração MCP
```bash
# No Claude Code, verificar servidores ativos
# Deve mostrar: neo4j-memory [ACTIVE]
```

## 📊 Ingestão Inicial de Dados

### 1. Listar Projetos Jira
```bash
npm run knowledge:list-projects
# Exibe todos os projetos disponíveis
```

### 2. Ingerir Projeto Específico
```bash
# Para um projeto específico (ex: DKA)
npm run knowledge:ingest DKA

# Aguarde conclusão (pode levar alguns minutos)
# ✅ Processed 150 issues for project DKA
```

### 3. Ingerir Todos os Projetos (Produção)
```bash
npm run knowledge:ingest-all
# ⚠️  Use apenas se tiver muitos créditos OpenAI/OpenRouter
# Pode processar milhares de issues
```

### 4. Verificar Ingestão
```bash
npm run knowledge:stats
# Exibe estatísticas do Neo4j
```

## 🚀 Executar o Sistema

### Modo Desenvolvimento
```bash
npm run dev
# Inicia servidor em modo desenvolvimento
# http://localhost:3000
```

### Modo Chatbot
```bash
npm run chat
# Inicia servidor chatbot com WebSockets
# http://localhost:3000 (interface de chat)
```

### Modo Produção (Build)
```bash
npm run build
npm start
```

## ✅ Verificação de Saúde

### Teste de Conectividade Completo
```bash
npm test
# Verifica todas as conexões:
# ✅ Neo4j connection successful
# ✅ Jira connection successful
# ✅ OpenRouter AI connected
# ✅ MCP Memory active
```

### Teste de API
```bash
# Teste endpoint principal
curl -X POST http://localhost:3000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Quantos issues tem o projeto DKA?"}'
```

### Verificar Dashboard de Saúde
```bash
# Health endpoint
curl http://localhost:3000/api/health | jq
```

## 🔧 Configurações Avançadas

### Configuração Mastra (Agentes)
```bash
# Variáveis opcionais para customização
MASTRA_AGENT_TEMPERATURE=0.1
MASTRA_MAX_TOKENS=4000
MASTRA_ROUTING_CONFIDENCE=0.85

# Agentes ativos (separados por vírgula)
ACTIVE_AGENTS=delivery-intelligence,risk-assessment,team-analysis,project-health,semantic-search
```

### Configuração de Performance
```bash
# Cache e Performance
CACHE_TTL=300  # 5 minutos
MAX_CONCURRENT_REQUESTS=10
REQUEST_TIMEOUT=30000  # 30 segundos

# Embeddings
EMBEDDING_BATCH_SIZE=50
SIMILARITY_THRESHOLD=0.7
```

### Configuração de Monitoramento
```bash
# Logging
LOG_LEVEL=info  # debug, info, warn, error
LOG_FORMAT=json  # json, pretty

# Métricas
ENABLE_METRICS=true
METRICS_PORT=9090
```

## 🚨 Solução de Problemas Comuns

### Erro: "Neo4j connection failed"
```bash
# 1. Verificar credenciais no .env
# 2. Testar conexão direta
npm run neo4j:test

# 3. Verificar firewall/VPN
# 4. Confirmar instância ativa no Neo4j Console
```

### Erro: "Jira API authentication failed"
```bash
# 1. Verificar token não expirado
# 2. Testar manualmente:
curl -H "Authorization: Basic $(echo -n email:token | base64)" \
  https://your-domain.atlassian.net/rest/api/2/myself
```

### Erro: "OpenRouter rate limit"
```bash
# 1. Verificar créditos em openrouter.ai
# 2. Reduzir batch size:
EMBEDDING_BATCH_SIZE=10

# 3. Aumentar delay entre requests:
REQUEST_DELAY=1000
```

### Erro: "MCP Memory not found"
```bash
# 1. Instalar servidor MCP:
uvx mcp-neo4j-memory --help

# 2. Verificar .mcp.json sintaxe
# 3. Reiniciar Claude Code
```

## 📈 Próximos Passos

### Após Configuração Básica:
1. **Ingerir Dados**: Execute ingestão de projetos principais
2. **Testar Agentes**: Experimente diferentes tipos de consultas
3. **Configurar Dashboards**: Configure métricas de monitoramento
4. **Treinamento**: Treine equipe nos comandos principais

### Configuração Avançada:
1. **Integração Slack**: Adicione bot ao Slack
2. **Alertas Automáticos**: Configure alertas por email
3. **Dashboards Personalizados**: Crie visualizações específicas
4. **Backup Automático**: Configure backup do Neo4j

---

## 📞 Suporte

### Recursos de Ajuda:
- **Logs**: `tail -f logs/app.log`
- **Health Check**: `http://localhost:3000/api/health`
- **Monitoring**: `http://localhost:3000/api/monitoring`
- **Neo4j Browser**: Acesse sua instância AuraDB

### Comandos Úteis:
```bash
npm run help           # Lista todos os comandos
npm run neo4j:query    # Interface de consulta interativa
npm run knowledge:stats # Estatísticas do grafo
npm run agents:test    # Teste dos agentes Mastra
```

---

**Configuração concluída! 🎉 Seu Jira AI Bot está pronto para uso.**