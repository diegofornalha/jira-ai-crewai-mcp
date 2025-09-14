# Instruções de Configuração Serena MCP

## Pré-requisitos

1. **Instalar uv (gerenciador de pacotes Python):**
   ```bash
   # macOS/Linux
   curl -LsSf https://astral.sh/uv/install.sh | sh

   # Ou usando Homebrew
   brew install uv

   # Windows
   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

## Configuração Rápida

1. **Localizar seu arquivo de configuração do Claude Desktop:**
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%\Claude\claude_desktop_config.json`
   - Linux: `~/.config/Claude/claude_desktop_config.json`

2. **Mesclar a configuração Serena:**
   - Abra seu `claude_desktop_config.json` existente
   - Adicione a configuração do servidor Serena de `claude-serena-config.json` à sua seção `mcpServers` existente
   - Se você ainda não tem uma seção `mcpServers`, pode copiar todo o conteúdo

3. **Exemplo de configuração mesclada:**
   ```json
   {
     "mcpServers": {
       "filesystem": {
         "command": "npx",
         "args": ["-y", "@modelcontextprotocol/server-filesystem", "/Users/romrai/Development"]
       },
       "github": {
         "command": "npx",
         "args": ["-y", "@modelcontextprotocol/server-github"],
         "env": {
           "GITHUB_PERSONAL_ACCESS_TOKEN": "your-token-here"
         }
       },
       "serena": {
         "command": "uvx",
         "args": ["--from", "git+https://github.com/oraios/serena", "serena", "start-mcp-server"],
         "env": {}
       }
     }
   }
   ```

4. **Reiniciar Claude Desktop:**
   - Feche completamente o Claude Desktop (não apenas feche a janela)
   - Reabra o Claude Desktop
   - Serena MCP agora estará disponível automaticamente

## Verificação

Após reiniciar o Claude Desktop, você pode verificar se Serena está carregado:
1. Iniciando uma nova conversa
2. Claude deve ter acesso às ferramentas Serena (prefixadas com `mcp__serena__`)

## Testar o Comando

Antes de adicionar ao Claude, teste se o comando funciona:
```bash
uvx --from git+https://github.com/oraios/serena serena start-mcp-server
```
Isso deve iniciar o servidor MCP. Pressione Ctrl+C para pará-lo.

## Métodos de Instalação Alternativos

### Usando pacote npm (se disponível)
```bash
npx @smithery/cli install serena-mcp
```

### Usando instalação Python pip
```bash
pip install git+https://github.com/oraios/serena
```
Então use `"command": "serena"` com `"args": ["start-mcp-server"]` na configuração.

## Solução de Problemas

- **Serena não carregando:** Certifique-se de fechar completamente e reiniciar o Claude Desktop
- **uv não encontrado:** Certifique-se de que uv está instalado e no seu PATH
- **Erros de permissão:** Certifique-se de que o arquivo de configuração tem permissões apropriadas de leitura/escrita
- **Problemas de conexão:** Verifique se você pode acessar o GitHub e se o repositório é público
- **Testar o comando:** Execute `uvx --from git+https://github.com/oraios/serena serena start-mcp-server` no terminal para verificar se funciona

## O Que Serena MCP Fornece

Serena MCP aprimora Claude com:
- Capacidades avançadas de raciocínio e resolução de problemas
- Decomposição inteligente de tarefas
- Compreensão contextual aprimorada
- Orquestração de workflows multi-etapa
- Frameworks de tomada de decisão aprimorados

A integração é perfeita - uma vez configurado, as ferramentas Serena estão disponíveis automaticamente em cada conversa do Claude.