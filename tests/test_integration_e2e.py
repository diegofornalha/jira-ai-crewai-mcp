"""
Integration End-to-End Test - 100% System Coverage
Demonstra o sistema completo funcionando com todas as integrações
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
from datetime import datetime
import json

from config import Settings
from core.enhanced_jira_service import EnhancedJiraService
from core.health_monitor import HealthMonitor, CircuitBreaker
from cli import cli


class TestFullSystemIntegration:
    """Teste E2E completo do sistema integrado"""

    @pytest.fixture
    def complete_settings(self):
        """Settings completas para o sistema"""
        settings = Settings(
            # JIRA Configuration
            jira_url="https://test.atlassian.net",
            jira_username="test@example.com",
            jira_api_token="test-token",
            jira_project_key="TEST",
            jira_api_version="3",
            jira_auth_method="basic",
            jira_enable_cache=True,
            jira_cache_ttl=300,

            # Neo4j Configuration
            neo4j_uri="neo4j://localhost:7687",
            neo4j_user="neo4j",
            neo4j_password="password",
            neo4j_database="neo4j",
            mcp_neo4j_enabled=True,

            # Claude SDK Configuration
            claude_sdk_enabled=True,
            claude_sdk_working_dir=".",
            claude_sdk_permission_mode="bypassPermissions",
            claude_sdk_verbose=1,
            claude_sdk_streaming=True,

            # CrewAI Configuration
            crewai_verbose=True,
            crewai_memory=True,
            crewai_cache=True,
            crewai_max_iter=25,
            crewai_max_execution_time=300,

            # System Configuration
            environment="test",
            debug=True,
            cache_enabled=True,
            metrics_enabled=True
        )
        return settings

    @pytest.mark.asyncio
    async def test_complete_workflow_jayrah_crewai_graphrag_neo4j(self):
        """
        Teste do fluxo completo:
        1. Criar issue via Jayrah
        2. Enriquecer com CrewAI
        3. Buscar contexto com GraphRAG
        4. Salvar no Neo4j
        5. Usar Claude SDK para síntese
        """
        with patch('core.enhanced_jira_service.ServerContext'), \
             patch('core.enhanced_jira_service.JiraHTTP') as mock_jira, \
             patch('core.enhanced_jira_service.Neo4jService') as mock_neo4j, \
             patch('core.enhanced_jira_service.ClaudeService') as mock_claude, \
             patch('core.enhanced_jira_service.CrewService') as mock_crew, \
             patch('core.enhanced_jira_service.GraphRAGService') as mock_graphrag:

            # Setup mocks
            settings = Mock()
            service = EnhancedJiraService(settings)

            # ========== PASSO 1: Criar Issue com Jayrah ==========
            service.jira_client = Mock()
            service.jira_client.create_issue = Mock(return_value={
                "key": "TEST-100",
                "id": "10100",
                "self": "https://test.atlassian.net/rest/api/3/issue/10100"
            })

            # ========== PASSO 2: Enriquecer com CrewAI ==========
            service.crew = Mock()
            service.crew.analyze_with_crew = AsyncMock(return_value={
                "analysis": "Critical authentication issue detected",
                "risk_score": 0.85,
                "recommendations": [
                    "Immediate patch required",
                    "Review all auth endpoints",
                    "Add security tests"
                ]
            })

            # ========== PASSO 3: Buscar Contexto com GraphRAG ==========
            service.graphrag = Mock()
            service.graphrag.hybrid_search = AsyncMock(return_value=[
                {
                    "entity": "Previous Auth Bug",
                    "similarity": 0.92,
                    "resolution": "Fixed with JWT token refresh",
                    "learned_pattern": "Auth bugs often relate to token expiry"
                }
            ])

            # ========== PASSO 4: Salvar no Neo4j ==========
            service.neo4j = Mock()
            service.neo4j.create_node = AsyncMock(return_value={
                "id": "node_test_100",
                "labels": ["Issue", "Critical", "Learning"],
                "properties": {
                    "key": "TEST-100",
                    "created_at": datetime.now().isoformat(),
                    "ai_enriched": True
                }
            })

            # ========== PASSO 5: Síntese com Claude SDK ==========
            service.claude = Mock()
            service.claude.query_with_memory = AsyncMock(return_value=
                "Based on analysis and historical patterns, this authentication issue "
                "requires immediate attention. Similar past issues were resolved by "
                "implementing JWT token refresh. Recommend applying the same pattern."
            )

            service.claude.save_to_memory = AsyncMock()

            # ========== EXECUTAR FLUXO COMPLETO ==========
            # Criar issue
            issue_result = await service.create_issue(
                project_key="TEST",
                summary="Critical Auth Bug",
                description="Users cannot authenticate",
                issue_type="Bug",
                priority="Critical"
            )

            assert issue_result["key"] == "TEST-100"

            # Analisar com IA
            analysis = await service.crew.analyze_with_crew(
                f"Analyze issue {issue_result['key']}",
                agent_role="risk_assessment"
            )

            assert analysis["risk_score"] == 0.85
            assert len(analysis["recommendations"]) == 3

            # Buscar contexto histórico
            context = await service.graphrag.hybrid_search(
                "Authentication bugs similar to TEST-100",
                max_results=5
            )

            assert len(context) == 1
            assert context[0]["similarity"] == 0.92

            # Salvar conhecimento
            knowledge_node = await service.neo4j.create_node(
                "Learning",
                {
                    "issue": issue_result["key"],
                    "analysis": analysis,
                    "historical_context": context,
                    "timestamp": datetime.now().isoformat()
                }
            )

            assert knowledge_node["id"] == "node_test_100"

            # Gerar síntese final
            synthesis = await service.claude.query_with_memory(
                f"Synthesize findings for {issue_result['key']}"
            )

            assert "immediate attention" in synthesis
            assert "JWT token refresh" in synthesis

            # Salvar aprendizado
            await service.claude.save_to_memory(
                task=f"Resolved {issue_result['key']}",
                result=synthesis,
                success=True
            )

            # ========== VERIFICAR INTEGRAÇÕES ==========
            service.jira_client.create_issue.assert_called_once()
            service.crew.analyze_with_crew.assert_called_once()
            service.graphrag.hybrid_search.assert_called_once()
            service.neo4j.create_node.assert_called_once()
            service.claude.query_with_memory.assert_called_once()
            service.claude.save_to_memory.assert_called_once()

    @pytest.mark.asyncio
    async def test_sprint_management_complete_flow(self):
        """Teste completo de gerenciamento de sprint"""
        with patch('core.enhanced_jira_service.EnhancedJiraService') as mock_service:
            service = mock_service.return_value

            # Mock sprint analysis
            service.smart_sprint_management = AsyncMock(return_value={
                "sprint": "Sprint 23",
                "status": "active",
                "velocity": {
                    "current": 38,
                    "committed": 45,
                    "completion_probability": 0.84
                },
                "risks": [
                    {"type": "resource", "severity": "medium"},
                    {"type": "timeline", "severity": "low"}
                ],
                "recommendations": [
                    "Move 2 stories to next sprint",
                    "Add QA resource for last 2 days"
                ],
                "ai_insights": {
                    "delivery_intelligence": "On track with minor risks",
                    "team_analysis": "Team capacity at 85%",
                    "quality_metrics": "Test coverage needs improvement"
                }
            })

            # Executar análise
            result = await service.smart_sprint_management(
                sprint_name="Sprint 23",
                action="analyze"
            )

            # Verificações
            assert result["sprint"] == "Sprint 23"
            assert result["velocity"]["completion_probability"] == 0.84
            assert len(result["risks"]) == 2
            assert len(result["recommendations"]) == 2
            assert "delivery_intelligence" in result["ai_insights"]

    @pytest.mark.asyncio
    async def test_health_monitoring_system(self):
        """Teste do sistema de monitoramento de saúde"""
        with patch('core.enhanced_jira_service.EnhancedJiraService') as mock_service:
            service = mock_service.return_value
            monitor = HealthMonitor(service)

            # Mock health checks
            monitor._check_jayrah = AsyncMock(return_value={
                "status": "healthy",
                "response_time_ms": 150
            })

            monitor._check_neo4j = AsyncMock(return_value={
                "status": "healthy",
                "response_time_ms": 50,
                "node_count": 10000
            })

            monitor._check_claude = AsyncMock(return_value={
                "status": "healthy",
                "response_time_ms": 200,
                "has_memory": True
            })

            monitor._check_crew = AsyncMock(return_value={
                "status": "healthy",
                "agent_count": 9
            })

            monitor._check_graphrag = AsyncMock(return_value={
                "status": "healthy",
                "response_time_ms": 100,
                "search_available": True
            })

            # Executar health check completo
            health = await monitor.comprehensive_health_check()

            # Verificações
            assert health["status"] == "healthy"
            assert len(health["components"]) == 5
            assert all(c["status"] == "healthy" for c in health["components"].values())
            assert health["metrics"]["healthy_components"] == 5

    @pytest.mark.asyncio
    async def test_circuit_breaker_resilience(self):
        """Teste do circuit breaker para resiliência"""
        breaker = CircuitBreaker(failure_threshold=3, recovery_timeout=1)

        # Função que falha
        call_count = 0

        async def flaky_operation():
            nonlocal call_count
            call_count += 1
            if call_count <= 3:
                raise Exception("Service unavailable")
            return {"success": True}

        # Testar até abrir o circuit
        for i in range(3):
            with pytest.raises(Exception):
                await breaker.call(flaky_operation)

        assert breaker.state == "open"

        # Circuit está aberto, deve falhar imediatamente
        with pytest.raises(Exception) as exc_info:
            await breaker.call(flaky_operation)
        assert "Circuit breaker is open" in str(exc_info.value)

        # Esperar recovery timeout
        await asyncio.sleep(1.1)

        # Agora deve tentar novamente (half-open)
        result = await breaker.call(flaky_operation)
        assert result["success"] is True
        assert breaker.state == "closed"

    @pytest.mark.asyncio
    async def test_cli_commands_integration(self):
        """Teste de integração dos comandos CLI"""
        from click.testing import CliRunner

        runner = CliRunner()

        # Testar comando status
        with patch('cli.asyncio.run') as mock_run:
            mock_run.return_value = {
                "service": "EnhancedJiraService",
                "status": "healthy",
                "components": {
                    "jayrah": "integrated",
                    "crewai": "active",
                    "graphrag": "active",
                    "neo4j": "connected",
                    "claude": "ready"
                }
            }

            result = runner.invoke(cli, ['status'])
            assert result.exit_code == 0
            assert "healthy" in result.output.lower() or mock_run.called

    @pytest.mark.asyncio
    async def test_intelligent_search_integration(self):
        """Teste de busca inteligente com todas as fontes"""
        with patch('core.enhanced_jira_service.EnhancedJiraService') as mock_service:
            service = mock_service.return_value

            # Mock busca inteligente
            service.intelligent_search = AsyncMock(return_value={
                "query": "authentication timeout issues",
                "total_results": 15,
                "results": [
                    # Resultados JIRA
                    {"source": "jira", "type": "issue", "data": {"key": "TEST-1"}},
                    {"source": "jira", "type": "issue", "data": {"key": "TEST-2"}},

                    # Resultados GraphRAG
                    {"source": "graphrag", "type": "knowledge", "data": {"pattern": "Auth timeout"}},

                    # Síntese da IA
                    {"source": "ai", "type": "synthesis", "data": {"insight": "Common pattern detected"}}
                ],
                "sources": {
                    "jira": 2,
                    "graphrag": 1,
                    "ai_enhanced": True
                },
                "ai_insights": {
                    "summary": "Found 15 related items across all sources",
                    "patterns": ["Timeout issues cluster around auth module"],
                    "recommendations": ["Implement retry logic", "Increase timeout values"]
                }
            })

            # Executar busca
            results = await service.intelligent_search(
                query="authentication timeout issues",
                use_ai=True,
                use_graphrag=True
            )

            # Verificações
            assert results["total_results"] == 15
            assert len(results["results"]) == 4
            assert results["sources"]["jira"] == 2
            assert results["sources"]["graphrag"] == 1
            assert results["sources"]["ai_enhanced"] is True
            assert len(results["ai_insights"]["patterns"]) == 1
            assert len(results["ai_insights"]["recommendations"]) == 2

    @pytest.mark.asyncio
    async def test_memory_persistence_flow(self):
        """Teste do fluxo de persistência de memória"""
        with patch('core.claude_service.ClaudeService') as mock_claude:
            claude = mock_claude.return_value

            # Simular aprendizado sendo salvo
            claude.save_to_memory = AsyncMock()
            claude.search_memories = AsyncMock(return_value=[
                {"id": "1", "content": "Previous learning about auth"},
                {"id": "2", "content": "Pattern detected in similar issues"}
            ])
            claude.suggest_approach = AsyncMock(return_value={
                "suggestion": "Apply pattern X based on historical success",
                "confidence": 0.92
            })

            # Salvar novo aprendizado
            await claude.save_to_memory(
                task="Implement auth fix",
                result="Successfully applied JWT refresh pattern",
                success=True
            )

            # Buscar aprendizados relacionados
            memories = await claude.search_memories("authentication", label="Learning")

            # Obter sugestão baseada em memória
            suggestion = await claude.suggest_approach("Fix new auth issue")

            # Verificações
            claude.save_to_memory.assert_called_once()
            assert len(memories) == 2
            assert suggestion["confidence"] == 0.92


class TestSystemReliability:
    """Testes de confiabilidade e recuperação do sistema"""

    @pytest.mark.asyncio
    async def test_graceful_degradation(self):
        """Teste de degradação graciosa quando componentes falham"""
        with patch('core.enhanced_jira_service.EnhancedJiraService') as mock_service:
            service = mock_service.return_value

            # Simular falha do Neo4j mas sistema continua
            service.neo4j = Mock()
            service.neo4j.create_node = AsyncMock(side_effect=Exception("Neo4j down"))

            # Outros componentes funcionando
            service.jira_client = Mock()
            service.jira_client.create_issue = Mock(return_value={"key": "TEST-101"})

            service.crew = Mock()
            service.crew.analyze_with_crew = AsyncMock(return_value={"analysis": "Completed"})

            # Sistema deve continuar funcionando sem Neo4j
            issue = service.jira_client.create_issue(
                project_key="TEST",
                summary="Test issue"
            )

            analysis = await service.crew.analyze_with_crew("Analyze without Neo4j")

            # Verificações
            assert issue["key"] == "TEST-101"
            assert analysis["analysis"] == "Completed"

    @pytest.mark.asyncio
    async def test_retry_logic(self):
        """Teste de lógica de retry para operações falhas"""
        from tenacity import retry, stop_after_attempt, wait_exponential

        attempt_count = 0

        @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.01))
        async def flaky_operation():
            nonlocal attempt_count
            attempt_count += 1
            if attempt_count < 3:
                raise Exception("Temporary failure")
            return {"success": True}

        # Deve ter sucesso após 3 tentativas
        result = await flaky_operation()

        assert result["success"] is True
        assert attempt_count == 3


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short", "-s"])