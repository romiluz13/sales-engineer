# Claude Agents SDK Research

## Overview

The Claude Agent SDK is Anthropic's official SDK for programmatically building AI agents with Claude Code's capabilities. Available in Python and TypeScript.

| Attribute | Python | TypeScript |
|---|---|---|
| Package | `claude-agent-sdk` (PyPI) | `@anthropic-ai/claude-agent-sdk` (npm) |
| Version | 0.1.33 | 0.2.37 |
| Repository | anthropics/claude-agent-sdk-python (4,691 stars) | anthropics/claude-agent-sdk-typescript (761 stars) |
| Requirements | Python 3.10+ | Node.js 18+ |

The SDK bundles the Claude Code CLI automatically. It works by communicating with a bundled Claude Code process via subprocess/stdin transport.

## 1. Project Structure

### Minimal Project (Python)
```
my-agent/
  pyproject.toml          # Dependencies: claude-agent-sdk
  .env                    # ANTHROPIC_API_KEY
  agent.py                # Main agent code
  prompts/                # System prompt text files
  .claude/                # Claude Code config directory
    agents/               # Filesystem-based agent definitions (.md)
    commands/             # Custom slash commands
    settings.json         # Project-level settings
```

### SDK Source Structure (Python)
| File | Purpose |
|---|---|
| `__init__.py` | Public API exports, `tool()` decorator, `create_sdk_mcp_server()` |
| `query.py` | `query()` function for one-shot interactions |
| `client.py` | `ClaudeSDKClient` class for bidirectional interactive conversations |
| `types.py` | All type definitions |
| `_errors.py` | Error classes |

### Official Demo Projects (claude-agent-sdk-demos)
| Demo | Description |
|---|---|
| hello-world | Simplest TS setup |
| research-agent | Multi-agent system with lead + researcher/data-analyst/report-writer (Python) |
| email-agent | IMAP email assistant |
| resume-generator | Document generation |

## 2. Agent Definition

### ClaudeAgentOptions (Key Fields)
```python
@dataclass
class ClaudeAgentOptions:
    tools: list[str] | ToolsPreset | None = None
    allowed_tools: list[str]
    disallowed_tools: list[str]
    system_prompt: str | SystemPromptPreset | None = None
    mcp_servers: dict[str, McpServerConfig] | str | Path
    permission_mode: PermissionMode | None = None  # "default"|"acceptEdits"|"plan"|"bypassPermissions"
    continue_conversation: bool = False
    resume: str | None = None
    max_turns: int | None = None
    max_budget_usd: float | None = None
    model: str | None = None
    agents: dict[str, AgentDefinition] | None = None  # SUBAGENTS
    cwd: str | Path | None = None
    hooks: dict[HookEvent, list[HookMatcher]] | None = None
```

### AgentDefinition (Subagent)
```python
@dataclass
class AgentDefinition:
    description: str       # Used by orchestrator to choose agent
    prompt: str            # System prompt
    tools: list[str] | None = None
    model: Literal["sonnet", "opus", "haiku", "inherit"] | None = None
```

### System Prompt Modes
1. Plain string (replaces default prompt entirely)
2. Preset: `{"type": "preset", "preset": "claude_code"}`
3. Preset + append: `{"type": "preset", "preset": "claude_code", "append": "..."}`

## 3. Tool Integration

### Built-in Tools
Read, Write, Edit, Bash, Glob, Grep, LS, WebFetch, WebSearch, Task (subagents), NotebookEdit, TodoWrite, Skill

### Custom Tools via @tool decorator
```python
from claude_agent_sdk import tool, create_sdk_mcp_server

@tool("lookup_customer", "Look up a customer by email", {"email": str})
async def lookup_customer(args):
    return {"content": [{"type": "text", "text": f"Customer: {result}"}]}

sales_tools = create_sdk_mcp_server(name="sales", version="1.0.0", tools=[lookup_customer])
options = ClaudeAgentOptions(
    mcp_servers={"sales": sales_tools},
    allowed_tools=["mcp__sales__lookup_customer"]
)
```

### External MCP Servers
```python
mcp_servers={"crm": {"type": "stdio", "command": "python", "args": ["-m", "crm_server"]}}
```

## 4. Multi-Agent Orchestration

### Pattern: Lead Agent + Subagents
1. Define sub-agents with `AgentDefinition`
2. Main agent (orchestrator) uses `Task` tool to spawn sub-agents
3. Sub-agents run as child processes
4. Inter-agent communication via FILES (write to shared directories)

```python
options = ClaudeAgentOptions(
    system_prompt="You are a lead coordinator...",
    allowed_tools=["Task"],
    agents={
        "researcher": AgentDefinition(
            description="Researches customer needs",
            prompt="You are a researcher...",
            tools=["WebSearch", "Write"],
            model="haiku"
        ),
        "writer": AgentDefinition(
            description="Creates proposals",
            prompt="You are a writer...",
            tools=["Read", "Write", "Glob"],
            model="sonnet"
        ),
    }
)
```

### File-Based Communication Pattern (from research-agent demo)
```
files/
  research_notes/   # Researchers write here
  data/             # Analyst writes here
  charts/           # Analyst saves charts
  reports/          # Writer creates final output
```

## 5. Conversation Management

### query() - Stateless One-Shot
```python
async for message in query(prompt="...", options=options):
    print(message)
```

### ClaudeSDKClient - Stateful Interactive
```python
async with ClaudeSDKClient(options=options) as client:
    await client.query("First question")
    async for msg in client.receive_response():
        print(msg)
    await client.query("Follow-up")  # Context preserved
```

Features: session resume, fork, file checkpointing, budget control, dynamic model switching.

## 6. Key Takeaways for Sales Agent

1. Use `ClaudeSDKClient` for interactive multi-turn dialogue
2. Custom tools via `@tool` + `create_sdk_mcp_server()` for future CRM integration
3. Multi-agent architecture supported: lead coordinator + specialized subagents
4. Python SDK is more mature (4,691 vs 761 stars)
5. System prompts should be fully custom (not preset) for domain-specific agents
6. Budget control built-in via `max_turns` and `max_budget_usd`
7. Hooks provide lifecycle control points
