# Guia de Implementação GraphRAG

Este documento fornece um guia abrangente para a implementação Microsoft GraphRAG para inteligência de entrega Jira.

## Visão Geral

Nosso sistema GraphRAG (Graph Retrieval-Augmented Generation) transforma dados de projetos Jira em um grafo de conhecimento pesquisável que permite consultas inteligentes e geração de insights para equipes de entrega.

### Arquitetura

```
Issues Jira → Divisão de Texto → Extração de Entidades → Extração de Relacionamentos
    ↓
Detecção de Comunidades → Resumo de Comunidades → Armazenamento Neo4j
    ↓
Busca Global ← Interface de Consulta → Busca Local → Busca Híbrida
```

## Componentes Principais

### 🔧 Serviços Centrais

#### 1. Serviço GraphRAG (`src/services/graphrag/graphrag-service.ts`)
O orquestrador principal que coordena todas as operações GraphRAG:
- **Pipeline de Indexação**: Processamento completo de issues Jira
- **Interface de Busca**: Capacidades de busca global, local e híbrida
- **Monitoramento de Saúde**: Status do sistema e estatísticas
- **Configuração**: Configurações padrão Microsoft GraphRAG

#### 2. Divisor de Texto (`src/services/graphrag/indexing/text-chunker.ts`)
Processa conteúdo Jira em unidades de texto gerenciáveis:
- **Divisão Inteligente**: Chunks de 600 tokens com sobreposição de 100 tokens
- **Preservação de Sentenças**: Mantém limites semânticos
- **Análise Específica Jira**: Lida com estrutura e marcação de issues
- **Processamento em Lote**: Processamento eficiente de grandes datasets

#### 3. Extrator de Entidades (`src/services/graphrag/indexing/entity-extractor.ts`)
Identifica e extrai entidades de texto e dados estruturados:
- **Extração Estruturada**: Diretamente de campos Jira (projetos, usuários, componentes)
- **Extração LLM**: Reconhecimento de entidades com IA a partir de texto
- **Tipos de Entidade Jira**: 40+ tipos de entidade específicos para entrega
- **Fusão de Entidades**: Desduplicação e consolidação

#### 4. Extrator de Relacionamentos (`src/services/graphrag/indexing/relationship-extractor.ts`)
Mapeia conexões entre entidades:
- **Relacionamentos Estruturados**: A partir de links de issues e atribuições
- **Relacionamentos LLM**: Inferidos por IA a partir do conteúdo de texto
- **Cálculo de Peso**: Pontuação de relacionamento baseada em frequência
- **Tipos de Relacionamento Jira**: 25+ tipos de relacionamento focados em entrega

#### 5. Detector de Comunidades (`src/services/graphrag/indexing/community-detector.ts`)
Agrupa entidades relacionadas usando clustering Leiden:
- **Clustering Hierárquico**: 4 níveis de estrutura de comunidade
- **Resolução Configurável**: Granularidade de comunidade ajustável
- **Otimização de Tamanho**: Tamanhos de comunidade equilibrados (2-50 entidades)
- **Pontuação de Modularidade**: Medição de qualidade dos clusters

#### 6. Resumidor de Comunidades (`src/services/graphrag/indexing/community-summarizer.ts`)
Gera resumos inteligentes de comunidades de entidades:
- **Análise com IA**: Claude 3.5 Sonnet para insights profundos
- **Foco na Entrega**: Avaliação de riscos e recomendações de otimização
- **Sistema de Avaliação**: Pontuação de importância 1-10 com explicações
- **Descobertas Estruturadas**: Insights acionáveis e padrões

#### 7. Motor de Busca Global (`src/services/graphrag/querying/global-search.ts`)
Busca map-reduce através de relatórios de comunidade:
- **Seleção de Comunidade**: Top-K comunidades relevantes para consultas
- **Padrão Map-Reduce**: Análise paralela com síntese
- **Insights Holísticos**: Padrões e tendências em todo o sistema
- **Baseado em Evidências**: Citações específicas e dados de suporte

#### 8. Motor de Busca Local (`src/services/graphrag/querying/local-search.ts`)
Busca focada em entidades com expansão de grafo:
- **Seleção de Entidades**: Identificação de entidades baseada em relevância
- **Expansão de Subgrafo**: Exploração de vizinhança de entidades 2-hop
- **Montagem de Contexto**: Unidades de texto e relatórios de comunidade
- **Respostas Detalhadas**: Respostas específicas baseadas em entidades

## Instalação e Configuração

### Pré-requisitos
- Node.js 16+
- Neo4j 5.0+ (Aura recomendado)
- Chave API OpenRouter
- Acesso API Jira

### Início Rápido

1. **Inicializar o sistema**:
```bash
npm run graphrag:init
```

2. **Indexar seus dados Jira**:
```bash
# Indexar um projeto específico
npm run graphrag:index -- -p DKA -l 50

# Indexar todas as issues recentes
npm run graphrag:index -- --since 2024-01-01 -l 200
```

3. **Começar a consultar**:
```bash
# Sessão de consulta interativa
npm run graphrag:query

# Busca direta
npm run graphrag:search "Quais são nossos principais riscos de entrega?"
```

### Configuração

Configure variáveis de ambiente em `.env`:
```env
# Conexão Neo4j
NEO4J_URI=neo4j+s://your-instance.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password

# Serviços de IA
OPENROUTER_API_KEY=your-openrouter-key
OPENAI_API_KEY=your-openai-key

# API Jira
JIRA_DOMAIN=your-domain.atlassian.net
JIRA_EMAIL=your@email.com
JIRA_API_TOKEN=your-token
```

## Comandos CLI

### Gerenciamento do Sistema

```bash
# Verificar status do sistema
npm run graphrag:status

# Executar verificação de saúde
npm run graphrag:health

# Inicializar/resetar sistema
npm run graphrag:init --force
```

### Indexação de Dados

```bash
# Indexar projeto específico
npm run graphrag:index -- -p PROJECT_KEY -l 100

# Indexar issues recentes
npm run graphrag:index -- --since 2024-08-01 -l 50

# Indexar todos os dados disponíveis
npm run graphrag:index -- -l 1000
```

### Busca e Consulta

```bash
# Busca global (insights no nível de comunidade)
npm run graphrag:search "tendências de velocidade de entrega" -- -t global

# Busca local (detalhes no nível de entidade)
npm run graphrag:search "problemas de autenticação" -- -t local

# Busca híbrida (o melhor dos dois)
npm run graphrag:search "padrões de performance da equipe" -- -t hybrid

# Sessão de consulta interativa
npm run graphrag:query
```

### Manutenção

```bash
# Rollback de schema (destrutivo)
npm run graphrag:rollback -- --confirm

# Ver status detalhado
npm run graphrag:status -- --verbose
```

## Modelo de Dados

### Nós GraphRAG

#### GraphRAGEntity
```typescript
{
  id: string;           // Identificador único
  name: string;         // Nome de exibição
  type: string;         // Tipo de entidade (PROJECT, PERSON, BUG, etc.)
  description?: string; // Descrição gerada por IA ou estruturada
  sourceIds: string[];  // Referências de documento fonte
  textUnitIds: string[]; // Chunks de texto associados
  graphDegree?: number; // Contagem de conexões
  communityIds?: string[]; // Membros da comunidade
  rank?: number;        // Ranking de importância
  embedding?: number[]; // Vetor 3072-dim (text-embedding-3-large)
}
```

#### GraphRAGTextUnit
```typescript
{
  id: string;              // Identificador único do chunk
  text: string;            // Conteúdo de texto real
  tokenCount: number;      // Contagem de tokens para o chunk
  sourceDocumentId: string; // Referência do documento pai
  chunkIndex: number;      // Posição no documento
  embedding?: number[];    // Incorporação vetorial opcional
  extractedEntities?: string[]; // IDs de entidades encontradas no texto
}
```

#### GraphRAGCommunity
```typescript
{
  id: string;              // Identificador da comunidade
  title: string;           // Título gerado por IA
  level: number;           // Nível hierárquico (0-3)
  entityIds: string[];     // Entidades membros
  relationshipIds: string[]; // Relacionamentos internos
  size: number;            // Contagem de entidades
  rating?: number;         // Importância (1-10)
  summary?: string;        // Descrição breve
  fullContent?: string;    // Análise detalhada
  findings?: string[];     // Insights principais
}
```

### Relacionamentos

#### GraphRAGRelationship
```typescript
{
  id: string;              // Identificador do relacionamento
  sourceId: string;        // ID da entidade fonte
  targetId: string;        // ID da entidade alvo
  type: string;            // Tipo do relacionamento
  description?: string;    // Descrição do contexto
  weight: number;          // Força do relacionamento (0-1)
  sourceTextUnitIds: string[]; // Unidades de texto de suporte
  rank?: number;           // Ranking de importância
}
```

## Padrões de Busca

### Casos de Uso de Busca Global
Perfeito para perguntas de alto nível que requerem perspectiva de todo o sistema:
- "Quais são nossos principais gargalos de entrega?"
- "Como a velocidade da equipe está tendendo ao longo do tempo?"
- "Quais riscos a liderança deveria estar ciente?"
- "Quais componentes têm mais problemas de qualidade?"

### Casos de Uso de Busca Local
Ideal para perguntas específicas orientadas a detalhes:
- "Me fale sobre as dependências do módulo de autenticação"
- "Quem são os especialistas em otimização de performance React?"
- "O que está causando os atrasos no recurso de login?"
- "Como os problemas da API móvel estão relacionados?"

### Casos de Uso de Busca Híbrida
Melhor para perguntas complexas que requerem ambas as perspectivas:
- "Analise o impacto de nossas mudanças de arquitetura recentes"
- "Que padrões explicam nossas variações de velocidade de sprint?"
- "Como as atribuições da equipe afetam a qualidade da entrega?"
- "Qual é a relação entre dívida técnica e velocidade de entrega?"

## Considerações de Performance

### Performance de Indexação
- **Tamanho do Lote**: 25-50 issues por lote para throughput ótimo
- **Uso de Memória**: ~100MB por 1000 issues durante processamento
- **Tempo de Processamento**: ~2-3 segundos por issue (incluindo chamadas de IA)
- **Limites de Taxa**: Respeita limites de API OpenRouter/OpenAI

### Performance de Busca
- **Busca Global**: 5-15 segundos para consultas complexas
- **Busca Local**: 3-8 segundos com expansão de entidade
- **Busca Híbrida**: 8-20 segundos para análise abrangente
- **Cache**: Cache de resultados de consulta Neo4j para padrões repetidos

### Requisitos de Armazenamento
- **Unidades de Texto**: ~1KB por chunk, ~10 chunks por issue
- **Entidades**: ~500 bytes por entidade, ~15 entidades por issue
- **Relacionamentos**: ~200 bytes por relacionamento, ~20 por issue
- **Comunidades**: ~2KB por comunidade, ~1 comunidade por 10 entidades

## Solução de Problemas

### Problemas Comuns

#### "Índice vetorial não suportado"
- **Causa**: Versão Neo4j antiga ou configuração
- **Solução**: Atualize para Neo4j 5.11+ ou desabilite busca vetorial
- **Workaround**: Configure `DISABLE_VECTOR_SEARCH=true` no ambiente

#### "Limite de taxa da API OpenAI excedido"
- **Causa**: Alto uso de API durante indexação
- **Solução**: Reduza tamanho do lote ou adicione delays
- **Alternativa**: Use modelos de embedding locais

#### "Erros de alocação de memória"
- **Causa**: Processamento de dataset grande
- **Solução**: Aumente limite de memória Node.js
- **Comando**: `node --max-old-space-size=4096`

#### "Timeout de conexão Neo4j"
- **Causa**: Problemas de rede ou carga do banco
- **Solução**: Verifique conexão e aumente timeout
- **Config**: Atualize variável de ambiente `NEO4J_CONNECTION_TIMEOUT`

### Comandos de Debug

```bash
# Verificação de saúde detalhada
npm run graphrag:health

# Verificar componentes específicos
npm run graphrag:status -- --verbose

# Testar conexão Neo4j
npm run neo4j:health

# Ver estatísticas brutas
npm run neo4j:stats
```

## Configuração Avançada

### Opções de Configuração GraphRAG

```typescript
const customConfig = {
  chunking: {
    chunkSize: 800,          // Chunks maiores para mais contexto
    chunkOverlap: 150,       // Mais sobreposição para continuidade
  },
  extraction: {
    entityTypes: [...],      // Tipos de entidade customizados
    maxGleanings: 3,         // Mais rodadas de extração
  },
  clustering: {
    resolution: 1.2,         // Granularidade de comunidade mais fina
    maxCommunitySize: 75,    // Comunidades maiores
    levels: 5,               // Mais níveis hierárquicos
  },
  querying: {
    localSearchTextUnitTop: 30,    // Mais contexto de texto
    globalSearchCommunityTop: 15,  // Mais comunidades
  }
};
```

### Tipos de Entidade Customizados

Adicione entidades específicas do domínio à configuração de extração:

```typescript
const jiraEntityTypes = [
  // Jira Padrão
  'PROJECT', 'EPIC', 'STORY', 'TASK', 'BUG',

  // Equipe & Processo
  'PERSON', 'TEAM', 'ROLE', 'PROCESS', 'WORKFLOW',

  // Técnico
  'COMPONENT', 'SERVICE', 'API', 'DATABASE', 'INTEGRATION',

  // Qualidade & Risco
  'RISK', 'IMPEDIMENT', 'TECHNICAL_DEBT', 'QUALITY_GATE',

  // Entidades de Domínio Customizadas
  'CUSTOMER_SEGMENT', 'FEATURE_FLAG', 'DEPLOYMENT_ENVIRONMENT'
];
```

## Exemplos de Integração

### Integração com Chatbot

```typescript
import GraphRAGService from './services/graphrag/graphrag-service';

const graphragService = new GraphRAGService();

async function handleUserQuery(query: string) {
  const result = await graphragService.hybridSearch(query);
  return result.synthesized;
}
```

### Endpoint de API

```typescript
app.post('/api/graphrag/search', async (req, res) => {
  try {
    const { query, searchType = 'hybrid' } = req.body;

    let result;
    switch (searchType) {
      case 'global':
        result = await graphragService.globalSearch(query);
        break;
      case 'local':
        result = await graphragService.localSearch(query);
        break;
      default:
        result = await graphragService.hybridSearch(query);
    }

    res.json({ success: true, result });
  } catch (error) {
    res.status(500).json({ success: false, error: error.message });
  }
});
```

### Indexação Agendada

```typescript
import cron from 'node-cron';

// Indexação incremental diária às 2h
cron.schedule('0 2 * * *', async () => {
  const yesterday = new Date(Date.now() - 24 * 60 * 60 * 1000)
    .toISOString().split('T')[0];

  const jqlQuery = `updated >= "${yesterday}" ORDER BY updated DESC`;
  const issues = await jiraService.searchIssues(jqlQuery, 500);

  if (issues.length > 0) {
    await graphragService.indexJiraIssues(issues);
    logger.info(`Indexed ${issues.length} updated issues`);
  }
});
```

## Monitoramento e Métricas

### Métricas Principais para Acompanhar

1. **Qualidade de Dados**
   - Precisão de extração de entidades
   - Precisão de relacionamentos
   - Pontuações de coerência de comunidade
   - Relevância dos resultados de busca

2. **Performance do Sistema**
   - Throughput de indexação (issues/hora)
   - Tempos de resposta de consulta
   - Padrões de uso de memória
   - Consumo de limite de taxa de API

3. **Análises de Uso**
   - Frequência e padrões de consulta
   - Taxas de sucesso de busca
   - Métricas de engajamento do usuário
   - Taxas de adoção de recursos

### Monitoramento de Saúde

```bash
# Verificações automatizadas de saúde
npm run graphrag:health

# Estatísticas detalhadas
npm run graphrag:status

# Métricas específicas do Neo4j
npm run neo4j:stats
```

## Melhores Práticas

### Qualidade de Dados
1. **Reindexação Regular**: Reindexação completa mensal, incremental diária
2. **Validação de Entidades**: Revisar entidades extraídas para precisão
3. **Poda de Comunidades**: Remover comunidades de baixa qualidade ou desatualizadas
4. **Auditoria de Relacionamentos**: Verificar relacionamentos de alto peso

### Otimização de Performance
1. **Processamento em Lote**: Processar dados em tamanhos de lote apropriados
2. **Atualizações Incrementais**: Processar apenas dados alterados quando possível
3. **Cache de Consultas**: Cache de padrões de consulta frequentes
4. **Manutenção de Índices**: Otimização regular de índices Neo4j

### Qualidade de Busca
1. **Refinamento de Consulta**: Use perguntas específicas e bem formadas
2. **Consciência de Contexto**: Aproveite histórico de conversação
3. **Validação de Resultados**: Verifique insights importantes
4. **Loops de Feedback**: Incorpore feedback do usuário para melhorias

## Melhorias Futuras

### Recursos Planejados
- **Indexação em Tempo Real**: Atualizações ao vivo baseadas em WebSocket
- **Embeddings Customizados**: Modelos de embedding específicos do domínio
- **Análises Avançadas**: Análise de tendências e previsão
- **Suporte Multi-tenant**: Grafos de conhecimento isolados por organização
- **Explorador Visual de Grafo**: Visualização interativa de grafo
- **Gateway de API**: API RESTful para integrações externas

### Áreas de Pesquisa
- **Grafos Temporais**: Modelagem de relacionamento consciente do tempo
- **Inferência Causal**: Detecção de relacionamento causa-efeito
- **Detecção de Anomalias**: Identificação de padrões incomuns
- **Modelagem Preditiva**: Previsão de resultados de entrega
- **Ligação Cross-Domain**: Integração com outras fontes de dados

## Suporte e Recursos

### Documentação
- [Guia Neo4j GraphRAG](./Neo4j-DKA-Architecture.md)
- [Guia de Integração Jira](./DKA-KNOWLEDGE-SYSTEM-GUIDE.md)
- [Referência da API](./api-documentation.md)

### Comunidade
- GitHub Issues para relatórios de bugs
- Discussões para solicitações de recursos
- Canal Slack para suporte em tempo real

### Serviços Profissionais
- Desenvolvimento de tipos de entidade customizados
- Consultoria de otimização de performance
- Suporte de integração avançada
- Serviços de treinamento e onboarding

---

**Última Atualização**: 31 de agosto de 2025
**Versão**: 1.0.0
**Colaboradores**: Equipe de Inteligência de Entrega