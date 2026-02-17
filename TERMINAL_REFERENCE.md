# 🖥️ Sales Agent - Terminal Reference Card

## One-Time Setup

```bash
# 1. Go to project
cd ~/Dev/cc100x-test-app

# 2. Activate virtual environment (ALWAYS do this first!)
source .venv/bin/activate

# 3. You're ready!
```

---

## Command Cheat Sheet

### Prospect Management
```bash
# Create
sales-agent prospect new "Company Name" -w "https://company.com" -p high

# List all
sales-agent prospect list

# Select active prospect
sales-agent prospect select "Company Name"
```

### Sales Stages (Pick Any)
```bash
# Research - Scrapes company info via Bright Data
sales-agent research "Company Name"

# Personas - Builds buyer personas
sales-agent personas "Company Name"

# Messaging - Creates email templates, call scripts
sales-agent messaging "Company Name"

# Outreach - Plans contact cadence
sales-agent outreach "Company Name"

# Pipeline - Tracks deal stages
sales-agent pipeline "Company Name"

# Follow-ups - Schedules follow-ups
sales-agent follow-ups "Company Name"
```

### Info & Status
```bash
# Full status of prospect
sales-agent status "Company Name"

# All prospects
sales-agent prospect list

# Pipeline view
sales-agent pipeline "Company Name"

# Dashboard
sales-agent dashboard

# Help on any command
sales-agent research --help
```

### Run Everything at Once
```bash
# Full 6-stage cycle
sales-agent full-cycle "Company Name"
```

---

## Real-World Example

```bash
# Activate
source .venv/bin/activate

# Create a prospect
sales-agent prospect new "Slack" -w "https://slack.com" -p high

# Research (searches web, scrapes content, extracts intel)
sales-agent research "Slack"

# View what was researched
cat data/prospects/slack/research/research_summary.md

# Continue with personas
sales-agent personas "Slack"

# Check status
sales-agent status "Slack"

# Or run everything at once
sales-agent full-cycle "Figma"
```

---

## Data Location

All data stored locally:
```
~/Dev/cc100x-test-app/data/prospects/

slack/
├── manifest.json
├── research/
│   ├── company.json
│   ├── industry.json
│   └── research_summary.md
├── personas/
├── messaging/
├── outreach/
├── pipeline/
├── follow_ups/
└── notes/
```

---

## What's Happening Behind The Scenes

```
Your CLI Command
    ↓
Click (Python CLI framework)
    ↓
Sales Agent Orchestrator
    ↓
Claude Agent SDK (creates agent instance)
    ↓
Agent Executes:
  - System prompt tells agent what to do
  - Calls tools (search_engine, scrape_as_markdown, etc.)
  - Bright Data MCP provides web scraping
    ↓
Results saved to data/prospects/{slug}/{stage}/
```

---

## Environment Requirements

### Must Have
- Python 3.10+
- `.venv` virtual environment
- `.env` file with `ANTHROPIC_API_KEY`

### Check These
```bash
# Python version
python3 --version

# Virtual env active? (should show .venv in prompt)
which python

# API key set?
grep ANTHROPIC_API_KEY .env
```

---

## Common Issues

### "sales-agent: command not found"
```bash
# Did you activate the venv?
source .venv/bin/activate
```

### "ANTHROPIC_API_KEY not found"
```bash
# Create .env
echo "ANTHROPIC_API_KEY=your-key-here" > .env
```

### "No such prospect"
```bash
# Create it first
sales-agent prospect new "Company"

# Or list existing
sales-agent prospect list
```

---

## Run Tests

```bash
# All tests
pytest tests/ -v

# Just CLI tests
pytest tests/test_cli.py -v

# Just research tests
pytest tests/ -k research -v

# Quick check
pytest tests/ -q
```

---

## Cost Per Prospect

| Stage | Model | Cost |
|-------|-------|------|
| Research | Haiku | ~1-2¢ |
| Personas | Sonnet | ~5-10¢ |
| Messaging | Sonnet | ~5-10¢ |
| Outreach | Sonnet | ~3-5¢ |
| Pipeline | Sonnet | ~3-5¢ |
| Follow-ups | Sonnet | ~3-5¢ |
| **Full Cycle** | Mixed | **~20-35¢** |

---

## Example Terminal Session

```bash
$ source .venv/bin/activate

$ sales-agent prospect new "Notion" -w "https://notion.so" -p high
Created prospect: Notion (notion)

$ sales-agent prospect list
ID       Company  Stage     Priority
-------  -------  --------  --------
notion   Notion   research  high

$ sales-agent research "Notion"
Starting research for Notion (slug: notion)...

$ sales-agent status "Notion"
Prospect: Notion (notion)
  Stage:    research
  Priority: high
  Next steps:
    - Ready to run 'personas' stage

$ sales-agent personas "Notion"
Starting personas for Notion (slug: notion)...

$ sales-agent pipeline "Notion"
Pipeline for Notion...

$ sales-agent dashboard
[Shows all prospects in pipeline]
```

---

## Key Points

✅ **100% Standalone** - No Claude Code needed
✅ **Pure CLI** - Just run `sales-agent` commands
✅ **Local Data** - Everything stored in `data/prospects/`
✅ **Bright Data MCP** - Real web scraping integrated
✅ **Claude Agent SDK** - 6 specialist agents under the hood
✅ **Cheap** - ~20-35¢ per full prospect cycle

---

**That's it! Just open terminal and run `sales-agent` commands.** 🚀
