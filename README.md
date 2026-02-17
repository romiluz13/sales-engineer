# 🎯 Sales Agent

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-305%20passing-brightgreen.svg)](tests/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Claude Agent SDK](https://img.shields.io/badge/powered%20by-Claude%20Agents%20SDK-blueviolet.svg)](https://github.com/anthropics/anthropic-sdk-python)

**AI-powered B2B sales assistant that automates the entire sales cycle from research to follow-ups.**

Built on Claude Agents SDK with a beautiful terminal interface (Typer + Rich) and optional web UI (Streamlit).

---

## ✨ Features

- **🤖 Multi-Agent Orchestration**: 6 specialist AI agents working together (Lead Orchestrator + Research + Personas + Messaging + Outreach + Pipeline + Follow-ups)
- **🔍 Real Web Research**: Live company intelligence via Bright Data MCP integration
- **🎭 Buyer Personas**: AI-generated stakeholder profiles tailored to each prospect
- **✉️ Sales Messaging**: Email templates, call scripts, and value propositions
- **📊 Deal Qualification**: MEDDPICC framework for pipeline management
- **📅 Follow-up Automation**: Trigger-based cadences for multi-touch campaigns
- **💻 Modern Terminal UI**: Beautiful CLI with colors, tables, spinners (Typer + Rich)
- **🌐 Web Interface**: Optional Streamlit chat interface for conversational interaction
- **💾 File-Based Storage**: JSON + Markdown persistence in local folders
- **⚡ Cost-Effective**: ~25¢ per full prospect cycle

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.10+**
- **Anthropic API Key** ([get one here](https://console.anthropic.com/))
- **Virtual environment** (recommended)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/romiluz13/sales-engineer.git
cd sales-engineer

# 2. Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -e .

# 4. Set up your API key
echo "ANTHROPIC_API_KEY=your-api-key-here" > .env

# 5. Verify installation
sales-agent --help
```

### Your First Command

```bash
# Create a prospect
sales-agent prospect new "Slack" -w "https://slack.com" -p high

# Run AI research
sales-agent research "Slack"

# View results
sales-agent status "Slack"
```

**Expected output:**
- Company intelligence saved to `data/prospects/slack/research/`
- Research summary, funding info, market analysis, competitors
- Cost: ~2¢

---

## 🎬 5-Minute Demo

Run the automated demo to see the entire sales cycle:

```bash
bash demo.sh
```

This will automatically:
1. ✅ Create a Slack prospect
2. 🔍 Run AI research on the company
3. 🎭 Build buyer personas
4. ✉️ Generate email templates
5. 📅 Plan outreach cadence
6. 📊 Qualify the deal (MEDDPICC)
7. 🔔 Set up follow-up triggers

**Cost:** ~25¢ | **Time:** ~5 minutes

---

## 🏗️ Architecture

### Multi-Agent Pattern

```
┌─────────────────────────────────────────────────────────┐
│              Lead Agent Orchestrator                     │
│          (Routes requests to specialists)                │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┴────────────┐
        │                         │
   ┌────▼────┐              ┌────▼────┐
   │ Haiku   │              │ Sonnet  │
   │ (fast)  │              │(creative)│
   └────┬────┘              └────┬────┘
        │                         │
┌───────┴─────────────────────────┴──────────┐
│                                             │
│  1. Researcher (Haiku)                      │
│     • Web scraping via Bright Data         │
│     • Company intel, funding, competitors  │
│                                             │
│  2. Persona Builder (Sonnet)                │
│     • Stakeholder analysis                  │
│     • Buyer profile generation              │
│                                             │
│  3. Message Crafter (Sonnet)                │
│     • Email templates                       │
│     • Call scripts, value props             │
│                                             │
│  4. Outreach Planner (Sonnet)               │
│     • Multi-touch cadences                  │
│     • Channel strategy (email, call, LI)    │
│                                             │
│  5. Pipeline Manager (Sonnet)               │
│     • MEDDPICC qualification                │
│     • Deal scoring                          │
│                                             │
│  6. Follow-up Coordinator (Sonnet)          │
│     • Trigger-based automation              │
│     • Nurture sequences                     │
│                                             │
└─────────────────────────────────────────────┘
                     │
                     ▼
           ┌─────────────────┐
           │  File Storage   │
           │  JSON + MD      │
           └─────────────────┘
```

### Workflow Stages

1. **Research** → Gather company intelligence
2. **Personas** → Identify buyer stakeholders
3. **Messaging** → Create tailored content
4. **Outreach** → Plan multi-touch campaigns
5. **Pipeline** → Qualify and score deals
6. **Follow-ups** → Automate nurture sequences

Each stage reads from and writes to the prospect's folder (`data/prospects/{company}/`).

---

## 💻 Usage - Terminal (Primary Interface)

### Prospect Management

```bash
# Create a new prospect
sales-agent prospect new "GitHub" -w "https://github.com" -p high

# List all prospects
sales-agent prospect list

# Select active prospect
sales-agent prospect select "GitHub"

# View prospect status
sales-agent status "GitHub"
```

### Sales Workflow Commands

```bash
# Run individual stages
sales-agent research "GitHub"        # Gather company intel
sales-agent personas "GitHub"        # Build buyer profiles
sales-agent messaging "GitHub"       # Generate sales content
sales-agent outreach "GitHub"        # Plan campaign cadence
sales-agent pipeline "GitHub"        # Qualify deal
sales-agent follow-ups "GitHub"      # Set up automation

# Run all stages at once
sales-agent full-cycle "GitHub"      # Complete sales cycle (~25¢)
```

### Advanced Usage

```bash
# View pipeline dashboard
sales-agent dashboard

# Get help on any command
sales-agent research --help

# View prospect data files
cat data/prospects/github/research/research_summary.md
cat data/prospects/github/personas/personas.json
cat data/prospects/github/messaging/email_templates.json
```

**Learn more:** See [`README_TERMINAL.md`](README_TERMINAL.md) for detailed CLI reference.

---

## 🌐 Usage - Web Interface (Secondary)

### Launch Streamlit App

```bash
source .venv/bin/activate
streamlit run src/sales_agent/web/app.py
```

Your browser will open to `http://localhost:8501`.

### Features

- **💬 Conversational UI**: Chat naturally with AI agents
- **🎨 Beautiful Output**: Rich formatting embedded in Streamlit
- **📁 Prospect Selector**: Switch between prospects in sidebar
- **💾 Auto-Save**: Conversation history persisted automatically
- **📥 Export**: Download chat history as JSON

### Example Commands

```
Research Slack
Build personas
Create messaging
Plan outreach
Manage pipeline
Schedule follow-ups
```

**Learn more:** See [`README_WEB.md`](README_WEB.md) for web interface documentation.

---

## 📁 Project Structure

```
cc100x-test-app/
├── src/
│   └── sales_agent/
│       ├── agents/          # 6 specialist agents
│       ├── cli.py          # Typer CLI entry point
│       ├── tui/            # Rich terminal UI components
│       ├── web/            # Streamlit web interface
│       ├── core/           # Orchestrator + workflow engine
│       ├── models/         # Data models (Pydantic)
│       ├── prompts/        # Agent system prompts
│       ├── tools/          # Agent tools (file I/O, search)
│       └── utils/          # Helpers
├── tests/                  # 305 passing tests
│   ├── test_agents/        # Agent behavior tests
│   ├── test_integration/   # Full-cycle integration tests
│   ├── test_models/        # Data model tests
│   ├── test_tools/         # Tool function tests
│   ├── test_tui/           # Terminal UI tests
│   ├── test_ui/            # Rich UI component tests
│   ├── test_web/           # Web interface tests
│   ├── test_cli.py         # CLI integration tests
│   ├── test_orchestrator.py # Orchestrator tests
│   ├── test_prospect_manager.py # Prospect management tests
│   ├── test_session.py     # Session management tests
│   └── test_utils*.py      # Utility function tests
├── data/
│   └── prospects/          # Prospect folders
│       └── {company}/
│           ├── manifest.json
│           ├── research/
│           ├── personas/
│           ├── messaging/
│           ├── outreach/
│           ├── pipeline/
│           └── follow_ups/
├── docs/                   # Architecture & plans
├── demo.sh                 # Automated demo script
├── pyproject.toml          # Python dependencies
├── QUICKSTART.md           # Quick start guide
├── README_TERMINAL.md      # Terminal interface docs
└── README_WEB.md           # Web interface docs
```

---

## 🧪 Development

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with verbose output
pytest tests/ -v

# Run specific test suite
pytest tests/test_agents/ -v

# Run with coverage
pytest tests/ --cov=src/sales_agent

# Current status: 305/305 tests passing ✅
```

### Test Coverage

| Module | Tests | Coverage |
|--------|-------|----------|
| Agents | 75 | 6 specialist + orchestrator |
| CLI | 60 | All Typer commands |
| TUI | 50 | Rich terminal components |
| Web | 35 | Streamlit interface |
| Core | 50 | Workflow engine |
| Models | 35 | Data models & validation |

### Code Quality

```bash
# Run linter
ruff check src/

# Run type checker
mypy src/

# Format code
ruff format src/
```

### Project Conventions

- **Testing**: pytest with async support
- **CLI**: Typer for commands, Rich for output
- **Models**: Pydantic for validation
- **Storage**: JSON for data, Markdown for narratives
- **Agents**: Claude Agent SDK (Haiku for research, Sonnet for creative)

---

## 💰 Pricing

Per-prospect costs (approximate):

| Stage | Model | Cost |
|-------|-------|------|
| Research | Haiku | ~2¢ |
| Personas | Sonnet | ~8¢ |
| Messaging | Sonnet | ~8¢ |
| Outreach | Sonnet | ~4¢ |
| Pipeline | Sonnet | ~4¢ |
| Follow-ups | Sonnet | ~4¢ |
| **Full Cycle** | **Mixed** | **~25¢** |

**Your test budget:** $2 = 8-10 full prospect cycles

*Costs based on Claude API pricing as of Feb 2025.*

---

## 📚 Documentation

- **[QUICKSTART.md](QUICKSTART.md)** - 60-second setup guide
- **[README_TERMINAL.md](README_TERMINAL.md)** - Terminal interface reference
- **[README_WEB.md](README_WEB.md)** - Web interface guide
- **[TERMINAL_REFERENCE.md](TERMINAL_REFERENCE.md)** - Command cheat sheet
- **[docs/plans/](docs/plans/)** - Architecture plans and design docs

---

## 🛠️ Troubleshooting

### "sales-agent: command not found"

```bash
# Activate virtual environment first
source .venv/bin/activate

# Reinstall in editable mode
pip install -e .
```

### "ANTHROPIC_API_KEY not found"

```bash
# Check your .env file
cat .env | grep ANTHROPIC_API_KEY

# If missing, add your key
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env
```

### "No such prospect"

```bash
# Create the prospect first
sales-agent prospect new "Company Name" -w "https://company.com" -p high

# Or list existing prospects
sales-agent prospect list
```

### Tests failing

```bash
# Reinstall with dev dependencies
pip install -e ".[dev]"

# Run tests with verbose output
pytest tests/ -v
```

### Web app not loading

```bash
# Check Streamlit installation
pip install streamlit

# Try a different port
streamlit run src/sales_agent/web/app.py --server.port 8502
```

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Write tests for new functionality
4. Ensure all tests pass (`pytest tests/`)
5. Run linter and formatter (`ruff check .` && `ruff format .`)
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Development Setup

```bash
# Clone your fork
git clone https://github.com/your-username/sales-engineer.git
cd sales-engineer

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Credits

Built with:

- **[Claude Agents SDK](https://github.com/anthropics/anthropic-sdk-python)** - Multi-agent orchestration
- **[Typer](https://typer.tiangolo.com/)** - Modern CLI framework
- **[Rich](https://rich.readthedocs.io/)** - Beautiful terminal output
- **[Streamlit](https://streamlit.io/)** - Web interface
- **[Bright Data MCP](https://brightdata.com/)** - Web research integration
- **[Pydantic](https://docs.pydantic.dev/)** - Data validation

Special thanks to the Anthropic team for Claude and the Agent SDK.

---

## 🚀 What's Next?

Ready to try it? Pick your interface:

### Terminal (Recommended for Power Users)

```bash
source .venv/bin/activate
sales-agent prospect new "Stripe" -w "https://stripe.com" -p high
sales-agent full-cycle "Stripe"
```

### Web (Recommended for Conversational Interaction)

```bash
source .venv/bin/activate
streamlit run src/sales_agent/web/app.py
```

**Have questions?** Check the [QUICKSTART.md](QUICKSTART.md) or explore the [documentation](docs/).

---

**Built with ❤️ using Claude Agents SDK**
