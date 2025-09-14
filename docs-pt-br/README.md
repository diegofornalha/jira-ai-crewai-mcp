# 📚 Documentação Jira AI CrewAI MCP - Edição Python

**Sistema inteligente de análise e gestão de projetos Jira com IA, GraphRAG e Multi-Agentes**

## 🚀 Arquitetura Atual: Python

Este projeto agora utiliza **exclusivamente Python** como linguagem principal, oferecendo:

- 🐍 **Python 3.9+** com tipagem moderna
- 🤖 **Claude Code SDK** com memória Neo4j MCP
- 🧠 **CrewAI** para orquestração de agentes
- 📊 **Neo4j GraphRAG** para inteligência de conhecimento
- 🎯 **Framework Jayrah** para Jira avançado
- 🚀 **FastAPI** para APIs REST e interface web de alta performance

## 📋 Documentação Principal Python

### 🏗️ Arquitetura e Implementação
- [**ARQUITETURA-PYTHON.md**](ARQUITETURA-PYTHON.md) - **Nova arquitetura completa do sistema Python**
- [**SERVICOS-PYTHON.md**](SERVICOS-PYTHON.md) - **Documentação dos serviços principais**
- [**FRAMEWORK-JAYRAH.md**](FRAMEWORK-JAYRAH.md) - **Framework completo para Jira**

## 📂 Documentação Original (Referência)

### 01 - Arquitetura 🏗️
Documentação sobre a arquitetura do sistema, componentes e design patterns.

- **[Arquitetura do Sistema](01-arquitetura/arquitetura-sistema.md)** - Visão geral da arquitetura
- **[Arquitetura de Memória](01-arquitetura/arquitetura-memoria.md)** - Sistema de memória com Neo4j MCP
- **[Arquitetura Neo4j DKA](01-arquitetura/arquitetura-neo4j-dka.md)** - Integração específica do projeto DKA
- **[Guia Backend Neo4j](01-arquitetura/guia-backend-neo4j.md)** - Implementação do backend
- **[Arquitetura GraphRAG Aprimorada](01-arquitetura/arquitetura-graphrag-aprimorada.md)** - Sistema de busca semântica

### 02 - Implementação 💻
Guias detalhados de implementação e desenvolvimento.

- **[Sistema Multi-Agentes Mastra](02-implementacao/sistema-multi-agentes-mastra.md)** - Implementação dos agentes
- **[Guia do Sistema Mastra](02-implementacao/guia-sistema-mastra.md)** - Configuração e uso
- **[Guia de Implementação GraphRAG](02-implementacao/guia-implementacao-graphrag.md)** - Implementação do GraphRAG
- **[Aprimoramentos Avançados Neo4j GraphRAG](02-implementacao/aprimoramentos-avancados-neo4j-graphrag.md)**
- **[Guia Consolidado DKA](02-implementacao/guia-consolidado-dka.md)** - Implementação completa DKA
- **[Sistema de Conhecimento DKA](02-implementacao/sistema-conhecimento-dka.md)** - Base de conhecimento

### 03 - Configuração ⚙️
Guias de instalação e configuração.

- **[Configuração Inicial](03-configuracao/configuracao-inicial.md)** - Setup do ambiente
- **[Configuração Serena MCP](03-configuracao/configuracao-serena-mcp.md)** - Integração com Claude Code
- **[Meta-Prompt Serena MCP](03-configuracao/meta-prompt-serena-mcp.md)** - Prompts otimizados

### 04 - Operações 🔧
Documentação operacional e solução de problemas.

- **[Guia de Solução de Problemas](04-operacoes/guia-solucao-problemas.md)** - Troubleshooting
- **[Resultados de Testes em Produção](04-operacoes/resultados-testes-producao.md)** - Validação do sistema

### 05 - Integração 🔌
APIs e integrações externas.

- **[API Text2Cypher](05-integracao/api-text2cypher.md)** - Conversão de texto para Cypher
- **[Integração Jira Timesheet](05-integracao/integracao-jira-timesheet.md)** - Sistema de timetracking
- **[Status de Integração Mastra](05-integracao/status-integracao-mastra.md)** - Estado atual das integrações

### 06 - Análises e Relatórios 📊
Relatórios de análise e otimização.

- **[Análise Abrangente do Sistema](06-analises/analise-abrangente-sistema.md)** - Análise completa
- **[Avaliação de Padrões de Design Agêntico](06-analises/avaliacao-padroes-design-agentico.md)** - Padrões de IA
- **[Relatório de Otimização](06-analises/relatorio-otimizacao.md)** - Melhorias de performance
- **[Status de Implementação GDS](06-analises/status-implementacao-gds.md)** - Graph Data Science
- **[Plano de Otimização Neo4j GDS](06-analises/plano-otimizacao-neo4j-gds.md)** - Roadmap de melhorias

### 07 - Guias e Referências 📖
Guias práticos e documentação de referência.

- **[Análise de Layout do Dashboard IA](07-guias/analise-layout-dashboard-ia.md)** - Interface do usuário
- **[User Stories DKA](07-guias/user-stories-dka.md)** - Casos de uso do projeto
- **[Exemplos Neo4j GraphRAG](07-guias/exemplos-neo4j-graphrag.md)** - Exemplos práticos
- **[Tarefas Consolidadas do Projeto](07-guias/tarefas-consolidadas-projeto.md)** - Roadmap
- **[Melhorias de Implementação DKA](07-guias/melhorias-implementacao-dka.md)** - Próximos passos

## 🚀 Início Rápido

1. **Configuração Inicial**: Comece pelo [Guia de Configuração](03-configuracao/configuracao-inicial.md)
2. **Entenda a Arquitetura**: Leia a [Arquitetura do Sistema](01-arquitetura/arquitetura-sistema.md)
3. **Implemente**: Siga os guias em [Implementação](02-implementacao/)
4. **Opere**: Use os guias de [Operações](04-operacoes/) para manutenção

## 📊 Status do Projeto

- **Versão**: 1.0.0 (Setembro 2025)
- **Ambiente**: Produção
- **Stack Principal**: TypeScript, Neo4j, GraphRAG, Mastra Agents
- **Deployment**: Vercel Serverless Functions
- **Database**: Neo4j AuraDB (7.277 nós, 1.409 MintEntities)

## 🔗 Links Úteis

- [Produção](https://jira-ai-hlcakgjvu-notromrais-projects.vercel.app/)
- [Repositório GitHub](https://github.com/seu-repo)
- [Neo4j Console](https://console.neo4j.io)

## 📝 Convenções

- **Idioma**: Português Brasileiro (PT-BR)
- **Formato**: Markdown
- **Organização**: Clusters temáticos numerados
- **Versionamento**: Seguindo SemVer

## 🤝 Contribuindo

Para contribuir com a documentação:
1. Mantenha a estrutura de clusters
2. Use português brasileiro
3. Inclua exemplos práticos
4. Atualize o índice quando adicionar novos documentos

---

*Documentação traduzida e organizada em Setembro 2025*