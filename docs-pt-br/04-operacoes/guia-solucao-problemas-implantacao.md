# Guia de Solução de Problemas de Implantação

**Última Atualização**: 4 de Setembro de 2025
**Versão**: 1.0.0
**Para**: Implantação em Produção do Jira AI Bot

## 🚨 Diagnósticos Rápidos

### Verificações de Saúde Imediatas
```bash
# 1. Testar todas as conexões
npm test

# 2. Verificar saúde da API
curl https://seu-dominio.vercel.app/api/health

# 3. Verificar build
npm run build

# 4. Verificar variáveis de ambiente
npm run check-env  # Se disponível
```

### Indicadores de Status
- ✅ **Saudável**: Todos os serviços respondendo, conexões estabelecidas
- ⚠️ **Degradado**: Alguns serviços lentos ou problemas intermitentes
- ❌ **Crítico**: Serviços principais fora ou funcionalidade principal quebrada

---

## 🔧 Problemas Comuns e Soluções

### 1. Falhas de Implantação

#### Problema: Build Falha no Vercel
```
Error: TypeScript compilation errors
```

**Causa Raiz**: Problemas de configuração TypeScript ou dependências

**Solução**:
```bash
# Verificação local
npm run build
npm run lint
npm run typecheck  # Se disponível

# Verificar dependências faltantes
npm install

# Verificar se tsconfig.json exclui caminhos problemáticos
# Deve excluir: "src/agents/**/*" (se contém erros)
```

**Prevenção**: Sempre executar `npm run build` localmente antes de implantar

#### Problema: Timeout de Função (504 Gateway Timeout)
```
Error: Function execution timeout after 10s
```

**Causa Raiz**: Função serverless excede limites de tempo

**Solução**:
```javascript
// Em vercel.json, aumentar timeout
{
  "functions": {
    "api/**/*.ts": {
      "maxDuration": 30
    }
  }
}
```

**Alternativa**: Implementar streaming de requisição ou processamento assíncrono

#### Problema: Limite de Memória Excedido
```
Error: Function invocation exceeded memory limit
```

**Causa Raiz**: Processamento de dados grandes ou vazamentos de memória

**Solução**:
```bash
# Verificar uso de memória nos logs
vercel logs [deployment-url]

# Otimizar uso de memória
# - Implementar paginação para consultas grandes
# - Usar respostas em streaming
# - Limpar referências de objetos
```

### 2. Problemas de Variáveis de Ambiente

#### Problema: Variáveis de Ambiente Faltando
```
Error: Cannot read environment variable 'NEO4J_URI'
```

**Diagnóstico**:
```bash
# Verificar variáveis de ambiente do Vercel
vercel env ls

# Verificar ambiente local
cat .env | grep NEO4J_URI
```

**Solução**:
```bash
# Adicionar variáveis faltantes
vercel env add NEO4J_URI
vercel env add JIRA_API_TOKEN
vercel env add OPENROUTER_API_KEY

# Verificar se deployment tem variáveis
vercel env pull .env.vercel
```

**Checklist de Variáveis Obrigatórias**:
- ✅ `NEO4J_URI` - Conexão com banco de dados
- ✅ `NEO4J_USER` - Nome de usuário do banco
- ✅ `NEO4J_PASSWORD` - Senha do banco
- ✅ `JIRA_DOMAIN` - URL da instância Jira
- ✅ `JIRA_EMAIL` - Autenticação Jira
- ✅ `JIRA_API_TOKEN` - Acesso à API Jira
- ✅ `OPENROUTER_API_KEY` - Acesso ao serviço de IA

#### Problema: Erros de Formato de Variável de Ambiente
```
Error: Invalid NEO4J_URI format
```

**Formatos Comuns**:
```bash
# ✅ Formatos corretos
NEO4J_URI=neo4j+s://instance.databases.neo4j.io
JIRA_DOMAIN=company.atlassian.net
JIRA_EMAIL=user@company.com

# ❌ Erros comuns
NEO4J_URI=neo4j://localhost:7687  # Faltando +s para Aura
JIRA_DOMAIN=https://company.atlassian.net  # Não incluir https://
```

### 3. Problemas de Conexão com Banco de Dados

#### Problema: Conexão Neo4j Recusada
```
Error: Failed to establish connection to Neo4j
```

**Passos de Diagnóstico**:
```bash
# 1. Testar conexão localmente
npm run neo4j:health

# 2. Verificar credenciais
npm run neo4j:query "MATCH (n) RETURN count(n) as total"

# 3. Verificar conectividade de rede
curl -I https://5acbc739.databases.neo4j.io:7473
```

**Soluções Comuns**:
- **Firewall**: Garantir que Neo4j Aura permite conexões de IPs do Vercel
- **Credenciais**: Verificar se usuário/senha estão corretos e não expiraram
- **Formato URI**: Deve usar `neo4j+s://` para conexões Aura
- **Status do Banco**: Verificar console Neo4j Aura para saúde do banco

#### Problema: Problemas de Performance de Consulta
```
Error: Query timeout after 30s
```

**Passos de Otimização**:
```bash
# 1. Verificar performance da consulta
npm run neo4j:query "PROFILE MATCH (n) RETURN n LIMIT 10"

# 2. Verificar se índices existem
npm run neo4j:query "SHOW INDEXES"

# 3. Verificar tamanho do banco
npm run neo4j:query "MATCH (n) RETURN count(n) as nodes, labels(n) as types"
```

**Ajuste de Performance**:
- Adicionar índices para propriedades consultadas frequentemente
- Usar cláusulas `LIMIT` para conjuntos de resultados grandes
- Implementar paginação de consultas
- Considerar cache de consultas para operações repetidas

### 4. Problemas de Integração de API

#### Problema: Falhas de Autenticação da API Jira
```
Error: 401 Unauthorized - Invalid Jira credentials
```

**Passos de Verificação**:
```bash
# 1. Testar conexão Jira
curl -u "email@company.com:API_TOKEN" \
  "https://company.atlassian.net/rest/api/3/myself"

# 2. Verificar permissões do token
# - Permissão Browse Projects necessária
# - Permissão Read Issues necessária
```

**Problemas Comuns**:
- **Formato do Email**: Deve corresponder exatamente ao email da conta Jira
- **Expiração do Token**: Tokens API podem expirar, gerar novo
- **Permissões**: Token deve ter permissões suficientes no projeto
- **Formato do Domínio**: Não incluir `https://` em `JIRA_DOMAIN`

#### Problema: Falhas da API OpenRouter
```
Error: 403 Forbidden - OpenRouter API key invalid
```

**Diagnóstico**:
```bash
# Testar chave API diretamente
curl -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  "https://openrouter.ai/api/v1/models"
```

**Soluções**:
- Verificar se formato da chave API começa com `sk-or-v1-`
- Verificar créditos da conta e limites de uso
- Garantir permissões do modelo (acesso ao claude-3-5-sonnet)

### 5. Problemas de Performance e Memória

#### Problema: Tempos de Resposta Lentos
```
Warning: API response time >10 seconds
```

**Análise de Performance**:
```bash
# 1. Verificar dashboard de monitoramento
curl https://seu-dominio.vercel.app/api/monitoring

# 2. Analisar frequência de cold start
# Cold starts tipicamente adicionam 2-5 segundos

# 3. Revisar complexidade das consultas
# Consultas Neo4j complexas podem adicionar tempo significativo
```

**Estratégias de Otimização**:
```javascript
// 1. Implementar streaming de resposta
export default async function handler(req, res) {
  res.writeHead(200, {
    'Content-Type': 'application/json',
    'Transfer-Encoding': 'chunked'
  });

  // Enviar respostas parciais conforme dados ficam disponíveis
  res.write(JSON.stringify({ status: 'processing' }));
  // ... processar dados ...
  res.end(JSON.stringify({ result: data }));
}

// 2. Adicionar cache de requisições
const cache = new Map();
const cacheKey = JSON.stringify(query);
if (cache.has(cacheKey)) {
  return cache.get(cacheKey);
}
```

#### Problema: Picos de Uso de Memória
```
Error: JavaScript heap out of memory
```

**Otimização de Memória**:
```javascript
// 1. Implementar paginação para consultas grandes
const PAGE_SIZE = 100;
async function processLargeDataset(query) {
  let offset = 0;
  while (true) {
    const batch = await fetchBatch(query, offset, PAGE_SIZE);
    if (batch.length === 0) break;

    await processBatch(batch);
    offset += PAGE_SIZE;

    // Forçar coleta de lixo entre lotes
    if (global.gc) global.gc();
  }
}

// 2. Streaming de respostas ao invés de buffer
async function streamResults(query, res) {
  const stream = neo4j.session().readTransaction(tx =>
    tx.run(query).stream()
  );

  stream.on('data', record => {
    res.write(JSON.stringify(record) + '\n');
  });
}
```

### 6. Problemas Específicos do Vercel

#### Problema: Cold Starts de Função
```
Warning: Initial request takes 5+ seconds
```

**Estratégias de Mitigação**:
```javascript
// 1. Implementar pooling de conexão
let neo4jDriver = null;
export function getNeo4jDriver() {
  if (!neo4jDriver) {
    neo4jDriver = neo4j.driver(
      process.env.NEO4J_URI!,
      neo4j.auth.basic(process.env.NEO4J_USER!, process.env.NEO4J_PASSWORD!),
      { maxConnectionPoolSize: 10 }
    );
  }
  return neo4jDriver;
}

// 2. Pré-aquecer funções com requisições agendadas
// Adicionar ao vercel.json:
{
  "crons": [{
    "path": "/api/health",
    "schedule": "*/5 * * * *"
  }]
}
```

#### Problema: Problemas de Região/Edge Function
```
Error: Function failed in specific regions
```

**Solução**:
```json
// Em vercel.json - especificar regiões
{
  "functions": {
    "api/**/*.ts": {
      "regions": ["iad1", "sfo1", "fra1"]
    }
  }
}
```

### 7. Problemas de Frontend/UI

#### Problema: Erros CORS no Navegador
```
Error: CORS policy blocks request
```

**Solução**:
```javascript
// Em handlers da API, adicionar headers CORS
export default async function handler(req, res) {
  // Lidar com requisições preflight
  if (req.method === 'OPTIONS') {
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'GET, POST, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization');
    res.status(200).end();
    return;
  }

  // Definir headers CORS para todas as respostas
  res.setHeader('Access-Control-Allow-Origin', '*');

  // ... resto do handler
}
```

#### Problema: Falhas de Conexão WebSocket
```
Error: WebSocket connection failed
```

**Diagnóstico**:
- Vercel não suporta conexões WebSocket persistentes
- Socket.IO pode reverter para modo polling
- Verificar se cliente Socket.IO está configurado corretamente

**Solução**: Implementar atualizações em tempo real baseadas em polling ou usar Vercel Edge Functions com suporte WebSocket.

---

## 🛠️ Ferramentas e Comandos de Diagnóstico

### Comandos de Diagnóstico Integrados

```bash
# Teste de conexão
npm test                    # Testar todas as conexões
npm run neo4j:health       # Testar conexão Neo4j
npm run neo4j:stats        # Estatísticas do banco

# Diagnósticos de desenvolvimento
npm run build              # Verificar compilação TypeScript
npm run lint              # Verificar qualidade do código
npm run dev               # Servidor de desenvolvimento local

# Teste do sistema de conhecimento
npm run knowledge:stats    # Estatísticas do grafo
npm run knowledge:list-projects  # Projetos disponíveis
```

### Scripts de Teste Manual

```bash
# Testar endpoints da API
curl -X POST https://seu-dominio.vercel.app/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Mostrar issues recentes"}'

# Testar endpoint de saúde
curl https://seu-dominio.vercel.app/api/health

# Testar dashboard de monitoramento
curl https://seu-dominio.vercel.app/api/monitoring
```

### Análise de Logs

```bash
# Ver logs de função do Vercel
vercel logs [deployment-url]

# Filtrar por função
vercel logs --follow [deployment-url]

# Ver período específico
vercel logs --since 1h [deployment-url]
```

---

## 📋 Checklist Pré-implantação

### Verificações de Qualidade do Código
- [ ] `npm run build` completa sem erros
- [ ] `npm run lint` passa (se disponível)
- [ ] `npm test` todas as conexões bem-sucedidas
- [ ] Todos os erros de compilação TypeScript resolvidos

### Configuração de Ambiente
- [ ] Todas as variáveis de ambiente obrigatórias definidas no Vercel
- [ ] Conexões de banco de dados testadas e funcionando
- [ ] Chaves API válidas e com permissões necessárias
- [ ] Sem segredos hardcoded no código

### Validação de Performance
- [ ] Testes locais mostram tempos de resposta aceitáveis
- [ ] Uso de memória razoável para carga esperada
- [ ] Consultas de banco otimizadas com índices apropriados
- [ ] Conjuntos de resultados grandes paginados adequadamente

### Prontidão para Produção
- [ ] Endpoints de saúde respondendo corretamente
- [ ] Tratamento de erros implementado para todas as chamadas de serviço externo
- [ ] Logging configurado para troubleshooting em produção
- [ ] Dashboard de monitoramento acessível

---

## 🚨 Resposta de Emergência

### Serviço Crítico Fora

1. **Ações Imediatas**:
   ```bash
   # Verificar saúde do serviço
   curl https://seu-dominio.vercel.app/api/health

   # Verificar status de deployment do Vercel
   vercel ls

   # Ver logs recentes
   vercel logs --follow
   ```

2. **Rollback Rápido**:
   ```bash
   # Encontrar deployment anterior funcionando
   vercel ls

   # Promover deployment anterior
   vercel promote [previous-deployment-url]
   ```

3. **Comunicação de Status do Serviço**:
   - Atualizar página de status/dashboard de monitoramento
   - Notificar usuários sobre interrupção do serviço
   - Fornecer ETA para resolução

### Conexão com Banco de Dados Perdida

1. **Resposta Imediata**:
   ```bash
   # Verificar status do Neo4j Aura
   # Visitar: console.neo4j.io

   # Testar conexão com credenciais
   npm run neo4j:health

   # Verificar variáveis de ambiente
   vercel env ls
   ```

2. **Fallback Temporário**:
   - Habilitar modo de resposta em cache se disponível
   - Mudar para modo somente leitura para preservar dados
   - Exibir mensagem de manutenção aos usuários

---

## 📞 Escalação de Suporte

### Quando Escalar
- Banco de dados completamente inacessível por >15 minutos
- Múltiplas integrações de API falhando simultaneamente
- Problemas de memória/performance causando timeouts generalizados
- Erros relacionados à segurança ou atividade suspeita

### Informações de Escalação a Fornecer
- URL e timestamp do deployment
- Mensagens de erro e stack traces
- Configuração de ambiente (sem dados sensíveis)
- Mudanças recentes feitas no código ou configuração
- Avaliação de impacto (usuários afetados, funcionalidade perdida)

---

## 📝 Template de Log de Troubleshooting

```markdown
## Relatório de Problema: [Data/Hora]

### Descrição do Problema
- **Sintomas**:
- **Mensagens de Erro**:
- **Componentes Afetados**:

### Detalhes do Ambiente
- **URL do Deployment**:
- **Região da Função Vercel**:
- **Último Deployment Bem-sucedido**:

### Resultados de Diagnóstico
- **Verificação de Saúde da API**: [ ] Passou / [ ] Falhou
- **Conexão com Banco de Dados**: [ ] Passou / [ ] Falhou
- **APIs Externas**: [ ] Passou / [ ] Falhou

### Passos de Resolução Tomados
1.
2.
3.

### Resultado
- **Status**: [ ] Resolvido / [ ] Em Andamento
- **Causa Raiz**:
- **Prevenção**:
```

---

**Precisa de ajuda adicional?** Verifique a [documentação de Arquitetura do Sistema](../architecture/SYSTEM-ARCHITECTURE.md) ou revise [Arquitetura de Memória](../architecture/MEMORY-ARCHITECTURE.md) para orientação específica do sistema.