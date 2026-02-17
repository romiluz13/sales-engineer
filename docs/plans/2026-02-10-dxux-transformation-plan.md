# DX/UX Transformation Plan: Typer + Rich Terminal UI

**Date:** 2026-02-10
**Phase:** Planning
**Status:** Ready for Implementation
**Audience:** Sales Representatives (non-technical, need intuitive UX)

---

## Executive Summary

Transform the basic Click CLI into a production-grade Terminal User Interface (TUI) that makes sales reps eager to use it. By adopting Typer (modern CLI framework) and Rich (beautiful terminal rendering), we'll create an interactive, real-time, visually cohesive experience inspired by industry leaders like Qodo, Amazon Q CLI, and LazyGit. The transformation prioritizes **clarity-first design**, **guided workflows**, and **beautiful defaults** that require zero configuration.

**Expected Outcome:** Sales reps experience immediate visual feedback, understand next steps without reading docs, and complete prospect workflows 3-4x faster than current CLI.

---

## Architecture Design

### Current Architecture (Click-based)
```
Terminal Input
    ↓
Click Router (cli.py: 304 lines)
    ↓
Command Handlers (raw click.echo)
    ↓
Plain Text Output
```

**Problems:**
- No visual hierarchy (all output looks the same)
- No progress indication (users don't know if agent is working)
- No interactive guidance (requires command memorization)
- No real-time feedback (blocking execution)

### Target Architecture (Typer + Rich + AsyncIO)
```
┌─────────────────────────────────────────────────────────┐
│ CLI Entry Point (Typer)                                 │
│ - Type-safe command routing                             │
│ - Automatic help generation                             │
│ - Subcommand structure (prospect, workflow, utility)    │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ Command Handler Layer (src/sales_agent/tui/commands/)   │
│ - Welcome context (Rich Panel)                          │
│ - Interactive prompts (questionary)                     │
│ - Progress spinners (Rich Live)                         │
│ - Orchestrator execution (async)                        │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────┐
│ Rich Rendering Engine (src/sales_agent/ui/)             │
│ - Live updates (dashboard real-time monitoring)         │
│ - Color-coded status (✓ success, ⚠ warning, ✗ error)   │
│ - Formatted tables (research results, pipeline state)   │
│ - Progress indicators (spinners during execution)       │
│ - Panels & ASCII art (beautiful welcome screens)        │
└─────────────────────────────────────────────────────────┘
```

### Key Design Principles

1. **Separation of Concerns**
   - **Routing Layer** (Typer): Parse commands, validate inputs
   - **Command Layer** (handlers): Orchestrate UX flow
   - **Rendering Layer** (Rich): Output formatting, live updates
   - **Execution Layer** (existing Orchestrator): Unchanged business logic

2. **Non-Breaking Transition**
   - Typer wraps Click commands (backward compatible)
   - Existing `sales-agent research "Company"` syntax remains unchanged
   - New interactive features are additive (CLI still works non-interactively)
   - Existing tests continue to pass

3. **Async-First Streaming**
   - Real-time spinner while agent executes
   - Live output as agent produces results (no blocking)
   - Progress percentage for long-running operations
   - Status updates: "Researching... (2/5 sources scraped)"

---

## Feature Breakdown: 8 Key Features

### 1. **Beautiful Title Screen** (Priority: HIGH | Phase: 1)
**Objective:** First impression sets tone for modern, confident tool

- ASCII art banner (similar to Claude Code)
- Welcome message with version info
- Quick command hints below banner
- Color-coded (blue/cyan accent)
- Shown on `sales-agent` (no args) or `sales-agent --welcome`

**Design:**
```
╔═══════════════════════════════════════╗
║  🎯 SALES AGENT                       ║
║  AI-Powered B2B Sales Assistant      ║
║  v0.1.0 (Beta)                       ║
╚═══════════════════════════════════════╝

Quick Start:
  sales-agent prospect new "Company"
  sales-agent research "Company"
  sales-agent dashboard

For help: sales-agent --help
```

**Unblocks:** All other features (sets visual standard)

---

### 2. **Interactive Prospect Selection** (Priority: HIGH | Phase: 2)
**Objective:** Guided workflow for choosing company (replaces string argument)

- `sales-agent research` (no company name) → shows interactive menu
- Uses questionary for multi-select/choose
- Displays prospect list with current status inline
- Keyboard navigation (↑↓ to select, Enter to confirm)

**Design:**
```
Which prospect would you like to research?
  ▶ GitHub (High | research → personas)
    Slack (Medium | no stages)
    Stripe (High | research → complete)

  [Select with ↑↓, press Enter]
```

**Unblocks:** Real-time progress, Formatted output

---

### 3. **Real-Time Progress Indicator** (Priority: HIGH | Phase: 3)
**Objective:** Show user that agent is working (live feedback)

- Spinner animation while agent executes
- Status message updates: "Researching... (2/5 sources)"
- Progress percentage for operations with known steps
- Color-coded status (blue for running, green for done)

**Design:**
```
⠋ Researching GitHub...
  Finding company info | Analyzing revenue | Checking competitors
  [████░░░░░░░░░░░░] 30%

✓ Research complete in 45 seconds
```

**Unblocks:** Formatted output, Dashboard mode

---

### 4. **Formatted Output Tables & Panels** (Priority: HIGH | Phase: 1)
**Objective:** Structure data for immediate comprehension

- Research results in panels (Company Info, Market, Competitors)
- Personas as formatted table (Role | Needs | Pain Points)
- Pipeline as dashboard table (Company | Stage | Status | Progress)
- Markdown formatting where applicable (bold, italics, code blocks)

**Design:**
```
┌─ RESEARCH RESULTS ─────────────────────────┐
│ Company: GitHub                            │
│ Industry: Developer Tools                  │
│ Founded: 2008 | Employees: 3,000+         │
│ Revenue: Est. $500M (private)             │
└────────────────────────────────────────────┘

┌─ MARKET POSITION ──────────────────────────┐
│ #1 Git repository platform (93% DevOps)   │
│ Growing: +15% YoY in enterprise adoptions │
└────────────────────────────────────────────┘
```

**Unblocks:** Color-coded status, Next steps CTAs

---

### 5. **Dashboard Mode (Live Table)** (Priority: MEDIUM | Phase: 4)
**Objective:** Monitor all prospects real-time without running full-cycle

- `sales-agent dashboard` shows live table of all prospects
- Real-time updates: refreshes every 2 seconds
- Columns: Company | Stage | Priority | Stages Completed | Status
- Color-coded rows (green=on-track, yellow=needs-attention, red=blocked)
- Keyboard shortcuts: ← → to sort, q to quit, ? for help

**Design:**
```
┌─ ALL PROSPECTS ────────────────────────────────────────────┐
│ Company      Stage       Priority Status                   │
├────────────────────────────────────────────────────────────┤
│ GitHub       personas    High     ✓ On Track               │
│ Slack        research    Medium   ⚠ In Progress            │
│ Stripe       complete    High     ✓ Done                   │
│ Notion       new         Low      ℹ Not Started            │
└────────────────────────────────────────────────────────────┘

[Press ? for shortcuts, q to quit]
```

**Unblocks:** Keyboard shortcuts

---

### 6. **Color-Coded Status** (Priority: HIGH | Phase: 1)
**Objective:** Status comprehension at a glance

- **Green (✓)**: Success, completed, on-track
- **Yellow (⚠)**: Warning, in-progress, needs-review
- **Red (✗)**: Error, blocked, failed
- **Blue (ℹ)**: Info, next-step, suggestion

Applied to:
- Stage indicators in tables
- Progress spinners during execution
- Error messages and warnings
- Success confirmations

**Design:**
```
✓ [GREEN] Research complete
⚠ [YELLOW] 2 sources failed (trying alternatives)
✗ [RED] Pipeline stage blocked (missing personas)
ℹ [BLUE] Next: Would you like to build personas? [Y/n]
```

**Unblocks:** Next steps CTAs

---

### 7. **Next Steps CTAs (Interactive Prompts)** (Priority: MEDIUM | Phase: 2)
**Objective:** Guide users to obvious next action

- After `research` completes: "Continue to personas? [Y/n]"
- After `personas` completes: "Generate messaging? [Y/n]"
- After any stage: Show 2-3 recommended next steps
- Prompt-driven flow (no need to exit and re-run commands)

**Design:**
```
✓ Research complete for GitHub

What would you like to do next?
  1. Build buyer personas
  2. View research summary
  3. Return to dashboard
  4. Exit

  [Select 1-4 or press q]
```

**Unblocks:** Dashboard mode

---

### 8. **Keyboard Shortcuts & Help** (Priority: LOW | Phase: 4)
**Objective:** Power-user navigation

- `?` in dashboard: Show shortcuts
- `← →` in dashboard: Navigate previous/next prospect
- `q` anywhere: Quit gracefully
- `↑ ↓` in prompts: Navigate menu
- `Ctrl+C` graceful exit: Show "Interrupted. Goodbye."

**Design:**
```
KEYBOARD SHORTCUTS
  ?        Show this help
  ←  →     Previous/Next prospect
  ↑  ↓     Navigate menu
  q        Quit
  Ctrl+C   Exit (graceful)

[Press any key to close]
```

**Unblocks:** Nothing (final polish)

---

## Phase 1-4 Detailed Breakdown

### Phase 1: Foundation (Typer + Basic Rich)
**Duration Estimate:** Days 1-2
**Objective:** Replace Click with Typer, add Rich formatting to existing commands

#### 1.1 Dependencies & Setup
**Files to Modify:**
- `pyproject.toml`: Add Typer, Rich, questionary, asyncio

**New Dependencies:**
```
typer[all]>=0.9.0          # CLI framework (includes Click under hood)
rich>=13.7.0               # Terminal rendering
questionary>=1.10.0        # Interactive prompts
```

**Action:**
```bash
# In pyproject.toml [project] dependencies section
# Replace: "click>=8.0" with the above 3 packages
```

#### 1.2 Create UI Module Structure
**New Files:**
- `src/sales_agent/ui/__init__.py` (empty)
- `src/sales_agent/ui/console.py` (Rich Console singleton)
- `src/sales_agent/ui/styles.py` (Color schemes, themes)
- `src/sales_agent/ui/components.py` (Reusable Rich panels/tables)
- `src/sales_agent/ui/messages.py` (Status/error/success messages)

**`console.py` Design:**
```python
from rich.console import Console

console = Console()
# Use: console.print("[green]✓ Success[/green]")
```

**`styles.py` Design:**
```python
STATUS_SUCCESS = "green"
STATUS_WARNING = "yellow"
STATUS_ERROR = "red"
STATUS_INFO = "cyan"

ICON_SUCCESS = "✓"
ICON_WARNING = "⚠"
ICON_ERROR = "✗"
ICON_INFO = "ℹ"
```

**`components.py` Design:**
```python
def title_screen(version: str) -> Panel:
    """Return ASCII art title screen as Rich Panel"""

def format_table(headers: list, rows: list) -> Table:
    """Format data as Rich Table with styling"""

def error_panel(message: str) -> Panel:
    """Wrap error in styled panel"""
```

**`messages.py` Design:**
```python
def success(msg: str):
    console.print(f"[green]✓[/green] {msg}")

def warning(msg: str):
    console.print(f"[yellow]⚠[/yellow] {msg}")

def error(msg: str):
    console.print(f"[red]✗[/red] {msg}")
```

#### 1.3 Create TUI Module Structure
**New Files:**
- `src/sales_agent/tui/__init__.py` (empty)
- `src/sales_agent/tui/app.py` (Typer app instance + main routes)
- `src/sales_agent/tui/commands/__init__.py` (empty)
- `src/sales_agent/tui/commands/prospect.py` (prospect subcommands)
- `src/sales_agent/tui/commands/workflow.py` (research, personas, etc.)
- `src/sales_agent/tui/commands/utility.py` (dashboard, status, setup)

**`app.py` Design:**
```python
from typer import Typer
from sales_agent.ui.components import title_screen

app = Typer(
    name="sales-agent",
    help="AI-powered B2B sales assistant",
    no_args_is_help=False,  # Custom handling for no args
)

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """Main entry point"""
    if ctx.invoked_subcommand is None:
        # Show title screen
        console.print(title_screen(__version__))
```

#### 1.4 Migrate Click Commands to Typer
**Files to Modify:**
- `src/sales_agent/cli.py` (entry point, delegate to Typer)

**New Structure:**
```python
# src/sales_agent/cli.py (simplified)
from sales_agent.tui.app import app

def cli():
    """Typer app entry point"""
    app()

# Setup script entry: sales-agent = "sales_agent.cli:cli"
```

**`prospect.py` Design (Example Migration):**
```python
# Old Click:
@click.group()
def prospect(ctx):
    pass

@prospect.command("new")
@click.argument("company_name")
def prospect_new(ctx, company_name):
    pass

# New Typer:
prospect_app = Typer()

@prospect_app.command("new")
def new(company_name: str):
    """Create a new prospect account."""
    # Same logic, Rich-formatted output
    console.print(f"[green]✓[/green] Created: {company_name}")

app.add_typer(prospect_app, name="prospect")
```

#### 1.5 Add Beautiful Formatting to All Output
**Files to Modify:**
- `src/sales_agent/tui/commands/*.py`

**Pattern:**
```python
# Before:
click.echo(f"Created prospect: {name}")
click.echo(print_table(headers, rows))

# After:
console.print(f"[green]✓[/green] Created prospect: {name}")
table = Table(title="Prospects")
for header in headers:
    table.add_column(header)
for row in rows:
    table.add_row(*row)
console.print(table)
```

#### 1.6 TDD Test Structure (Phase 1)

**Test Files to Create:**
- `tests/test_ui/__init__.py`
- `tests/test_ui/test_console.py`
- `tests/test_ui/test_components.py`
- `tests/test_ui/test_messages.py`
- `tests/test_tui/__init__.py`
- `tests/test_tui/test_app.py`
- `tests/test_tui/test_commands_prospect.py`

**Test Names (no implementation yet):**

```python
# tests/test_ui/test_console.py
def test_console_singleton_exists():
    """Verify Rich console is available"""

def test_console_print_does_not_raise():
    """Verify console.print() works without errors"""

# tests/test_ui/test_components.py
def test_title_screen_returns_panel():
    """Verify title_screen returns Rich Panel"""

def test_title_screen_contains_version():
    """Verify version info in title screen"""

def test_format_table_returns_table():
    """Verify format_table returns Rich Table"""

def test_format_table_has_headers():
    """Verify table contains correct headers"""

def test_error_panel_returns_panel():
    """Verify error_panel creates styled panel"""

# tests/test_ui/test_messages.py
def test_success_message_includes_checkmark():
    """Verify success() prints ✓ symbol"""

def test_warning_message_includes_icon():
    """Verify warning() prints ⚠ symbol"""

def test_error_message_includes_icon():
    """Verify error() prints ✗ symbol"""

# tests/test_tui/test_app.py
def test_app_is_typer_instance():
    """Verify app is Typer instance"""

def test_app_main_shows_title_when_no_args():
    """Verify title screen shown on no arguments"""

def test_app_help_works():
    """Verify --help still functional"""

# tests/test_tui/test_commands_prospect.py
def test_prospect_new_command_exists():
    """Verify 'prospect new' command available"""

def test_prospect_new_creates_prospect():
    """Verify prospect created from command"""

def test_prospect_new_output_formatted():
    """Verify output uses Rich formatting"""

def test_prospect_list_returns_table():
    """Verify prospect list shows as table"""
```

#### 1.7 Integration Points
**Backward Compatibility Checklist:**
- ✓ Old Click commands still work: `sales-agent prospect new "Company"`
- ✓ Existing tests pass with Typer wrapper
- ✓ Existing Orchestrator unchanged
- ✓ Existing agents unchanged
- ✓ data/prospects/ folder structure unchanged

**Validation Command (Phase 1):**
```bash
# Should still work exactly like before:
sales-agent prospect new "Test Company" -w "https://test.com" -p high
sales-agent prospect list
sales-agent status "Test Company"

# New output format:
✓ Created prospect: Test Company

Test Company | new | high |
```

#### 1.8 Files Summary (Phase 1)

| File | Type | Purpose | Est. Lines |
|------|------|---------|------------|
| src/sales_agent/ui/__init__.py | New | Package marker | 0 |
| src/sales_agent/ui/console.py | New | Rich console singleton | 5-10 |
| src/sales_agent/ui/styles.py | New | Color/icon constants | 20-30 |
| src/sales_agent/ui/components.py | New | Reusable Rich components | 80-100 |
| src/sales_agent/ui/messages.py | New | Status message helpers | 30-40 |
| src/sales_agent/tui/__init__.py | New | Package marker | 0 |
| src/sales_agent/tui/app.py | New | Typer app + main | 50-60 |
| src/sales_agent/tui/commands/__init__.py | New | Package marker | 0 |
| src/sales_agent/tui/commands/prospect.py | New | Prospect commands | 100-120 |
| src/sales_agent/tui/commands/workflow.py | New | Workflow commands | 150-180 |
| src/sales_agent/tui/commands/utility.py | New | Utility commands | 100-130 |
| src/sales_agent/cli.py | Modified | Delegate to Typer | 10-20 |
| pyproject.toml | Modified | Add dependencies | +3 lines |
| tests/test_ui/test_console.py | New | Console tests | 15-20 |
| tests/test_ui/test_components.py | New | Component tests | 30-40 |
| tests/test_ui/test_messages.py | New | Message tests | 20-30 |
| tests/test_tui/test_app.py | New | App tests | 25-35 |
| tests/test_tui/test_commands_prospect.py | New | Prospect command tests | 40-50 |

**Red → Green → Refactor Cycle:**
1. Write test (RED)
2. Implement minimum to pass (GREEN)
3. Add Rich formatting (REFACTOR)
4. Validate backward compatibility

---

### Phase 2: Interactive Workflows
**Duration Estimate:** Days 3-4
**Objective:** Add questionary prompts, interactive menus, welcome context

#### 2.1 Interactive Prospect Selection
**New Files:**
- `src/sales_agent/ui/prompts.py` (questionary wrappers)

**`prompts.py` Design:**
```python
import questionary

def select_prospect(prospects: list) -> str:
    """Interactive prospect selection menu"""
    # Returns company name selected

def confirm_action(message: str) -> bool:
    """Yes/No confirmation"""

def next_steps_menu(options: list) -> int:
    """Multi-option menu (1-4 choices)"""
```

**Usage in Commands:**
```python
# Before (non-interactive):
sales-agent research "GitHub"

# After (interactive fallback):
sales-agent research  # If no company provided
# → Prompts: "Which prospect would you like to research?"
# → Displays list with status
# → Returns to command execution
```

#### 2.2 Welcome Context Panels
**Modify:**
- `src/sales_agent/tui/commands/workflow.py`

**Pattern:**
```python
@app.command()
def research(company_name: str = None):
    """Research a prospect company."""
    # If no company, use interactive prompt
    if not company_name:
        company_name = select_prospect(get_all_prospects())

    # Show context panel
    console.print(Panel(
        f"[bold]Researching: {company_name}[/bold]\n"
        f"Mode: Deep research\n"
        f"Sources: Web scraping + public data",
        title="[cyan]Research Workflow[/cyan]"
    ))

    # Execute with progress
    execute_with_spinner(research_agent, company_name)
```

#### 2.3 TDD Test Structure (Phase 2)

```python
# tests/test_ui/test_prompts.py
def test_select_prospect_returns_company_name():
    """Verify prospect selection returns string"""

def test_select_prospect_shows_status():
    """Verify status displayed in prompt"""

def test_confirm_action_returns_bool():
    """Verify confirmation returns boolean"""

def test_next_steps_menu_returns_int():
    """Verify menu selection returns valid option"""

# tests/test_tui/test_commands_workflow.py
def test_research_without_company_prompts():
    """Verify interactive prompt shown if no company"""

def test_research_shows_welcome_context():
    """Verify context panel displayed"""

def test_research_shows_spinner():
    """Verify progress spinner shown during execution"""

def test_personas_after_research_prompts_next_steps():
    """Verify 'Continue to personas?' prompt"""

def test_next_steps_menu_executes_selection():
    """Verify selected next step executes"""
```

#### 2.4 Files Summary (Phase 2)

| File | Type | Purpose |
|------|------|---------|
| src/sales_agent/ui/prompts.py | New | Questionary wrappers |
| tests/test_ui/test_prompts.py | New | Prompt tests |
| tests/test_tui/test_commands_workflow.py | New | Workflow interaction tests |
| (Modified) src/sales_agent/tui/commands/*.py | Modify | Add prompts/context |

---

### Phase 3: Real-Time Streaming & Async
**Duration Estimate:** Days 5-6
**Objective:** Add spinners during execution, streaming output, async support

#### 3.1 Live Progress Spinner
**New File:**
- `src/sales_agent/ui/progress.py`

**Design:**
```python
from rich.spinner import Spinner
from rich.live import Live

def spinner_context(message: str):
    """Context manager for progress spinner"""
    spinner = Spinner("dots", text=message)
    with Live(spinner, refresh_per_second=10):
        yield
```

**Usage:**
```python
with spinner_context("Researching GitHub..."):
    result = orchestrator.research("github")
```

#### 3.2 Async Execution
**Modify:**
- `src/sales_agent/tui/commands/workflow.py`

**Pattern:**
```python
import asyncio

async def execute_workflow_async(agent_func, company_slug: str):
    """Execute agent with real-time streaming"""
    with spinner_context(f"Executing..."):
        result = await asyncio.to_thread(agent_func, company_slug)
    return result

@app.command()
def research(company_name: str):
    """Research a prospect."""
    # Async execution with spinner
    asyncio.run(execute_workflow_async(research_agent, slug))
```

#### 3.3 Progress Updates
**Modify:**
- `src/sales_agent/ui/progress.py`

**Design:**
```python
class ProgressTracker:
    def __init__(self, total_steps: int, message: str):
        self.total = total_steps
        self.current = 0
        self.message = message

    def update(self, step: int):
        """Update progress: step 1 of 5"""
        self.current = step
        percent = (self.current / self.total) * 100
        console.print(f"{message}... ({self.current}/{self.total}) [{percent}%]")
```

#### 3.4 TDD Test Structure (Phase 3)

```python
# tests/test_ui/test_progress.py
def test_spinner_context_creates_spinner():
    """Verify spinner displays"""

def test_spinner_context_exits_cleanly():
    """Verify spinner stops after block"""

def test_progress_tracker_initializes():
    """Verify tracker tracks steps"""

def test_progress_tracker_updates():
    """Verify progress updates correctly"""

def test_progress_tracker_calculates_percent():
    """Verify percentage calculation"""

# tests/test_tui/test_commands_async.py
def test_research_executes_async():
    """Verify async execution works"""

def test_research_shows_spinner():
    """Verify spinner visible during execution"""

def test_research_completes_successfully():
    """Verify result returned after async"""

def test_research_handles_errors_gracefully():
    """Verify error handling in async"""
```

#### 3.5 Files Summary (Phase 3)

| File | Type | Purpose |
|------|------|---------|
| src/sales_agent/ui/progress.py | New | Spinner & progress tracking |
| tests/test_ui/test_progress.py | New | Progress tests |
| tests/test_tui/test_commands_async.py | New | Async execution tests |
| (Modified) src/sales_agent/tui/commands/*.py | Modify | Use async/spinner |

---

### Phase 4: Dashboard & Polish
**Duration Estimate:** Days 7-8
**Objective:** Live dashboard, keyboard shortcuts, final refinement

#### 4.1 Dashboard Live Table
**New File:**
- `src/sales_agent/tui/commands/dashboard.py`

**Design:**
```python
from rich.live import Live
from rich.table import Table
import time

@app.command()
def dashboard():
    """Show live pipeline dashboard"""
    with Live(auto_refresh=True, refresh_per_second=2):
        while True:
            table = Table(title="Prospect Pipeline")
            # ... populate table from prospect data
            console.print(table)
            time.sleep(2)
```

#### 4.2 Keyboard Shortcuts
**Modify:**
- `src/sales_agent/tui/commands/dashboard.py`

**Design:**
```python
def handle_keyboard_input():
    """Listen for keyboard shortcuts"""
    # ← → : Previous/Next
    # ? : Help
    # q : Quit
    # Implemented using blessed or similar
```

#### 4.3 Color Status Indicators
**Modify:**
- `src/sales_agent/ui/styles.py`
- All table rendering

**Pattern:**
```python
def status_color(stage: str) -> str:
    """Return color code based on stage"""
    colors = {
        "complete": "green",
        "in_progress": "yellow",
        "blocked": "red",
        "new": "cyan"
    }
    return colors.get(stage, "white")
```

#### 4.4 TDD Test Structure (Phase 4)

```python
# tests/test_tui/test_commands_dashboard.py
def test_dashboard_command_exists():
    """Verify dashboard command available"""

def test_dashboard_displays_table():
    """Verify table shown"""

def test_dashboard_includes_all_prospects():
    """Verify all prospects in table"""

def test_dashboard_shows_correct_columns():
    """Verify Company | Stage | Priority | Status columns"""

def test_dashboard_color_codes_status():
    """Verify status colors applied"""

def test_dashboard_keyboard_shortcut_q_quits():
    """Verify q quits gracefully"""

def test_dashboard_keyboard_shortcut_help():
    """Verify ? shows help"""

def test_dashboard_keyboard_navigation_works():
    """Verify ← → navigation"""
```

#### 4.5 Files Summary (Phase 4)

| File | Type | Purpose |
|------|------|---------|
| src/sales_agent/tui/commands/dashboard.py | New | Dashboard implementation |
| tests/test_tui/test_commands_dashboard.py | New | Dashboard tests |
| (Modified) src/sales_agent/ui/styles.py | Modify | Add status colors |
| (Modified) src/sales_agent/tui/commands/*.py | Modify | Polish & refinement |

---

## Complete File Changes Matrix

### New Files to Create

| Path | Purpose | Key Functions/Classes |
|------|---------|----------------------|
| `src/sales_agent/ui/__init__.py` | UI Package marker | (empty) |
| `src/sales_agent/ui/console.py` | Rich Console singleton | `console` |
| `src/sales_agent/ui/styles.py` | Color/icon constants | `STATUS_SUCCESS`, `ICON_SUCCESS`, etc. |
| `src/sales_agent/ui/components.py` | Reusable Rich components | `title_screen()`, `format_table()`, `error_panel()` |
| `src/sales_agent/ui/messages.py` | Status message helpers | `success()`, `warning()`, `error()`, `info()` |
| `src/sales_agent/ui/prompts.py` | Questionary wrappers | `select_prospect()`, `confirm_action()`, `next_steps_menu()` |
| `src/sales_agent/ui/progress.py` | Progress tracking | `spinner_context()`, `ProgressTracker` |
| `src/sales_agent/tui/__init__.py` | TUI Package marker | (empty) |
| `src/sales_agent/tui/app.py` | Typer app + main routes | `app` (Typer instance), `main()` |
| `src/sales_agent/tui/commands/__init__.py` | Commands package | (empty) |
| `src/sales_agent/tui/commands/prospect.py` | Prospect subcommands | `new()`, `list()`, `select()` |
| `src/sales_agent/tui/commands/workflow.py` | Workflow commands | `research()`, `personas()`, `messaging()`, `outreach()`, `pipeline()`, `follow_ups()`, `full_cycle()` |
| `src/sales_agent/tui/commands/utility.py` | Utility commands | `status()`, `dashboard()`, `setup()` |
| `src/sales_agent/tui/commands/dashboard.py` | Dashboard implementation | `dashboard()` (with live updates) |
| `tests/test_ui/__init__.py` | UI test package | (empty) |
| `tests/test_ui/test_console.py` | Console tests | 8-10 test functions |
| `tests/test_ui/test_components.py` | Component tests | 15-18 test functions |
| `tests/test_ui/test_messages.py` | Message tests | 8-10 test functions |
| `tests/test_ui/test_prompts.py` | Prompt tests | 10-12 test functions |
| `tests/test_ui/test_progress.py` | Progress tests | 12-14 test functions |
| `tests/test_tui/__init__.py` | TUI test package | (empty) |
| `tests/test_tui/test_app.py` | App tests | 12-15 test functions |
| `tests/test_tui/test_commands_prospect.py` | Prospect command tests | 15-18 test functions |
| `tests/test_tui/test_commands_workflow.py` | Workflow command tests | 20-25 test functions |
| `tests/test_tui/test_commands_async.py` | Async execution tests | 12-15 test functions |
| `tests/test_tui/test_commands_dashboard.py` | Dashboard tests | 15-18 test functions |

### Files to Modify

| Path | Changes | Rationale |
|------|---------|-----------|
| `pyproject.toml` | Add: typer, rich, questionary | New dependencies |
| `src/sales_agent/cli.py` | Replace Click routing with Typer delegation | Modernize entry point |
| `src/sales_agent/__init__.py` | Export Typer app | Make app accessible |
| `README_TERMINAL.md` | Update examples to show new output format | Document new UX |
| `TERMINAL_REFERENCE.md` | Add keyboard shortcuts section | Document shortcuts |

### Files NOT Modified (Backward Compatible)
- `src/sales_agent/config.py` ✓
- `src/sales_agent/core/orchestrator.py` ✓
- `src/sales_agent/core/prospect_manager.py` ✓
- `src/sales_agent/agents/` (all files) ✓
- `src/sales_agent/tools/` (all files) ✓
- `src/sales_agent/utils/` (may add `display_utils.py`) ✓
- `data/` (all files) ✓
- Existing test files (all continue to pass) ✓

---

## TDD Test Strategy

### Red → Green → Refactor Cycle (Per Phase)

**Phase 1 Example:**
```
1. RED: Write test_title_screen_returns_panel()
   → Import fails (component doesn't exist)

2. GREEN: Create components.py, implement title_screen()
   → Test passes

3. REFACTOR: Add color styling, ASCII art
   → Test still passes, UX improved
```

### Test Hierarchy

| Level | Test File | Scope |
|-------|-----------|-------|
| Unit | test_ui/test_*.py | Individual components |
| Unit | test_tui/test_app.py | Typer routing |
| Integration | test_tui/test_commands_*.py | Command handlers + components |
| E2E | test_tui/test_commands_workflow.py | Full user workflow |

### Integration Test Pattern

```python
# test_tui/test_commands_workflow.py
def test_research_full_workflow(tmp_path, monkeypatch):
    """E2E: User runs research, sees output, continues"""

    # 1. Setup
    monkeypatch.chdir(tmp_path)
    create_test_prospect("GitHub")

    # 2. Execute command
    runner = CliRunner()
    result = runner.invoke(app, ["research", "GitHub"])

    # 3. Verify
    assert result.exit_code == 0
    assert "✓" in result.output  # Rich formatting
    assert "Research complete" in result.output
```

### Validation Test Pattern

```python
# Verify backward compatibility
def test_old_click_syntax_still_works():
    """sales-agent prospect new 'Company' -w '...' -p high"""
    runner = CliRunner()
    result = runner.invoke(app, [
        "prospect", "new", "TestCo",
        "-w", "https://test.com",
        "-p", "high"
    ])
    assert result.exit_code == 0
```

---

## Risk Assessment Matrix

| Risk | Probability | Impact | Mitigation | Validation |
|------|-------------|--------|-----------|-----------|
| **Breaking Change in Click→Typer** | Medium | High | Use Typer's Click compatibility mode; comprehensive integration tests; test existing CLI commands | Run full test suite; manual smoke test of all 12 commands |
| **Terminal Performance (Rich Live)** | Low | Medium | Test on slow terminals; set `refresh_per_second=2` (not too aggressive); cache table data | Benchmark on SSH session, slow network |
| **Async Blocking in Existing Code** | Medium | High | Use `asyncio.to_thread()` for blocking I/O; don't force async on orchestrator layer | Unit tests for async execution; trace blocking operations |
| **Dependency Version Conflicts** | Low | Medium | Pin versions in pyproject.toml; test with uv.lock generation | Install in fresh venv, run tests |
| **Interactive Prompts in CI/CD** | Medium | Low | Detect non-TTY environments; skip prompts in CI (provide --company arg) | Set `TERM=dumb` in test env; verify non-interactive mode |
| **Keyboard Shortcut Conflicts** | Low | Low | Document all shortcuts; avoid system shortcuts (Ctrl+Z, etc.) | Manual testing on macOS, Linux |
| **Code Coverage Drop** | High | Medium | Write tests BEFORE implementation (TDD); aim for 85%+ coverage | `pytest --cov` after each phase |
| **User Confusion (New UX)** | Medium | Low | Include migration guide in README; show "New UI features" on first run | Feedback from 2-3 test users |

---

## Implementation Sequence

### Critical Path (Sequential Dependencies)

```
1. ✓ Phase 1: Foundation (Typer + Basic Rich)
   ├─ Must complete: UI module structure
   ├─ Must complete: TUI app + command routing
   └─ Unblocks: Everything else

2. ✓ Phase 2: Interactive Workflows
   ├─ Depends on: Phase 1 complete
   ├─ Adds: Prompts, welcome context
   └─ Unblocks: Phase 3 async execution

3. ✓ Phase 3: Real-Time Streaming
   ├─ Depends on: Phase 2 complete
   ├─ Adds: Spinners, async, progress
   └─ Unblocks: Phase 4 dashboard

4. ✓ Phase 4: Dashboard & Polish
   ├─ Depends on: Phase 3 complete
   ├─ Adds: Live table, keyboard shortcuts
   └─ No unblocks (final phase)
```

### Task Ordering (Within Each Phase)

**Phase 1:**
1. Update pyproject.toml (dependencies)
2. Create ui/ module (console, styles, components, messages)
3. Create tui/app.py (Typer instance + main routing)
4. Create tui/commands/ (prospect, workflow, utility)
5. Migrate cli.py to delegate to Typer
6. Write & run Phase 1 tests
7. Verify backward compatibility

**Phase 2:**
1. Create ui/prompts.py (questionary wrappers)
2. Update commands/ (add prompts to workflow)
3. Add welcome panels to commands
4. Write & run Phase 2 tests
5. Test interactive workflows end-to-end

**Phase 3:**
1. Create ui/progress.py (spinner + tracker)
2. Implement async execution wrapper
3. Update commands to use async + spinner
4. Write & run Phase 3 tests
5. Test streaming behavior

**Phase 4:**
1. Create commands/dashboard.py (live table)
2. Add keyboard shortcut handling
3. Implement color status indicators
4. Write & run Phase 4 tests
5. Final polish & refinement

---

## Rollout Plan

### Beta Testing (Week 1)
- **Audience:** 2-3 internal sales reps
- **Distribution:** Branch: `feature/tui-redesign`
- **Feedback:** "What's confusing? What's great?"
- **Duration:** 2-3 days of real usage
- **Metrics:** Time to complete full-cycle (baseline: 5 min → target: 2 min)

### Gradual Rollout (Week 2)
- **Phase A (50%):** Internal team uses new TUI
- **Phase B (100%):** Full rollout to all users
- **Fallback:** `--classic` flag to use old Click CLI (if needed)

### Monitoring
- Error logs: Track any crashes in Rich/Typer layer
- Feature usage: Monitor which commands are most used
- User feedback: GitHub issues, Slack channel
- Performance: Measure dashboard refresh latency

### Rollback Plan
If critical issues found:
1. Revert to commit before Typer merge
2. Keep all Phase 1 infrastructure (UI module)
3. Cherry-pick fixes in new PR
4. Re-test before next rollout

---

## Success Criteria

### Quantitative
| Metric | Target | Measurement |
|--------|--------|-------------|
| Test Coverage | ≥ 85% | `pytest --cov` |
| Backward Compatibility | 100% | All existing CLI commands work unchanged |
| Command Execution Speed | < 2% slower | Time existing `research` command |
| Dashboard Refresh Rate | ≥ 2 Hz | Monitor refresh on live data |
| Code Maintenance | -20% cognitive load | Reduced LOC, clearer separation of concerns |

### Qualitative
| Criterion | Evidence |
|-----------|----------|
| Sales rep satisfaction | Positive feedback from beta testers ("Great UX!") |
| Intuitive workflows | First-time users complete full-cycle without reading docs |
| Beautiful defaults | Output looks professional without any configuration |
| Clear next steps | Users never ask "What do I do now?" |
| Keyboard navigation | Power users can navigate dashboard without mouse |

### Code Quality
- All code follows existing project style
- No linting errors: `ruff check`, `black`
- Type hints on all public functions
- Docstrings on all UI components
- Test coverage ≥ 85%

---

## Memory Notes (For Workflow-Final Persistence)

### Learnings

1. **Modern CLI Converges on Stack**
   - Typer (CLI framework, type-safe)
   - Rich (rendering, real-time updates)
   - questionary (interactive prompts)
   - asyncio (concurrent execution, streaming)
   - This pattern is industry standard (Qodo, Amazon Q, LazyGit)

2. **Design-First Thinking**
   - Start with user journey, not code structure
   - Sales reps need clarity-first, beautiful-default approach
   - Non-technical users require guided workflows (multi-step prompts, not single commands)
   - Visual hierarchy (color, icons, panels) matters more than raw information

3. **Backward Compatibility is Critical**
   - Typer wraps Click under the hood
   - Existing commands syntax must work unchanged
   - Can't break 248 passing tests
   - Existing Orchestrator, agents, tools must remain untouched

4. **Separation of Concerns Architecture**
   - **UI Layer**: Rich components (console, tables, panels)
   - **TUI Layer**: Typer commands + handlers (routing, execution)
   - **Business Layer**: Orchestrator, agents (unchanged)
   - **Data Layer**: prospects/ folder structure (unchanged)
   - Layers communicate via well-defined interfaces

5. **TDD Cycle for Terminal UI**
   - Test fixtures for Rich output (check for colors, symbols)
   - Mock external dependencies (orchestrator, agent execution)
   - E2E tests verify full workflows (not just individual components)
   - Backward compatibility tests prevent regressions

### Patterns

1. **Rich Console as Singleton**
   - Create once in `ui/console.py`, import everywhere
   - Avoids multiple console instances
   - Enables consistent output formatting
   - Makes testing easier (can mock console in tests)

2. **Command Handler Structure**
   ```python
   @app.command()
   def workflow(company_name: str = None):
       # 1. Interactive prompt (if needed)
       # 2. Show context panel (welcome)
       # 3. Execute with spinner
       # 4. Format output with table/panel
       # 5. Ask next steps
   ```

3. **Async Execution Pattern**
   ```python
   def execute_with_spinner(agent_func, *args):
       with spinner_context("Working..."):
           result = asyncio.run(asyncio.to_thread(agent_func, *args))
       return result
   ```

4. **Color-Coding Semantic Meaning**
   - Green (✓) = Success, Done, On-track
   - Yellow (⚠) = Warning, In-progress, Needs-review
   - Red (✗) = Error, Blocked, Failed
   - Blue (ℹ) = Info, Next-step, Suggestion
   - Consistent across all output

5. **Interactive Workflow Pattern**
   - After each stage completes: Show results
   - Then ask: "What next?" (3-4 options)
   - User can continue or exit
   - Reduces command memorization

### Gotchas

1. **Typer Auto-Help Generation**
   - Typer generates `--help` automatically from docstrings
   - Don't add Click decorators + Typer decorators (conflict)
   - Use Typer-only patterns throughout

2. **Rich Live Display Blocking**
   - Can't use keyboard input while Live display running
   - Use separate input handler (questionary) before/after
   - Not suitable for interactive Real-time terminal (like vim/less)

3. **Asyncio + Blocking I/O**
   - Orchestrator/agents use blocking I/O (requests, file I/O)
   - Use `asyncio.to_thread()` to avoid blocking event loop
   - Don't try to make blocking code truly async (causes issues)

4. **Test Terminal Detection**
   - Interactive prompts fail in non-TTY environments (CI/CD)
   - Detect with `sys.stdin.isatty()`
   - Skip prompts in CI, use command-line args instead

5. **Color Code Terminal Compatibility**
   - Not all terminals support all colors/styles
   - Rich auto-detects capability level
   - Gracefully degrades on dumb terminals (fallback to plain text)
   - Test on SSH sessions to verify degradation works

### Verification Checklist

- [ ] Phase 1: All 304 lines of cli.py functionality migrated to Typer
- [ ] Phase 1: All existing tests pass (248/248)
- [ ] Phase 1: Backward compatibility verified (all 12 CLI commands work)
- [ ] Phase 1: Rich formatting visible in all output (✓, ⚠, ✗ symbols)
- [ ] Phase 2: Interactive prompts work in terminal
- [ ] Phase 2: Welcome panels display with proper styling
- [ ] Phase 3: Spinners animate during agent execution
- [ ] Phase 3: Async execution doesn't block terminal
- [ ] Phase 4: Dashboard table refreshes without flickering
- [ ] Phase 4: Keyboard shortcuts (q, ←, →, ?) work
- [ ] Overall: Code coverage ≥ 85%
- [ ] Overall: No breaking changes to existing APIs
- [ ] Overall: Documentation updated (README, TERMINAL_REFERENCE)

### Assumptions to Validate

1. **Sales reps want visual feedback**
   - Assumption: Non-technical users prefer spinners/colors over silent execution
   - Validation: Beta testing feedback
   - Alternative: If feedback negative, can make progress optional

2. **Typer + Rich stack is production-ready**
   - Assumption: Both are stable, well-maintained packages (>1.0 versions)
   - Validation: Check PyPI downloads, GitHub issues, last release date
   - Alternative: If issues found, can revert to Click (less friction)

3. **Interactive workflows reduce user friction**
   - Assumption: Users prefer guided prompts over memorizing commands
   - Validation: Beta testing: "Did prompts help or hinder?"
   - Alternative: If negative, can keep prompts optional (non-interactive mode)

4. **Async execution is necessary**
   - Assumption: Agent execution is slow enough to warrant progress indication
   - Validation: Measure actual execution time (research = 30-60 sec)
   - Alternative: If fast enough, simpler linear execution is fine

---

**Plan Created:** 2026-02-10
**Prepared for:** Team Lead Review
**Status:** Ready for Implementation
**Next Step:** ExitPlanMode (await approval)
