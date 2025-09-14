#!/usr/bin/env python3
"""
JIRA AI CrewAI Enhanced - 100% Python
Start script for the application
"""

import os
import sys
import subprocess
import time
import signal
from pathlib import Path

def check_dependencies():
    """Check if all dependencies are installed"""
    print("🔍 Verificando dependências...")

    # Check Python version
    if sys.version_info < (3, 11):
        print("❌ Python 3.11+ é necessário")
        return False

    # Check if requirements are installed
    try:
        import fastapi
        import streamlit
        import crewai
        import neo4j
        import redis
        print("✅ Todas as dependências Python instaladas")
    except ImportError as e:
        print(f"❌ Dependência faltando: {e}")
        print("📦 Instale com: pip install -r requirements.txt")
        return False

    return True

def check_services():
    """Check if required services are running"""
    print("\n🔍 Verificando serviços...")

    # Check Neo4j
    try:
        from neo4j import GraphDatabase
        from config import Settings
        settings = Settings()
        driver = GraphDatabase.driver(
            settings.neo4j_uri,
            auth=(settings.neo4j_user, settings.neo4j_password)
        )
        driver.verify_connectivity()
        driver.close()
        print("✅ Neo4j conectado")
    except Exception as e:
        print(f"⚠️ Neo4j não disponível: {e}")
        print("   Execute: neo4j start")

    # Check Redis
    try:
        import redis
        r = redis.from_url("redis://localhost:6379/0")
        r.ping()
        print("✅ Redis conectado")
    except Exception as e:
        print(f"⚠️ Redis não disponível: {e}")
        print("   Execute: redis-server")

    return True

def start_services():
    """Start all services"""
    print("\n🚀 Iniciando JIRA AI CrewAI Enhanced (100% Python)...")

    processes = []

    try:
        # Start FastAPI
        print("📡 Iniciando FastAPI...")
        fastapi_process = subprocess.Popen(
            ["python", "app.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        processes.append(fastapi_process)
        time.sleep(2)

        # Start Streamlit
        print("🎨 Iniciando Streamlit UI...")
        streamlit_process = subprocess.Popen(
            ["streamlit", "run", "streamlit_app.py", "--server.port", "8501"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        processes.append(streamlit_process)
        time.sleep(2)

        print("\n✨ Aplicação iniciada com sucesso!")
        print("\n📍 Acesse:")
        print("   - Streamlit UI: http://localhost:8501")
        print("   - FastAPI: http://localhost:8000")
        print("   - API Docs: http://localhost:8000/docs")
        print("   - Neo4j Browser: http://localhost:7474")
        print("\n⌨️  Pressione Ctrl+C para parar\n")

        # Wait for interrupt
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n🛑 Parando aplicação...")

    except Exception as e:
        print(f"❌ Erro ao iniciar: {e}")

    finally:
        # Stop all processes
        for process in processes:
            process.terminate()
            process.wait()
        print("👋 Aplicação parada")

def main():
    """Main entry point"""
    print("=" * 60)
    print("🚀 JIRA AI CrewAI Enhanced - 100% Python Edition")
    print("=" * 60)

    # Change to project directory
    os.chdir(Path(__file__).parent)

    # Check environment file
    if not Path(".env").exists():
        print("⚠️ Arquivo .env não encontrado!")
        print("📝 Copie .env.template para .env e configure")
        return

    # Check dependencies
    if not check_dependencies():
        return

    # Check services
    check_services()

    # Start application
    start_services()

if __name__ == "__main__":
    main()