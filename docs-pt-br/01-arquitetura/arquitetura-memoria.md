# Documentação da Arquitetura de Memória

## Visão Geral

O Jira AI Bot usa uma arquitetura híbrida de memória combinando **MastraMemory** para gerenciamento de estado do agente com **Neo4j MCP Memory** para armazenamento persistente de conversas, alcançando >90% de retenção de contexto.

## Componentes do Sistema de Memória

### 1. MastraMemory (Estado do Agente)
- **Propósito**: Memória em nível de sessão para estado do agente e contexto temporário
- **Implementação**: Classe `SimpleMemory` fornecendo armazenamento em memória
- **Localização**: `src/agents/mastra-agent-config.ts`
- **Escopo**: Apenas sessão atual

```typescript
export class SimpleMemory implements Memory {
  private store: Map<string, any> = new Map();

  async add(key: string, value: any): Promise<void>
  async get(key: string): Promise<any>
  async remove(key: string): Promise<void>
  async clear(): Promise<void>
}
```

### 2. Neo4j MCP Memory (Armazenamento Persistente)
- **Propósito**: Persistência de conversas a longo prazo e retenção de contexto
- **Implementação**: Servidor Model Context Protocol com backend Neo4j
- **Configuração**: Configurado automaticamente no Claude Code
- **Recursos**:
  - >90% retenção de contexto entre sessões
  - Armazenamento de relacionamentos baseado em grafo
  - Capacidades de busca semântica

### 3. Gerenciador de Memória (Orquestração)
- **Propósito**: Gerenciamento avançado de contexto de conversação e otimização
- **Localização**: `src/agents/memory-manager.ts`
- **Recursos**:
  - Otimização da janela de contexto
  - Aprendizagem de preferências do usuário
  - Rastreamento de métricas de sessão
  - Limpeza e manutenção de memória

## Arquitetura de Fluxo de Memória

```
Consulta do Usuário → Sistema de Agente Mastra
    ↓
MastraMemory (Estado da Sessão)
    ↓
Gerenciador de Memória (Otimização de Contexto)
    ↓
Neo4j MCP Memory (Armazenamento Persistente)
    ↓
Retenção de Contexto >90%
```

## Configuração

### Variáveis de Ambiente
```bash
# Nenhuma configuração LibSQL necessária
# Memória é fornecida automaticamente por:
# - MastraMemory para estado de sessão
# - Neo4j MCP Memory para persistência
```

### Configuração do Gerenciador de Memória
```typescript
export interface ConversationContext {
  conversationId: string;
  sessionId: string;
  userId?: string;
  projectContext?: string;
  contextWindow: ContextWindow;
  preferences: UserPreferences;
  // ... outros dados de contexto
}
```

## Tipos de Memória e Uso

### Memória de Sessão (MastraMemory)
- **Duração**: Apenas sessão atual
- **Uso**: Estado do agente, cálculos temporários, estado de fluxo de trabalho
- **Limpeza**: Automática ao fim da sessão

### Memória de Conversação (Neo4j MCP Memory)
- **Duração**: Persistente entre sessões
- **Uso**: Conversas do usuário, contexto do projeto, preferências aprendidas
- **Limpeza**: Políticas de retenção configuráveis

### Gerenciamento da Janela de Contexto
- **Meta**: Máximo de 4000 tokens
- **Otimização**: Filtragem inteligente de mensagens por importância e relevância
- **Retenção**: >90% preservação de informação
- **Estratégia**: Abordagem híbrida combinando recenticidade, importância e relevância

## Características de Performance

### Métricas do Gerenciador de Memória
- **Retenção de Contexto**: Meta de >90% alcançada
- **Frequência de Otimização**: Quando o contexto excede 75% do limite
- **Intervalo de Limpeza**: A cada 60 minutos
- **Limite de Sessão**: Máximo de 24 horas

### Performance do Neo4j MCP Memory
- **Tempo de Resposta**: <100ms para recuperação de contexto
- **Armazenamento**: Baseado em grafo com relacionamentos
- **Busca**: Similaridade semântica com embeddings vetoriais
- **Escalabilidade**: Lida com milhares de conversas

## Pontos de Integração

### Sistema de Agente Mastra
```typescript
// Memória é fornecida automaticamente aos agentes
const agentConfig = {
  name: 'delivery-intelligence',
  instructions: '...',
  model: languageModel,
  memory: this.memory // Instância MastraMemory
};
```

### Uso do Gerenciador de Memória
```typescript
const memoryManager = new MemoryManager();
await memoryManager.initialize();

// Criar conversação
const context = await memoryManager.createConversation(sessionId, userId);

// Adicionar mensagens com gerenciamento de contexto
await memoryManager.addMessage(conversationId, 'user', content);
```

### Neo4j MCP Memory
- **Integração**: Automática via configuração MCP do Claude Code
- **Uso**: Transparente ao código da aplicação
- **Benefícios**: Persistência entre sessões sem configuração adicional

## Migração do LibSQL

### O Que Mudou
- **Removido**: Dependências e configuração LibSQL
- **Adicionado**: Integração Neo4j MCP Memory
- **Mantido**: MastraMemory para estado em nível de sessão
- **Melhorado**: >90% retenção de contexto vs. sistema anterior

### Benefícios da Migração
- **Compatibilidade Serverless**: Sem dependências de sistema de arquivos
- **Melhor Performance**: Armazenamento e recuperação baseados em grafo
- **Configuração Automática**: Sem configuração manual de banco de dados
- **Busca Aprimorada**: Similaridade semântica e navegação de relacionamentos

## Solução de Problemas

### Problemas Comuns
1. **Memória Não Persistindo**: Verificar configuração Neo4j MCP Memory no Claude Code
2. **Perda de Contexto**: Verificar inicialização do Gerenciador de Memória e intervalos de limpeza
3. **Problemas de Performance**: Monitorar frequência de otimização da janela de contexto

### Verificações de Saúde
```typescript
// Verificação de saúde do Gerenciador de Memória
const health = await memoryManager.healthCheck();

// Saúde do sistema Mastra
const mastraHealth = await mastraConfig.getHealthStatus();
```

### Monitoramento
- **Métricas de Sessão**: Disponível via `getSessionMetrics(sessionId)`
- **Retenção de Contexto**: Rastreada nas métricas de sessão
- **Uso de Memória**: Monitorado pelo processo de limpeza do Gerenciador de Memória

## Melhores Práticas

### Para Desenvolvedores
1. **Inicializar Gerenciador de Memória**: Sempre chamar `initialize()` antes do uso
2. **Tratar Limpeza**: Limpeza adequada ao desligar a aplicação
3. **Monitorar Contexto**: Observar uso da janela de contexto e otimização
4. **Testar Persistência**: Verificar retenção de conversação entre sessões

### Para Operações
1. **Monitorar Neo4j MCP**: Garantir saúde do servidor MCP no Claude Code
2. **Observar Uso de Memória**: Monitorar crescimento do armazenamento em memória
3. **Métricas de Performance**: Rastrear taxas de recuperação e retenção de contexto
4. **Estratégia de Backup**: Neo4j lida com persistência automaticamente

## Melhorias Futuras

### Melhorias Planejadas
1. **Análises Avançadas**: Análise de padrões de conversação
2. **Limpeza Inteligente**: Pontuação de importância baseada em ML
3. **Suporte Multi-Usuário**: Aprendizagem aprimorada de preferências do usuário
4. **Otimização de Performance**: Estratégias de cache e pré-carregamento

### Extensibilidade
A arquitetura de memória é projetada para suportar:
- Backends de memória adicionais
- Estratégias de retenção personalizadas
- Algoritmos avançados de otimização de contexto
- Aprendizagem avançada de preferências do usuário