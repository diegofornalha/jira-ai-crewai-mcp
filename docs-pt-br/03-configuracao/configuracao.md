# 🚀 Jira AI Bot - Guia de Configuração Completo

## Visão Geral

O Jira AI Bot é um **sistema de inteligência de entrega baseado em TypeScript** que integra API Jira, banco de dados de grafo Neo4j e insights de IA para fornecer análises abrangentes de entrega e detecção de riscos.

## 🏗️ Arquitetura

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   API Jira      │    │   Serviços      │    │   Grafo Neo4j   │
│   Projetos      │───▶│   TypeScript    │───▶│   Banco de      │
│   Issues        │    │   Analytics     │    │   Dados         │
│   Sprints       │    │   Métricas      │    │   Conhecimento  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 Pré-requisitos

### Software Necessário
- **Node.js** 18+ e npm
- **Neo4j Aura** conta (ou instância local Neo4j)
- **Jira** conta com acesso API
- **TypeScript** (instalado via npm)

### Software Opcional
- **cypher-shell** (para gerenciamento direto do banco)
- **OpenRouter API** (para insights de IA)

## 🔧 Instalação e Configuração

### 1. Clonar e Instalar Dependências

```bash
# Clonar o repositório
git clone <repository-url>
cd "Jira AI bot"

# Instalar dependências
npm install
```

### 2. Configuração do Ambiente

Crie um arquivo `.env` no diretório raiz:

```bash
# Configuração Jira (Obrigatório)
JIRA_DOMAIN=sua-empresa.atlassian.net
JIRA_EMAIL=seu-email@empresa.com
JIRA_API_TOKEN=seu-token-api-jira

# Configuração Neo4j Aura (Obrigatório)
NEO4J_URI=neo4j+s://sua-instancia.databases.neo4j.io
NEO4J_USER=neo4j
NEO4J_PASSWORD=sua-senha-segura

# Opcional: Insights de IA
OPENROUTER_API_KEY=sua-chave-openrouter
OPENROUTER_MODEL=anthropic/claude-3.5-sonnet
```

### 3. Obter Token API Jira

1. Vá para [Configurações da Conta Atlassian](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Clique em "Create API token"
3. Copie o token para seu arquivo `.env`

### 4. Configurar Banco Neo4j Aura

1. Crie conta em [Neo4j Aura](https://neo4j.com/cloud/aura/)
2. Crie uma nova instância AuraDB Free
3. Copie detalhes de conexão para arquivo `.env`
4. **Importante**: Salve sua senha - ela não pode ser recuperada!

## 🧪 Testes e Validação

### Testes de Conexão

```bash
# Testar todas as conexões (Jira + Neo4j)
npm test

# Saída esperada:
# ✅ Configuração do Ambiente: 5/5 verificações aprovadas
# ✅ API Jira: Conectado com sucesso - Encontrou X projetos
# ✅ Banco Neo4j: Conectado com sucesso
# 🎉 Todos os testes de conexão aprovados!
```

### Configuração do Banco

```bash
# Inicializar estrutura do grafo de conhecimento
npm run init

# Saída esperada:
# 📊 Grafo inicializado com X nós de fundação
# ✅ Inicialização do Grafo de Conhecimento Completa!
```

## 🚀 Executando a Aplicação

### Modo de Desenvolvimento

```bash
# Executar com compilação em tempo real
npm run dev

# Saída esperada:
# 📊 Iniciando Sincronização de Dados Jira
# ✅ Processando X projetos
# 🎉 Sincronização Jira Concluída com Sucesso!
```

### Modo de Produção

```bash
# Compilar TypeScript para JavaScript
npm run build

# Executar build de produção
npm start
```

## 🗃️ Gerenciamento do Banco

### Comandos de Configuração

```bash
# Inicializar schema do banco (constraints e índices)
npm run neo4j:setup

# Carregar dados de exemplo para desenvolvimento/teste
npm run neo4j:sample

# Executar verificação abrangente de saúde
npm run neo4j:health
```

### Comandos de Monitoramento

```bash
# Obter estatísticas do banco
npm run neo4j:stats

# Executar consultas Cypher customizadas
npm run neo4j:query "MATCH (n) RETURN labels(n) as type, count(n) as count"

# Limpar todos os dados (⚠️ PERIGOSO - só dev!)
npm run neo4j:clear
```

## 🔍 Solução de Problemas

### Problemas Comuns

#### ❌ Erros de Conexão Falharam

**Problemas da API Jira:**
- Verifique se `JIRA_DOMAIN` não inclui `https://`
- Certifique-se de que o token API tem permissões corretas
- Verifique se a conta tem 2FA habilitado (pode afetar acesso API)

**Problemas de Conexão Neo4j:**
- Verifique formato da URI: `neo4j+s://instance-id.databases.neo4j.io`
- Certifique-se de que o banco está rodando (instâncias Aura pausam automaticamente)
- Verifique configurações de firewall se usando Neo4j local

#### ❌ Erros de Compilação TypeScript

```bash
# Limpar cache de build
npm run clean

# Reinstalar dependências
rm -rf node_modules package-lock.json
npm install

# Recompilar projeto
npm run build
```

#### ❌ Erros de Permissão

```bash
# Garantir permissões adequadas de arquivo
chmod +x src/neo4j-cli.ts

# Verificar permissões do Node.js para acesso a arquivos
node --version  # Deve ser 18+
```

### Validação do Ambiente

Execute o diagnóstico integrado:

```bash
npm test
```

Isso verificará:
- ✅ Configuração de variáveis de ambiente
- ✅ Conectividade e permissões da API Jira
- ✅ Conectividade do banco Neo4j
- ✅ Versões de software necessárias

## 📊 Exemplos de Uso

### Operações Básicas

```bash
# 1. Inicializar sistema
npm run init

# 2. Sincronizar dados Jira
npm run dev

# 3. Verificar saúde do banco
npm run neo4j:health

# 4. Ver métricas do projeto
npm run neo4j:query "
MATCH (p:Project)-[:HAS_METRICS]->(m:MetricSnapshot)
RETURN p.key as project, m.velocity as velocity, m.defectRate as defect_rate
ORDER BY m.timestamp DESC
"
```

### Analytics Avançados

```bash
# Obter utilização da equipe
npm run neo4j:query "
MATCH (tm:TeamMember)-[:ASSIGNED_TO]->(i:Issue)
WHERE i.status IN ['In Progress', 'To Do']
RETURN tm.displayName as member, count(i) as active_issues
ORDER BY active_issues DESC
"

# Análise de riscos
npm run neo4j:query "
MATCH (rp:RiskPattern)
RETURN rp.name as risk, rp.severity as severity, rp.mitigation as solution
ORDER BY rp.severity DESC
"
```

## 🔄 Fluxo de Desenvolvimento

### Sequência Recomendada

1. **Configuração**: `npm test` → `npm run init`
2. **Desenvolvimento**: `npm run dev` (sincronização iterativa)
3. **Monitoramento**: `npm run neo4j:health`
4. **Análise**: Consultas customizadas via `npm run neo4j:query`
5. **Produção**: `npm run build` → `npm start`

### Estrutura do Projeto

```
src/
├── types/index.ts              # Definições TypeScript abrangentes
├── services/                   # Serviços de lógica de negócios
│   ├── jira-service.ts         # Integração API Jira
│   ├── neo4j-service.ts        # Operações banco de grafo
│   └── metrics-service.ts      # Cálculos inteligência de entrega
├── utils/                      # Módulos utilitários
│   ├── config.ts              # Configuração de ambiente
│   ├── logger.ts              # Logging aprimorado
│   └── neo4j-cli.ts           # CLI gerenciamento banco
├── initialize-knowledge-graph.ts  # Configuração estrutura grafo
├── jira-sync.ts               # Aplicação sincronização principal
└── test-connection.ts         # Validação de conexão

neo4j/                         # Gerenciamento banco
├── scripts/                   # Scripts Cypher
│   ├── setup-database.cypher  # Inicialização schema
│   ├── health-check.cypher    # Diagnósticos abrangentes
│   ├── sample-data.cypher     # Dados teste desenvolvimento
│   └── clear-database.cypher  # Reset banco (cuidado!)
└── README.md                  # Documentação banco
```

## 🛡️ Melhores Práticas de Segurança

### Segurança do Ambiente
- Nunca faça commit de arquivos `.env` no controle de versão
- Use senhas fortes para Neo4j (12+ caracteres, maiúsculas/minúsculas, números, símbolos)
- Rotacione tokens API regularmente (trimestral recomendado)
- Use ambientes separados para dev/staging/produção

### Segurança de Rede
- Neo4j Aura usa criptografia TLS por padrão (`neo4j+s://`)
- API Jira usa HTTPS com autenticação por token
- Considere allowlist de IP para ambientes de produção
- Monitore uso da API e configure alertas para atividade incomum

### Privacidade de Dados
- Implemente políticas de retenção de dados
- Audite regularmente informações sensíveis armazenadas
- Considere compliance GDPR para usuários da UE
- Use classificação de dados para informações sensíveis do projeto

## 📈 Monitoramento e Manutenção

### Verificações Regulares de Saúde

```bash
# Rotina semanal de verificação de saúde
npm run neo4j:health
npm test
npm run neo4j:stats
```

### Monitoramento de Performance

- Monitorar uso de memória Node.js durante sincronizações
- Acompanhar performance de consulta Neo4j (`npm run neo4j:health` inclui métricas)
- Configurar alertas para operações de sincronização falhadas
- Monitorar limites de taxa da API Jira

### Estratégia de Backup

- **Neo4j Aura**: Backups automáticos incluídos
- **Config Ambiente**: Backup do template `.env` (sem secrets)
- **Scripts Customizados**: Controle de versão de todos os scripts do banco
- **Exportação de Dados**: Exportações regulares de insights críticos

## 🆘 Suporte e Recursos

### Documentação
- [Jira REST API](https://developer.atlassian.com/cloud/jira/platform/rest/)
- [Manual Neo4j Cypher](https://neo4j.com/docs/cypher-manual/current/)
- [Documentação Neo4j Aura](https://neo4j.com/docs/aura/)
- [Manual TypeScript](https://www.typescriptlang.org/docs/)

### Comunidade
- [Fórum Comunidade Neo4j](https://community.neo4j.com/)
- [Comunidade Desenvolvedor Atlassian](https://developer.atlassian.com/community/)
- [Discord TypeScript](https://discord.gg/typescript)

### Obtendo Ajuda

1. **Verificar Logs**: Todas as operações fornecem logging detalhado
2. **Executar Diagnósticos**: `npm test` fornece status abrangente
3. **Verificar Documentação**: Cada componente tem README detalhado
4. **Pesquisar Issues**: Verificar mensagens de erro contra problemas conhecidos

## 🎯 Próximos Passos

Após configuração bem-sucedida, explore estes recursos avançados:

1. **Métricas Customizadas**: Adicionar KPIs específicos do projeto em `src/services/metrics-service.ts`
2. **Padrões de Risco**: Definir regras customizadas de detecção de riscos na configuração do banco
3. **Insights Automatizados**: Integrar API OpenRouter para recomendações geradas por IA
4. **Dashboard**: Construir camada de visualização usando Neo4j Browser ou frontend customizado
5. **Notificações**: Configurar alertas Slack/email para problemas críticos

## 🏁 Conclusão

Você agora tem um **sistema de inteligência de entrega baseado em TypeScript** totalmente funcional que:

- ✅ **Monitora** projetos, issues e sprints Jira
- ✅ **Calcula** métricas de entrega (velocidade, tempo de ciclo, qualidade)
- ✅ **Detecta** riscos e fornece recomendações acionáveis
- ✅ **Armazena** insights em um grafo de conhecimento Neo4j sofisticado
- ✅ **Fornece** ferramentas abrangentes de gerenciamento de banco

O sistema está pronto para produção e escala com o crescimento da sua equipe!