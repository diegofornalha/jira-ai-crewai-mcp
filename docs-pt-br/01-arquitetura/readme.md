# Arquitetura do Sistema - Jira AI Bot

## 🎯 Visão Geral do Projeto

**Jira AI Bot** - Sistema inteligente de inteligência de entrega com foco no Neo4j, oferecendo insights alimentados por IA e busca semântica GraphRAG.

### Status Atual (Setembro de 2025)
- **Produção**: https://jira-ai-hlcakgjvu-notromrais-projects.vercel.app/
- **Arquitetura**: Neo4j-first com GraphRAG (migrado de Jira-first)
- **Banco de Dados**: 7,277 nós, 1,409 issues MintEntity, 11 projetos ativos
- **Idiomas**: Suporte para conteúdo em hebraico e inglês
- **Qualidade**: Zero erros TypeScript, cobertura de testes abrangente

### Stack Principal
- **Backend**: TypeScript, Node.js, Express.js
- **Banco de Dados**: Neo4j AuraDB com embeddings vetoriais (text-embedding-3-large, 3072 dimensões)
- **IA**: OpenRouter (Claude 3.5 Sonnet), Sistema de Agentes Mastra
- **Deploy**: Funções Serverless Vercel
- **Tempo Real**: WebSockets Socket.IO

## 🏗️ Arquitetura

### Fluxo de Dados Neo4j-First
```
Consulta do Usuário → Roteador Mastra-Lite (85% confiança)
    ↓
Neo4j GraphRAG (1,409 nós MintEntity)
    ↓
Busca de Similaridade Vetorial (índice mint_entity_embeddings_simple)
    ↓
Síntese de IA (Claude 3.5 Sonnet)
    ↓
Resposta Enriquecida com Conhecimento
```

### Estrutura do Projeto
```
src/
├── agents/           # Sistema de Agentes Mastra (6 agentes especializados)
├── services/         # Lógica de negócio principal
│   ├── neo4j-service.ts              # Operações básicas de grafo
│   ├── neo4j-query-service.ts        # Padrões de consulta aprimorados
│   ├── neo4j-graphrag-service.ts     # Embeddings vetoriais e busca semântica
│   ├── mint-knowledge-ingestion.ts   # Pipeline de ingestão multi-projeto
│   └── ai-service.ts                 # Integração OpenRouter AI
├── chatbot-server.ts # Servidor Express + Socket.IO
└── cli tools...      # Utilitários CLI variados

api/
├── query.ts          # Endpoint principal com roteamento Mastra
├── mastra-agent.ts   # Acesso direto ao sistema de agentes
├── health.ts         # Monitoramento de saúde do sistema
└── monitoring.ts     # Dashboard de métricas de desempenho

tests/
├── api/              # Testes de endpoint API
├── integration/      # Testes de integração
└── scripts/          # Utilitários de teste
```

## 🚀 Componentes Principais

### 1. Sistema de Agentes Mastra
- **Agentes Especializados**: 6 agentes focados em diferentes aspectos
- **Roteamento Inteligente**: 85% de confiança na classificação de intenções
- **Arquitetura Multi-Agente**: Colaboração entre agentes para tarefas complexas

### 2. Neo4j GraphRAG
- **Índice Vetorial**: mint_entity_embeddings_simple
- **Modelo**: text-embedding-3-large (3072 dimensões)
- **Similaridade**: Cosine similarity com pontuação híbrida
- **Limiar**: 0.7 pontuação mínima de similaridade

### 3. Pipeline de Ingestão
- **Projetos Ativos**: 11 projetos com contagens variadas de issues
- **Entidades**: 1,409 nós MintEntity
- **Relacionamentos**: Hierarquias de projetos, épicos e dependências
- **Embeddings**: Geração automática para busca semântica

## 🔧 Configuração do Ambiente

### Pré-requisitos
- Node.js ≥ 18.0.0
- Instância Neo4j AuraDB
- Acesso à API Jira
- Chave API OpenRouter

### Variáveis de Ambiente Necessárias
```bash
# Críticas para funcionalidade completa
JIRA_DOMAIN=your-domain.atlassian.net
JIRA_EMAIL=your@email.com
JIRA_API_TOKEN=your-token

NEO4J_URI=neo4j+s://instance.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password

OPENROUTER_API_KEY=your-key
OPENAI_API_KEY=your-key

# Melhorias opcionais
CLOCKWORK_API_KEY=time-tracking
# Nota: LibSQL não é mais usado - memória fornecida pelo Neo4j MCP Memory
```

## 📊 Métricas de Performance

### Desempenho Atual
- **Tempos de Resposta**: 350ms-11s (dependente da complexidade)
- **Taxa de Sucesso**: 100% para requisições válidas
- **Reconhecimento de Intenção**: 95% de precisão
- **Retenção de Contexto**: >90% memória de conversação
- **Busca Vetorial**: Limiar de similaridade 0.7+
- **Tamanho do Banco**: 7,277 nós, 1,409 MintEntities

## 🔄 Arquitetura de Memória

### Servidores MCP Configurados

#### Serena MCP (Ativo)
Assistente IDE com memória do projeto e navegação inteligente de código.
- **Memórias**: 32 memórias ativas de contexto do projeto
- **Recursos**: Busca de símbolos, documentação, contexto persistente

#### Neo4j MCP Memory (Ativo)
Memória de conversação com armazenamento em grafo.
- **Retenção de Contexto**: >90% entre sessões
- **Recursos**: Relacionamentos de entidades, busca semântica

## 🌐 Projetos em Produção

Projetos ativos com contagens variadas de issues:
- **BBW** - Workflows de backend
- **SHTRM** - Processamento de stream
- **AHW** - Hub de autenticação
- **DKA** - Backend Delek Motors
- **JOBS** - Sistema de processamento de jobs
- **AL** - Camada de analytics
- **ANA** - Plataforma de analytics
- **MAI** - Integração IA
- **SENSE8** - Aplicação mobile
- **BUA** - Analytics de negócio
- **RUS** - Localização russa (1,193 issues ativas)

## ✅ Conquistas Recentes (Setembro 2025)

1. **Migração Neo4j-First**: Transição completa da arquitetura Jira-first para Neo4j-first
2. **Criação de Índice Vetorial**: mint_entity_embeddings_simple com performance otimizada
3. **Atualização da Arquitetura de Memória**: Migração de LibSQL para Neo4j MCP Memory para compatibilidade serverless
4. **Validação em Produção**: Confirmação de todos os sistemas operacionais com dados reais
5. **Limpeza de Código**: 60% redução em duplicação, zero erros TypeScript

---

**Para documentação detalhada, consulte o diretório `docs-pt-br/`.**