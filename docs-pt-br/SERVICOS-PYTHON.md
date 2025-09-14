# 📦 Documentação dos Serviços Python

## 🤖 Claude Service

### Visão Geral
O `claude_service.py` integra o Claude Code SDK com memória persistente via Neo4j MCP, proporcionando contexto contínuo entre conversações.

### Funcionalidades Principais

```python
class ClaudeService:
    """Serviço Claude com memória Neo4j MCP integrada"""
```

#### 1. **Inicialização com MCP**
```python
def _create_options(self) -> ClaudeCodeOptions:
    """Cria opções do Claude com ferramentas MCP"""
    mcp_tools = self.settings.get_mcp_tools()
    all_tools = self.settings.claude_sdk_allowed_tools + mcp_tools

    return ClaudeCodeOptions(
        cwd=self.settings.claude_sdk_working_dir,
        permission_mode=self.settings.claude_sdk_permission_mode,
        verbose_level=self.settings.claude_sdk_verbose,
        streaming=self.settings.claude_sdk_streaming,
        allowed_tools=all_tools
    )
```

#### 2. **Consulta com Memória**
```python
async def query_with_memory(
    self,
    prompt: str,
    save_to_memory: bool = True
) -> str:
    """
    Consulta Claude com contexto de memória Neo4j

    Args:
        prompt: Pergunta do usuário
        save_to_memory: Se deve salvar na memória

    Returns:
        Resposta contextualizada
    """
```

### Casos de Uso
- Chat com contexto persistente
- Análise de código com histórico
- Sugestões baseadas em interações anteriores
- Aprendizado contínuo sobre o projeto

---

## 🎭 CrewAI Service

### Visão Geral
O `crew_service.py` orquestra múltiplos agentes IA especializados para análise colaborativa de projetos.

### Agentes Disponíveis

#### 1. **Analista de Dados**
```python
Agent(
    role="Analista de Dados Jira",
    goal="Analisar métricas e identificar padrões",
    backstory="Especialista em análise de dados de projetos ágeis",
    tools=[JiraSearchTool(), DataAnalysisTool()]
)
```

#### 2. **Desenvolvedor**
```python
Agent(
    role="Desenvolvedor Sênior",
    goal="Avaliar aspectos técnicos e sugerir melhorias",
    backstory="Experiente em arquitetura e boas práticas",
    tools=[CodeReviewTool(), TechDebtAnalyzer()]
)
```

#### 3. **Gerente de Projetos**
```python
Agent(
    role="Gerente de Projetos",
    goal="Avaliar riscos e planejamento",
    backstory="Especialista em gestão ágil e entrega",
    tools=[RiskAssessmentTool(), SprintPlannerTool()]
)
```

#### 4. **Engenheiro de QA**
```python
Agent(
    role="Engenheiro de QA",
    goal="Garantir qualidade e identificar bugs",
    backstory="Focado em qualidade e testes",
    tools=[BugAnalyzerTool(), TestCoverageTool()]
)
```

### Execução de Crews

```python
async def executar_analise_completa(self, projeto: str):
    """Executa análise multi-agente completa"""

    crew = Crew(
        agents=[
            self.analista,
            self.desenvolvedor,
            self.gerente,
            self.qa
        ],
        tasks=[
            Task(description="Analisar velocidade do sprint"),
            Task(description="Identificar débitos técnicos"),
            Task(description="Avaliar riscos"),
            Task(description="Revisar cobertura de testes")
        ],
        verbose=True
    )

    return await crew.kickoff()
```

---

## 🧠 GraphRAG Service

### Visão Geral
O `graphrag_service.py` implementa busca semântica avançada e análise de grafo com embeddings vetoriais.

### Funcionalidades

#### 1. **Geração de Embeddings**
```python
async def gerar_embedding(self, texto: str) -> List[float]:
    """
    Gera embedding vetorial usando sentence-transformers

    Returns:
        Vetor de 768 dimensões
    """
    return self.model.encode(texto).tolist()
```

#### 2. **Busca Semântica**
```python
async def buscar_semantico(
    self,
    query: str,
    top_k: int = 10,
    threshold: float = 0.7
) -> List[Dict]:
    """
    Busca por similaridade vetorial no Neo4j

    Args:
        query: Texto de busca
        top_k: Número de resultados
        threshold: Limite mínimo de similaridade
    """
    embedding = await self.gerar_embedding(query)

    cypher = """
    CALL db.index.vector.queryNodes(
        'issue_embeddings',
        $k,
        $embedding
    ) YIELD node, score
    WHERE score >= $threshold
    RETURN node, score
    ORDER BY score DESC
    """

    return self.neo4j.run_query(cypher, {
        'k': top_k,
        'embedding': embedding,
        'threshold': threshold
    })
```

#### 3. **Análise de Padrões**
```python
async def detectar_padroes(self, projeto: str) -> Dict:
    """Detecta padrões recorrentes no projeto"""

    padroes = {
        "temporais": await self._padroes_temporais(projeto),
        "tecnicos": await self._padroes_tecnicos(projeto),
        "colaboracao": await self._padroes_colaboracao(projeto),
        "riscos": await self._padroes_risco(projeto)
    }

    return padroes
```

#### 4. **RAG (Retrieval Augmented Generation)**
```python
async def gerar_resposta_rag(
    self,
    query: str,
    contexto_size: int = 5
) -> str:
    """
    Gera resposta usando contexto do grafo

    1. Busca documentos relevantes
    2. Constrói contexto
    3. Gera resposta com Claude
    """
    # Buscar contexto relevante
    documentos = await self.buscar_semantico(query, top_k=contexto_size)

    # Construir prompt com contexto
    contexto = "\n".join([doc['conteudo'] for doc in documentos])

    prompt = f"""
    Contexto relevante:
    {contexto}

    Pergunta: {query}

    Responda baseando-se no contexto fornecido.
    """

    # Gerar resposta
    return await self.claude.query(prompt)
```

---

## 🔗 Neo4j Service

### Visão Geral
O `neo4j_service.py` gerencia todas as operações com o banco de dados de grafo Neo4j.

### Operações Principais

#### 1. **Gestão de Conexão**
```python
class Neo4jService:
    def __init__(self, uri: str, user: str, password: str):
        self.driver = GraphDatabase.driver(uri, auth=(user, password))

    def close(self):
        self.driver.close()

    @contextmanager
    def session(self):
        session = self.driver.session()
        try:
            yield session
        finally:
            session.close()
```

#### 2. **Operações CRUD**
```python
async def criar_issue(self, dados: Dict) -> str:
    """Cria nova issue no grafo"""
    cypher = """
    CREATE (i:Issue {
        key: $key,
        summary: $summary,
        description: $description,
        status: $status,
        created: datetime(),
        embedding: $embedding
    })
    RETURN i.key as key
    """

    with self.session() as session:
        result = session.run(cypher, dados)
        return result.single()['key']

async def buscar_issue(self, key: str) -> Dict:
    """Busca issue por chave"""
    cypher = """
    MATCH (i:Issue {key: $key})
    RETURN i
    """

    with self.session() as session:
        result = session.run(cypher, {'key': key})
        return dict(result.single()['i'])
```

#### 3. **Índices Vetoriais**
```python
async def criar_indice_vetorial(self):
    """Cria índice para busca por similaridade"""
    cypher = """
    CALL db.index.vector.createNodeIndex(
        'issue_embeddings',
        'Issue',
        'embedding',
        768,
        'cosine'
    )
    """

    with self.session() as session:
        session.run(cypher)
```

#### 4. **Análise de Grafo**
```python
async def analisar_comunidades(self) -> List[Dict]:
    """Detecta comunidades no grafo"""
    cypher = """
    CALL gds.louvain.stream('projeto-grafo')
    YIELD nodeId, communityId
    RETURN
        gds.util.asNode(nodeId).key AS issue,
        communityId
    ORDER BY communityId
    """

    with self.session() as session:
        return list(session.run(cypher))
```

---

## 🎯 Enhanced Jira Service

### Visão Geral
O `enhanced_jira_service.py` estende as capacidades do cliente Jira padrão com análise inteligente.

### Funcionalidades Avançadas

#### 1. **Análise de Velocidade**
```python
async def analisar_velocidade_sprint(self, sprint_id: str) -> Dict:
    """
    Analisa velocidade e tendências do sprint

    Returns:
        - Velocidade atual
        - Média histórica
        - Tendência
        - Previsão de conclusão
    """
    sprint = await self.jira.get_sprint(sprint_id)
    issues = await self.jira.get_sprint_issues(sprint_id)

    velocidade = {
        "pontos_completados": sum(i.story_points for i in issues if i.done),
        "pontos_totais": sum(i.story_points for i in issues),
        "taxa_conclusao": len([i for i in issues if i.done]) / len(issues),
        "dias_restantes": sprint.dias_restantes,
        "previsao_conclusao": self._calcular_previsao(sprint, issues)
    }

    return velocidade
```

#### 2. **Predição de Riscos**
```python
async def prever_riscos(self, projeto: str) -> List[Dict]:
    """
    Identifica e classifica riscos potenciais

    Analisa:
        - Bloqueadores recorrentes
        - Atrasos históricos
        - Dependências complexas
        - Gargalos de recursos
    """
    riscos = []

    # Analisar bloqueadores
    bloqueadores = await self._analisar_bloqueadores(projeto)
    if bloqueadores['frequencia'] > 3:
        riscos.append({
            'tipo': 'bloqueador_recorrente',
            'severidade': 'alta',
            'descricao': f"{bloqueadores['count']} bloqueadores ativos",
            'mitigacao': 'Priorizar resolução de impedimentos'
        })

    # Analisar atrasos
    atrasos = await self._analisar_atrasos(projeto)
    if atrasos['taxa'] > 0.3:
        riscos.append({
            'tipo': 'atraso_cronograma',
            'severidade': 'media',
            'descricao': f"{atrasos['taxa']*100:.1f}% das issues atrasadas",
            'mitigacao': 'Revisar estimativas e capacidade'
        })

    return riscos
```

#### 3. **Sugestões Inteligentes**
```python
async def sugerir_proximas_acoes(self, contexto: Dict) -> List[Dict]:
    """
    Sugere ações baseadas no contexto atual

    Considera:
        - Estado do sprint
        - Capacidade da equipe
        - Prioridades do negócio
        - Débitos técnicos
    """
    sugestoes = []

    # Analisar contexto
    if contexto['sprint']['dias_restantes'] < 3:
        sugestoes.append({
            'acao': 'Focar em issues críticas',
            'razao': 'Sprint próximo do fim',
            'issues': await self._issues_criticas(contexto['projeto'])
        })

    if contexto['debito_tecnico'] > 0.2:
        sugestoes.append({
            'acao': 'Alocar tempo para refatoração',
            'razao': 'Débito técnico elevado (>20%)',
            'areas': await self._areas_refatoracao(contexto['projeto'])
        })

    return sugestoes
```

---

## 🏥 Health Monitor Service

### Visão Geral
O `health_monitor.py` monitora a saúde de todos os componentes do sistema.

### Verificações de Saúde

```python
class HealthMonitor:
    """Monitor de saúde do sistema"""

    async def check_all(self) -> Dict:
        """Verifica todos os componentes"""

        checks = {
            'timestamp': datetime.now().isoformat(),
            'status': 'healthy',
            'components': {}
        }

        # Verificar cada componente
        for component in ['neo4j', 'jira', 'claude', 'redis']:
            try:
                result = await self._check_component(component)
                checks['components'][component] = result

                if result['status'] != 'healthy':
                    checks['status'] = 'degraded'

            except Exception as e:
                checks['components'][component] = {
                    'status': 'unhealthy',
                    'error': str(e)
                }
                checks['status'] = 'unhealthy'

        return checks

    async def _check_neo4j(self) -> Dict:
        """Verifica conexão Neo4j"""
        start = time.time()

        try:
            result = self.neo4j.run_query("RETURN 1 as test")
            latency = (time.time() - start) * 1000

            return {
                'status': 'healthy',
                'latency_ms': latency,
                'nodes_count': await self._count_nodes()
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e)
            }
```

### Métricas Coletadas

- **Latência**: Tempo de resposta de cada serviço
- **Disponibilidade**: Status up/down
- **Uso de Recursos**: CPU, memória, disco
- **Taxa de Erro**: Erros por minuto
- **Queue Size**: Tamanho das filas de processamento

---

## 🛠️ Utils

### Funções Utilitárias Compartilhadas

```python
# core/utils.py

def retry_with_backoff(max_retries: int = 3):
    """Decorator para retry com backoff exponencial"""

def cache_result(ttl: int = 300):
    """Decorator para cache de resultados"""

def measure_time(metric_name: str):
    """Decorator para medir tempo de execução"""

def validate_jira_key(key: str) -> bool:
    """Valida formato de chave Jira"""

def sanitize_jql(query: str) -> str:
    """Sanitiza query JQL"""

async def batch_process(items: List, func, batch_size: int = 10):
    """Processa items em lotes"""
```

---

**Esta documentação cobre todos os serviços principais da arquitetura Python do sistema.**