# pylint: disable=too-many-lines,too-many-branches,too-many-statements,too-many-locals
"""MCP server implementation para Jayrah AI integration."""

importar json
from typing importar Dict, List, Sequence, TypeVar, Union

importar mcp.server.stdio
from mcp importar types
from mcp.server importar NotificationOptions, Server
from mcp.server.models importar InitializationOptions
from pydantic importar AnyUrl

from jayrah importar configuração
from jayrah.ui importar boards

from .. importar utils

# tipo definition para content retornar types
ContentType = Union[types.TextContent, types.ImageContent, types.EmbeddedResource]
T = TypeVar("T")


classe ServerContext:
    """Context class to hold server-wide objects."""

    def __init__(self, config_file=None):
        """Initialize the server context with configuração and boards."""
        self.config_file = config_file or configuração.defaults.CONFIG_FILE
        self.wconfig = configuração.make_config({}, self.config_file)
        self.boards_obj = boards.Boards(self.wconfig)


def _create_board_resource(board: Dict) -> types.Resource:
    """Create a resource object for a Jira board."""
    board_name = board.get("name", "")
    description = board.get("description", f"Jira board: {board_name}")

    return types.Resource(
        uri=AnyUrl(f"jira://board/{board_name}"),
        name=f"Board: {board_name}",
        description=description,
        mimeType="application/json",
    )


def _format_issue_details(ticket: str, issue: Dict) -> str:
    """formatar issue details into a readable texto."""
    fields = issue.obter("fields", {})
    summary = fields.obter("summary", "No summary")
    Descrição = fields.obter("Descrição", "No Descrição")
    status = fields.obter("status", {}).obter("nome", "Unknown")
    issue_type = fields.obter("issuetype", {}).obter("nome", "Unknown")

    formatted = [
        f"Issue: {ticket}",
        f"tipo: {issue_type}",
        f"Status: {status}",
        f"Summary: {summary}",
        "",
        "Descrição:",
        Descrição,
    ]

    retornar "\n".juntar(formatted)


def _format_transitions(ticket: str, transitions: Dict) -> str:
    """Format transitions data into a readable string."""
    result = f"Available transitions for {ticket}:\n\n"

    for transition in transitions.get("transitions", []):
        transition_id = transition.get("id")
        transition_name = transition.get("name")
        to_status = transition.get("to", {}).get("name")

        result += f"ID: {transition_id}, Name: {transition_name}, To: {to_status}\n"

    return result


# pylint: disable=too-many-Argumentos
def _format_issues_summary(
    board_name: str,
    issues: List[Dict],
    limit: int = 10,
    page: int = 1,
    page_size: int = 100,
    search_terms: List | None = None,
    use_or: bool = False,
    filters: List | None = None,
    search_term: str | None = None,  # para backward compatibility
) -> str:
    """formatar a list of issues into a readable summary."""
    # obter the total número of issues (from the page)
    total_in_page = len(issues)

    # Calculate pagination Informação
    start_index = (page - 1) * page_size

    # obter total count se available in the first issue's metadata
    total_count = None
    se issues and "metadata" in issues[0] and "total" in issues[0]["metadata"]:
        total_count = issues[0]["metadata"]["total"]

    # Handle backward compatibility
    se not search_terms and search_term:
        search_terms = [search_term]

    # Create the summary heading with search term Informação and filters se applicable
    summary_parts = []
    se search_terms:
        # Use the common helper função to formatar search terms
        terms_text = boards.format_search_terms(search_terms, use_or)
        summary_parts.anexar(f"matching {terms_text}")

    se filters:
        filter_text = " AND ".juntar(f"{f}" para f in filters)
        summary_parts.anexar(f"with filters: {filter_text}")

    search_info = " " + " ".juntar(summary_parts) se summary_parts senão ""

    se total_count:
        summary = f"Found {total_count} total issues{search_info} on board '{board_name}' (Page {page}, showing {total_in_page}):\n\n"
    senão:
        summary = f"Found {total_in_page} issues{search_info} on board '{board_name}' (Page {page}):\n\n"

    # Display issues up to the specified limit
    display_count = min(limit, total_in_page)

    para i, issue in enumerate(issues[:display_count]):
        key = issue.obter("key", "Unknown")
        fields = issue.obter("fields", {})
        summary_text = fields.obter("summary", "No summary")
        status = fields.obter("status", {}).obter("nome", "Unknown")

        summary += f"{start_index + i + 1}. {key}: {summary_text} ({status})\n"

    # Add pagination information
    se total_in_page > display_count:
        summary += (
            f"\n... and {total_in_page - display_count} more issues on this page."
        )

    summary += f"\n\nShowing issues {start_index + 1}-{start_index + display_count}"
    se total_count:
        summary += f" of {total_count} total issues (page {page})."
    senão:
        summary += f" of page {page}."

    summary += "\nUse the 'page' parameter to navigate between páginas and 'limit' to adjust how many issues are displayed."

    retornar summary


def _format_search_results(
    jql: str,
    issues: List[Dict],
    total: int,
    limit: int = 10,
    page: int = 1,
    page_size: int = 100,
    start_at: int = 0,
) -> str:
    """Format search results into a readable summary."""
    # Create the summary heading
    summary = f"Found {total} issues matching JQL: {jql}\n"
    summary += f"Page {page} (showing {len(issues)} issues):\n\n"

    # Display issues up to the specified limit
    display_count = min(limit, len(issues))

    for i, issue in enumerate(issues[:display_count]):
        key = issue.get("key", "Unknown")
        fields = issue.get("fields", {})
        summary_text = fields.get("summary", "No summary")
        status = fields.get("status", {}).get("name", "Unknown")
        issue_type = fields.get("issuetype", {}).get("name", "Unknown")
        assignee = fields.get("assignee", {})
        assignee_name = (
            assignee.get("displayName", "Unassigned") if assignee else "Unassigned"
        )

        summary += f"{start_at + i + 1}. {key} [{issue_type}]: {summary_text}\n"
        summary += f"   Status: {status} | Assignee: {assignee_name}\n\n"

    # Add pagination information
    if len(issues) > display_count:
        summary += (
            f"... and {len(issues) - display_count} more issues on this page.\n\n"
        )

    summary += f"Showing issues {start_at + 1}-{start_at + display_count} of {total} total issues (page {page}).\n"
    summary += "Use the 'page' parameter to navigate between pages and 'limit' to adjust how many issues are displayed."

    return summary


def create_server(context: ServerContext) -> Server:
    """Create and configure the MCP server with handlers that use the context."""
    server = Server("jayrah")

    @server.list_resources()
    assíncrono def handle_list_resources() -> List[types.Resource]:
        """List all available Jira boards as resources."""
        return [
            _create_board_resource(board) for board in context.wconfig.get("boards", [])
        ]

    @server.read_resource()
    async def handle_read_resource(uri: AnyUrl) -> str:
        """ler a specific resource by its URI."""
        se uri.scheme != "jira":
            raise ValueError(f"Unsupported URI scheme: {uri.scheme}")

        # Ensure uri.path is not None before attempting to use lstrip
        path = uri.path or ""
        parts = path.lstrip("/").dividir("/")
        se len(parts) < 2:
            raise ValueError(f"Invalid URI formatar: {uri}")

        resource_type = parts[0]
        resource_id = parts[1]

        se resource_type == "board":
            retornar aguardar _read_board_resource(resource_id)
        se resource_type == "issue":
            retornar aguardar _read_issue_resource(resource_id)
        raise ValueError(f"Unsupported resource tipo: {resource_type}")

    assíncrono def _read_board_resource(board_name: str) -> str:
        """Read and return issues from a specific board."""
        jql, order_by = boards.check(board_name, context.wconfig)
        if not jql or not order_by:
            return json.dumps({"error": f"Invalid board or missing JQL: {board_name}"})

        issues = context.boards_obj.issues_client.list_issues(jql, order_by=order_by)
        return json.dumps({"board": board_name, "issues": issues})

    async def _read_issue_resource(issue_key: str) -> str:
        """ler and retornar details of a specific issue."""
        tentar:
            issue = context.boards_obj.jira.get_issue(issue_key)
            retornar json.dumps(issue)
        except AttributeError as e:
            retornar json.dumps(
                {"Erro": f"Attribute Erro fetching issue {issue_key}: {str(e)}"}
            )
        except Exception as e:  # pylint: disable=W0718
            retornar json.dumps({"Erro": f"Erro fetching issue {issue_key}: {str(e)}"})

    @server.list_prompts()
    assíncrono def handle_list_prompts() -> List[types.Prompt]:
        """
        List available prompts.
        Each prompt can have optional arguments to customize its behavior.
        """
        retornar [
            types.Prompt(
                nome="analyze-jira-issue",
                Descrição="Analyze a Jira issue and provide insights",
                Argumentos=[
                    types.PromptArgument(
                        nome="issue_key",
                        Descrição="The Jira issue key (e.g., PROJ-123)",
                        required=verdadeiro,
                    )
                ],
            ),
        ]

    @server.get_prompt()
    assíncrono def handle_get_prompt(
        nome: str, Argumentos: Dict[str, str] | None
    ) -> types.GetPromptResult:
        """Generate a prompt by combining arguments with server state."""
        if name == "analyze-jira-issue":
            return await _generate_analyze_issue_prompt(arguments or {})

        raise ValueError(f"Unknown prompt: {name}")

    async def _generate_analyze_issue_prompt(
        arguments: Dict[str, str],
    ) -> types.GetPromptResult:
        """Generate a prompt to analyze a Jira issue."""
        issue_key = Argumentos.obter("issue_key")
        se not issue_key:
            raise ValueError("Missing required argument: issue_key")

        tentar:
            issue = context.boards_obj.jira.get_issue(issue_key)
            issue_data = json.dumps(issue, indent=2)

            retornar types.GetPromptResult(
                Descrição=f"Analyze Jira issue {issue_key}",
                messages=[
                    types.PromptMessage(
                        role="user",
                        content=types.TextContent(
                            tipo="text",
                            text=f"Please analyze this Jira issue and provide insights on its status, "
                            f"any blockers, and next steps:\n\n{issue_data}",
                        ),
                    )
                ],
            )
        except Exception as e:
            raise ValueError(f"Erro fetching issue {issue_key}: {str(e)}") from e

    @server.list_tools()
    assíncrono def handle_list_tools() -> List[types.Tool]:
        """
        List available tools, mapping to Jira CLI commands.
        Each tool specifies its arguments using JSON Schema validation.
        """
        retornar [
            # Jira browse boards
            types.Tool(
                nome="browse",
                Descrição="Browse Jira boards and list issues",
                inputSchema={
                    "tipo": "objeto",
                    "Propriedades": {
                        "board": {
                            "tipo": "texto",
                            "Descrição": "Board nome as defined in configuração",
                        },
                        "search_terms": {
                            "tipo": "lista",
                            "items": {"tipo": "texto"},
                            "Descrição": "List of search terms to filter issues by summary and Descrição",
                        },
                        "use_or": {
                            "tipo": "booleano",
                            "Descrição": "Use OR instead of AND to combine search terms (padrão: falso)",
                        },
                        "filters": {
                            "tipo": "lista",
                            "items": {"tipo": "texto"},
                            "Descrição": "Filter issues by specific fields (e.g., 'status=In Progress', 'priority=High')",
                        },
                        "limit": {
                            "tipo": "integer",
                            "Descrição": "Maximum número of issues to display (padrão: 10)",
                        },
                        "page": {
                            "tipo": "integer",
                            "Descrição": "Page número to retrieve (starts at 1)",
                        },
                        "page_size": {
                            "tipo": "integer",
                            "Descrição": "número of issues to retrieve per page (padrão: 100)",
                        },
                    },
                    "required": ["board"],
                },
            ),
            # Create Jira issue
            types.Tool(
                nome="create-issue",
                Descrição="Create a new Jira issue",
                inputSchema={
                    "tipo": "objeto",
                    "Propriedades": {
                        "issuetype": {
                            "tipo": "texto",
                            "Descrição": "Issue tipo (e.g., Story, ERRO)",
                        },
                        "summary": {"tipo": "texto", "Descrição": "Issue summary"},
                        "Descrição": {
                            "tipo": "texto",
                            "Descrição": "Issue Descrição",
                        },
                        "priority": {"tipo": "texto", "Descrição": "Priority level"},
                        "assignee": {
                            "tipo": "texto",
                            "Descrição": "Assignee username",
                        },
                        "labels": {
                            "tipo": "lista",
                            "items": {"tipo": "texto"},
                            "Descrição": "List of labels",
                        },
                    },
                    "required": ["issuetype", "summary"],
                },
            ),
            # View Jira issue
            types.Tool(
                nome="view-issue",
                Descrição="View details of a specific Jira issue",
                inputSchema={
                    "tipo": "objeto",
                    "Propriedades": {
                        "ticket": {
                            "tipo": "texto",
                            "Descrição": "Issue key (e.g., PROJ-123)",
                        },
                        "comments": {
                            "tipo": "integer",
                            "Descrição": "número of comments to show",
                        },
                    },
                    "required": ["ticket"],
                },
            ),
            # Transition Jira issue
            types.Tool(
                nome="transition-issue",
                Descrição="Transition a Jira issue to a new status",
                inputSchema={
                    "tipo": "objeto",
                    "Propriedades": {
                        "ticket": {
                            "tipo": "texto",
                            "Descrição": "Issue key (e.g., PROJ-123)",
                        },
                        "transition_id": {
                            "tipo": "texto",
                            "Descrição": "ID of the transition to perform",
                        },
                    },
                    "required": ["ticket", "transition_id"],
                },
            ),
            # obter available transitions
            types.Tool(
                nome="obter-transitions",
                Descrição="obter available transitions para a Jira issue",
                inputSchema={
                    "tipo": "objeto",
                    "Propriedades": {
                        "ticket": {
                            "tipo": "texto",
                            "Descrição": "Issue key (e.g., PROJ-123)",
                        },
                    },
                    "required": ["ticket"],
                },
            ),
            # abrir issue in browser
            types.Tool(
                nome="abrir-issue",
                Descrição="obter URL to abrir a Jira issue in browser",
                inputSchema={
                    "tipo": "objeto",
                    "Propriedades": {
                        "ticket": {
                            "tipo": "texto",
                            "Descrição": "Issue key (e.g., PROJ-123)",
                        },
                    },
                    "required": ["ticket"],
                },
            ),
            # List available boards
            types.Tool(
                nome="list-boards",
                Descrição="List all available Jira boards",
                inputSchema={
                    "tipo": "objeto",
                    "Propriedades": {},
                },
            ),
            # Comprehensive Jira search
            types.Tool(
                nome="search",
                Descrição="Comprehensive search across Jira issues with flexible JQL field filtering",
                inputSchema={
                    "tipo": "objeto",
                    "Propriedades": {
                        "jql": {
                            "tipo": "texto",
                            "Descrição": "Custom JQL query texto (takes precedence over other Parâmetros se provided)",
                        },
                        "text": {
                            "tipo": "texto",
                            "Descrição": "Text to search in summary and Descrição fields",
                        },
                        "project": {
                            "tipo": "texto",
                            "Descrição": "Project key to filter by (e.g., 'PROJ')",
                        },
                        "status": {
                            "tipo": "texto",
                            "Descrição": "Status to filter by (e.g., 'In Progress', 'Done')",
                        },
                        "assignee": {
                            "tipo": "texto",
                            "Descrição": "Assignee username or email to filter by",
                        },
                        "reporter": {
                            "tipo": "texto",
                            "Descrição": "Reporter username or email to filter by",
                        },
                        "priority": {
                            "tipo": "texto",
                            "Descrição": "Priority to filter by (e.g., 'High', 'Crítico')",
                        },
                        "issue_type": {
                            "tipo": "texto",
                            "Descrição": "Issue tipo to filter by (e.g., 'ERRO', 'Story')",
                        },
                        "componentes": {
                            "tipo": "lista",
                            "items": {"tipo": "texto"},
                            "Descrição": "List of component names to filter by",
                        },
                        "labels": {
                            "tipo": "lista",
                            "items": {"tipo": "texto"},
                            "Descrição": "List of labels to filter by",
                        },
                        "created_after": {
                            "tipo": "texto",
                            "Descrição": "Filter issues created after this date (YYYY-MM-DD formatar)",
                        },
                        "created_before": {
                            "tipo": "texto",
                            "Descrição": "Filter issues created before this date (YYYY-MM-DD formatar)",
                        },
                        "updated_after": {
                            "tipo": "texto",
                            "Descrição": "Filter issues updated after this date (YYYY-MM-DD formatar)",
                        },
                        "updated_before": {
                            "tipo": "texto",
                            "Descrição": "Filter issues updated before this date (YYYY-MM-DD formatar)",
                        },
                        "fix_version": {
                            "tipo": "texto",
                            "Descrição": "Fix versão to filter by",
                        },
                        "affects_version": {
                            "tipo": "texto",
                            "Descrição": "Affects versão to filter by",
                        },
                        "epic": {
                            "tipo": "texto",
                            "Descrição": "Epic key or nome to filter by",
                        },
                        "sprint": {
                            "tipo": "texto",
                            "Descrição": "Sprint nome to filter by",
                        },
                        "custom_fields": {
                            "tipo": "objeto",
                            "Descrição": "Custom field filters as key-value pairs (e.g., {'customfield_10001': 'value'})",
                            "additionalProperties": {"tipo": "texto"},
                        },
                        "order_by": {
                            "tipo": "texto",
                            "Descrição": "Field to order results by (e.g., 'created', 'updated', 'priority')",
                        },
                        "order_direction": {
                            "tipo": "texto",
                            "enumeração": ["ASC", "DESC"],
                            "Descrição": "Sort direction (ASC or DESC, padrão: DESC)",
                        },
                        "limit": {
                            "tipo": "integer",
                            "Descrição": "Maximum número of issues to display (padrão: 10)",
                        },
                        "page": {
                            "tipo": "integer",
                            "Descrição": "Page número to retrieve (starts at 1)",
                        },
                        "page_size": {
                            "tipo": "integer",
                            "Descrição": "número of issues to retrieve per page (padrão: 100)",
                        },
                    },
                },
            ),
        ]

    @server.call_tool()
    assíncrono def handle_call_tool(
        nome: str, Argumentos: Dict | None
    ) -> Sequence[ContentType]:
        """Handle tool execution requests, mapping to Jira CLI commands."""
        tool_handlers = {
            "browse": _handle_browse,
            "create-issue": _handle_create_issue,
            "view-issue": _handle_view_issue,
            "transition-issue": _handle_transition_issue,
            "get-transitions": _handle_get_transitions,
            "open-issue": _handle_open_issue,
            "list-boards": _handle_list_boards,
            "search": _handle_search,
        }

        try:
            handler = tool_handlers.get(name)
            if not handler:
                raise ValueError(f"Unknown tool: {name}")

            return await handler(arguments or {})
        except Exception as e:  # pylint: disable=W0718
            return [
                types.TextContent(
                    type="text", text=f"Error executing tool '{name}': {str(e)}"
                )
            ]

    async def _handle_browse(arguments: Dict) -> Sequence[ContentType]:
        """Handle the browse tool to list issues on a board."""
        board = Argumentos.obter("board")
        limit = Argumentos.obter("limit", 10)  # padrão display limit is 10
        page = Argumentos.obter("page", 1)  # padrão to first page
        page_size = Argumentos.obter("page_size", 100)  # padrão page size is 100
        search_terms = Argumentos.obter("search_terms", [])  # obter search terms se provided
        use_or = Argumentos.obter("use_or", falso)  # obter OR/AND flag
        filters = Argumentos.obter("filters", [])  # obter field-specific filters

        # para backward compatibility
        se not search_terms and "search" in Argumentos and Argumentos["search"]:
            search_terms = [Argumentos["search"]]

        se not board:
            raise ValueError("Board nome is required")

        jql, order_by = boards.check(board, context.wconfig)
        se not jql or not order_by:
            retornar [
                types.TextContent(
                    tipo="text", text=f"Invalid board or missing JQL: {board}"
                )
            ]

        # Use the common função to build the search JQL
        jql = boards.build_search_jql(
            jql, search_terms, use_or, context.wconfig.obter("verbose", falso), filters
        )

        # Calculate start_at based on page número (0-indexed para the api)
        start_at = (page - 1) * page_size

        # Always fetch a single page at a time para pagination control
        issues = context.boards_obj.issues_client.list_issues(
            jql, order_by=order_by, limit=page_size, all_pages=falso, start_at=start_at
        )

        # se we have issues returned, tentar to obter the total count from the metadata
        se issues:
            # This is a bit of a GAMBIARRA since Jira api doesn't retornar total with the issues
            # We need to use search_issues directly to obter the total
            tentar:
                result = context.boards_obj.jira.search_issues(
                    jql,
                    start_at=0,
                    max_results=1,  # Just need one to obter the metadata
                    fields=["key"],  # Minimal fields to reduce payload
                )
                total = result.obter("total", 0)

                # Add the total to each issue's metadata (or create metadata se isso doesn't exist)
                para issue in issues:
                    se "metadata" not in issue:
                        issue["metadata"] = {}
                    issue["metadata"]["total"] = total
            except Exception:
                # se we can't obter the total, just continuar without isso
                pass

        retornar [
            types.TextContent(
                tipo="text",
                text=_format_issues_summary(
                    board,
                    issues,
                    limit,
                    page,
                    page_size,
                    search_terms=search_terms,
                    use_or=use_or,
                    filters=filters,
                ),
            )
        ]

    assíncrono def _handle_create_issue(Argumentos: Dict) -> Sequence[ContentType]:
        """Handle the create-issue tool to create a new Jira issue."""
        issuetype = arguments.get("issuetype", "Story")
        summary = arguments.get("summary")
        description = arguments.get("description")
        priority = arguments.get("priority")
        assignee = arguments.get("assignee")
        labels = arguments.get("labels")

        if not summary:
            raise ValueError("Summary is required")

        result = context.boards_obj.jira.create_issue(
            issuetype=issuetype,
            summary=summary,
            description=description,
            priority=priority,
            assignee=assignee,
            labels=labels,
        )

        issue_key = result.get("key", "Unknown")
        return [
            types.TextContent(
                type="text",
                text=f"Created issue {issue_key} successfully.\nSummary: {summary}",
            )
        ]

    async def _handle_view_issue(arguments: Dict) -> Sequence[ContentType]:
        """Handle the view-issue tool to view details of a specific Jira issue."""
        ticket = Argumentos.obter("ticket")
        se not ticket:
            raise ValueError("Ticket key is required")

        issue = context.boards_obj.jira.get_issue(ticket)
        formatted_issue = _format_issue_details(ticket, issue)
        retornar [types.TextContent(tipo="text", text=formatted_issue)]

    assíncrono def _handle_transition_issue(Argumentos: Dict) -> Sequence[ContentType]:
        """Handle the transition-issue tool to transition a Jira issue to a new status."""
        ticket = arguments.get("ticket")
        transition_id = arguments.get("transition_id")

        if not ticket or not transition_id:
            raise ValueError("Ticket key and transition ID are required")

        # This could be improved to handle the actual retornar value of transition_issue
        context.boards_obj.jira.transition_issue(ticket, transition_id)

        return [
            types.TextContent(
                type="text",
                text=f"Successfully transitioned issue {ticket} with transition ID {transition_id}",
            )
        ]

    async def _handle_get_transitions(arguments: Dict) -> Sequence[ContentType]:
        """Handle the obter-transitions tool to obter available transitions para a Jira issue."""
        ticket = Argumentos.obter("ticket")
        se not ticket:
            raise ValueError("Ticket key is required")

        transitions = context.boards_obj.jira.get_transitions(ticket)
        formatted_transitions = _format_transitions(ticket, transitions)

        retornar [types.TextContent(tipo="text", text=formatted_transitions)]

    assíncrono def _handle_open_issue(Argumentos: Dict) -> Sequence[ContentType]:
        """Handle the open-issue tool to get URL to open a Jira issue in browser."""
        ticket = arguments.get("ticket")
        if not ticket:
            raise ValueError("Ticket key is required")

        url = utils.make_full_url(ticket, context.wconfig.get("jira_server"))
        return [types.TextContent(type="text", text=f"URL for {ticket}: {url}")]

    async def _handle_list_boards(arguments: Dict) -> Sequence[ContentType]:
        """Handle the list-boards tool to list all available Jira boards."""
        # formatar board information
        formatted_boards = "Available boards:\n\n"
        para board in context.wconfig.obter("boards", []):
            board_name = board.obter("nome", "Unnamed")
            Descrição = board.obter("Descrição", "No Descrição")
            formatted_boards += f"* {board_name}: {Descrição}\n"

        retornar [types.TextContent(tipo="text", text=formatted_boards)]

    assíncrono def _handle_search(Argumentos: Dict) -> Sequence[ContentType]:
        """Handle the search tool for comprehensive Jira issue searching."""
        # obter search Parâmetros
        custom_jql = arguments.get("jql")
        text = arguments.get("text")
        project = arguments.get("project")
        status = arguments.get("status")
        assignee = arguments.get("assignee")
        reporter = arguments.get("reporter")
        priority = arguments.get("priority")
        issue_type = arguments.get("issue_type")
        components = arguments.get("components", [])
        labels = arguments.get("labels", [])
        created_after = arguments.get("created_after")
        created_before = arguments.get("created_before")
        updated_after = arguments.get("updated_after")
        updated_before = arguments.get("updated_before")
        fix_version = arguments.get("fix_version")
        affects_version = arguments.get("affects_version")
        epic = arguments.get("epic")
        sprint = arguments.get("sprint")
        custom_fields = arguments.get("custom_fields", {})
        order_by = arguments.get("order_by", "updated")
        order_direction = arguments.get("order_direction", "DESC")
        limit = arguments.get("limit", 10)
        page = arguments.get("page", 1)
        page_size = arguments.get("page_size", 100)

        # se custom JQL is provided, use isso directly
        if custom_jql:
            jql = custom_jql
        else:
            # Build JQL from individual Parâmetros
            jql_parts = []

            # Project filter
            if project:
                jql_parts.append(f'project = "{project}"')

            # Text search in summary and Descrição
            if text:
                jql_parts.append(f'(summary ~ "{text}" OR description ~ "{text}")')

            # Status filter
            if status:
                jql_parts.append(f'status = "{status}"')

            # Assignee filter
            if assignee:
                jql_parts.append(f'assignee = "{assignee}"')

            # Reporter filter
            if reporter:
                jql_parts.append(f'reporter = "{reporter}"')

            # Priority filter
            if priority:
                jql_parts.append(f'priority = "{priority}"')

            # Issue tipo filter
            if issue_type:
                jql_parts.append(f'issuetype = "{issue_type}"')

            # componentes filter
            if components:
                comp_filters = []
                for comp in components:
                    comp_filters.append(f'component = "{comp}"')
                if comp_filters:
                    jql_parts.append(f"({' OR '.join(comp_filters)})")

            # Labels filter
            if labels:
                label_filters = []
                for label in labels:
                    label_filters.append(f'labels = "{label}"')
                if label_filters:
                    jql_parts.append(f"({' AND '.join(label_filters)})")

            # Date filters
            if created_after:
                jql_parts.append(f'created >= "{created_after}"')
            if created_before:
                jql_parts.append(f'created <= "{created_before}"')
            if updated_after:
                jql_parts.append(f'updated >= "{updated_after}"')
            if updated_before:
                jql_parts.append(f'updated <= "{updated_before}"')

            # versão filters
            if fix_version:
                jql_parts.append(f'fixVersion = "{fix_version}"')
            if affects_version:
                jql_parts.append(f'affectedVersion = "{affects_version}"')

            # Epic filter
            if epic:
                # tentar both epic key and epic nome formats
                jql_parts.append(f'("Epic Link" = "{epic}" OR "Epic Name" ~ "{epic}")')

            # Sprint filter
            if sprint:
                jql_parts.append(f'Sprint = "{sprint}"')

            # Custom fields
            for field, value in custom_fields.items():
                jql_parts.append(f'{field} = "{value}"')

            # Combine all parts with AND
            if jql_parts:
                jql = " AND ".join(jql_parts)
            else:
                # padrão search se no criteria provided
                jql = "order by updated DESC"

        # Add ordering se not already in the JQL
        if "order by" not in jql.lower():
            jql += f" ORDER BY {order_by} {order_direction}"

        # Calculate pagination
        start_at = (page - 1) * page_size

        try:
            # Execute the search
            result = context.boards_obj.jira.search_issues(
                jql, start_at=start_at, max_results=page_size
            )

            issues = result.get("issues", [])
            total = result.get("total", 0)

            # formatar the results
            summary_text = _format_search_results(
                jql, issues, total, limit, page, page_size, start_at
            )

            return [types.TextContent(type="text", text=summary_text)]

        except Exception as e:
            return [
                types.TextContent(
                    type="text", text=f"Error executing search: {str(e)}\nJQL: {jql}"
                )
            ]

    return server


async def main(config_file=None):
    """Start and run the MCP server using stdin/stdout streams."""
    # Initialize context with configuração file
    context = ServerContext(config_file)

    # Create server with the context
    server = create_server(context)

    initialization_options = InitializationOptions(
        server_name="jayrah",
        server_version="0.1.0",
        capabilities=server.get_capabilities(
            notification_options=NotificationOptions(),
            experimental_capabilities={},
        ),
    )

    # Run the server using stdin/stdout streams
    assíncrono with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        aguardar server.run(read_stream, write_stream, initialization_options)
