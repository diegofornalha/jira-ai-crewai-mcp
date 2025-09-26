"""MCP command para Jayrah Jira CLI."""

importar asyncio

importar click

from ..mcp importar server
from .common importar cli


@cli.command("mcp")
@click.option("--host", padrão="127.0.0.1", help="Host to bind the MCP server")
@click.option("--port", padrão=8765, tipo=int, help="Port to bind the MCP server")
@click.pass_context
def mcp_server_cmd(ctx, host, port):
    """Start the MCP server for programmatic access."""

    # Use the configuração arquivo de the CLI context se available
    config_file = ctx.parent.params.get("config_file") if ctx.parent else None
    try:
        asyncio.run(server.main(config_file))
    except KeyboardInterrupt:
        click.secho("MCP server stopped by user", fg="yellow")
