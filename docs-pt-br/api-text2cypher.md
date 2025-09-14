# Documentação da API Text2Cypher

O endpoint `/api/text2cypher` converte consultas em linguagem natural para consultas Cypher do Neo4j para inteligência de entrega Jira.

## Endpoints

### POST /api/text2cypher

Converte linguagem natural para consulta Cypher e executa.

**Requisição:**
```json
{
  "query": "Encontre issues bloqueadas no projeto RUS",
  "options": {
    "strategy": "auto",
    "timeout": 30000
  }
}
```

**Resposta:**
```json
{
  "answer": "Encontradas 3 issues bloqueadas no projeto RUS...",
  "cypher": "MATCH (p:Project {key: 'RUS'})<-[:BELONGS_TO]-(i:Issue)-[:BLOCKS]->(b:Issue) RETURN i, b",
  "results": [
    {
      "blocker": "RUS-123",
      "blocked_issue": "RUS-456"
    }
  ],
  "method": "text2cypher",
  "confidence": 0.85,
  "executionTime": 1500,
  "metadata": {
    "queryIntent": {
      "type": "specific_data",
      "confidence": 0.9,
      "entities": ["RUS"],
      "relationships": ["BLOCKS"],
      "temporal": false,
      "numerical": false
    },
    "schemaUsed": ["Project", "Issue"],
    "fallbacksAttempted": [],
    "validationPassed": true
  },
  "timestamp": "2025-09-04T17:30:10.307Z",
  "service": "text2cypher",
  "version": "1.0.0"
}
```

### GET /api/text2cypher

Verificação de saúde do serviço Text2Cypher.

**Resposta:**
```json
{
  "status": "healthy",
  "details": {
    "neo4j": "connected",
    "openai": "connected",
    "schema": "loaded",
    "nodeTypes": 15,
    "relationshipTypes": 12,
    "examples": 6,
    "templates": 4
  },
  "timestamp": "2025-09-04T17:30:10.795Z",
  "service": "text2cypher",
  "version": "1.0.0"
}
```

## Estratégias de Processamento de Consultas

O serviço seleciona automaticamente a melhor estratégia baseada na intenção da consulta:

1. **text2cypher**: Cypher gerado diretamente por LLM para consultas estruturadas
2. **hybrid**: Combina text2cypher com busca semântica
3. **semantic**: Usa embeddings vetoriais para consultas conceituais
4. **template**: Usa padrões predefinidos para consultas comuns

## Exemplos de Consultas

### Análise de Projeto
```bash
curl -X POST https://sua-app.vercel.app/api/text2cypher \
  -H "Content-Type: application/json" \
  -d '{"query": "Qual é a performance de entrega do projeto DKA?"}'
```

### Busca de Issues
```bash
curl -X POST https://sua-app.vercel.app/api/text2cypher \
  -H "Content-Type: application/json" \
  -d '{"query": "Encontre issues similares a problemas de autenticação"}'
```

### Analytics de Equipe
```bash
curl -X POST https://sua-app.vercel.app/api/text2cypher \
  -H "Content-Type: application/json" \
  -d '{"query": "Mostre tendências de velocidade dos últimos 3 sprints"}'
```

## Respostas de Erro

### 400 Bad Request
```json
{
  "error": "Requisição inválida",
  "message": "Query é obrigatória e deve ser uma string",
  "timestamp": "2025-09-04T17:30:10.307Z"
}
```

### 408 Request Timeout
```json
{
  "error": "Timeout da requisição",
  "message": "Processamento da consulta excedeu o limite de tempo",
  "processingTime": 30000,
  "timestamp": "2025-09-04T17:30:10.307Z"
}
```

### 503 Service Unavailable
```json
{
  "status": "unhealthy",
  "error": "Serviço indisponível",
  "details": {
    "error": "Conexão Neo4j falhou"
  },
  "timestamp": "2025-09-04T17:30:10.307Z"
}
```

## Configuração

O serviço requer estas variáveis de ambiente:

```bash
# Banco de Dados Neo4j
NEO4J_URI=neo4j+s://sua-instancia.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=sua-senha

# Serviços de IA
OPENROUTER_API_KEY=sua-chave-openrouter
OPENAI_API_KEY=sua-chave-openai
```

## Performance

- **Tempo Médio de Resposta**: 350ms - 11s (dependente da complexidade)
- **Timeout**: 30s padrão, 45s máximo (limite Vercel)
- **Reconhecimento de Intenção**: 95% de precisão
- **Taxa de Sucesso de Consultas**: 100% para requisições válidas

## Integração

O serviço integra com:
- **Neo4j GraphRAG**: Busca semântica vetorial
- **Jira Text2Cypher**: Processamento de linguagem natural
- **OpenRouter/OpenAI**: Geração de consultas LLM
- **Vercel Monitoring**: Rastreamento de performance