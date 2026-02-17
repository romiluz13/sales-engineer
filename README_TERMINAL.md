# 🎯 Run Sales Agent Directly in Terminal

> **No Claude Code IDE required.** Just your terminal and this app.

---

## 🚀 Quick Start (30 seconds)

```bash
# Step 1: Navigate to project
cd ~/Dev/cc100x-test-app

# Step 2: Activate Python environment
source .venv/bin/activate

# Step 3: Run a command!
sales-agent prospect new "Slack" -w "https://slack.com" -p high
```

**That's it.** Your Sales Agent is now running in the terminal.

---

## 📖 What is This?

A **multi-agent AI sales assistant** that runs entirely as a CLI app:

- **6 specialist agents** (Research, Personas, Messaging, Outreach, Pipeline, Follow-ups)
- **Built with Claude Agent SDK** (not Claude Code)
- **Bright Data MCP integration** (real web scraping)
- **100% local data storage** (in `data/prospects/`)
- **Cost:** ~20-35¢ per prospect

---

## ⚡ Essential Commands

### Create & Manage Prospects

```bash
# Create a new prospect
sales-agent prospect new "GitHub" -w "https://github.com" -p high

# List all prospects
sales-agent prospect list

# Switch to a prospect
sales-agent prospect select "GitHub"

# Check status
sales-agent status "GitHub"
```

### Run Sales Stages

```bash
# Research (scrapes web for company intel)
sales-agent research "GitHub"

# Build buyer personas
sales-agent personas "GitHub"

# Create sales messaging
sales-agent messaging "GitHub"

# Plan outreach cadence
sales-agent outreach "GitHub"

# Track pipeline
sales-agent pipeline "GitHub"

# Schedule follow-ups
sales-agent follow-ups "GitHub"

# Run all 6 stages at once
sales-agent full-cycle "GitHub"
```

### View Data

```bash
# Full pipeline dashboard
sales-agent dashboard

# Get help
sales-agent --help

# Help on specific command
sales-agent research --help
```

---

## 📁 Where Does Data Go?

Everything saves to local folders:

```
~/Dev/cc100x-test-app/data/prospects/

github/
├── manifest.json              # Prospect info
├── research/
│   ├── company.json          # Company intel
│   ├── industry.json         # Market context
│   └── research_summary.md   # Executive narrative
├── personas/                  # Buyer personas
├── messaging/                 # Email templates, scripts
├── outreach/                  # Contact cadence plan
├── pipeline/                  # Deal tracking
├── follow_ups/                # Follow-up schedule
└── notes/                     # Agent notes

slack/
├── manifest.json
├── research/
... (same structure for each prospect)
```

---

## 🧬 How It Works

```
Terminal Command
    ↓
Click CLI Framework
    ↓
Sales Agent Orchestrator
    ↓
Claude Agent SDK
    ↓
Specialist Agent (Haiku or Sonnet model)
    ↓
Bright Data MCP Tools (web scraping, search)
    ↓
Save to data/prospects/{company}/
```

**Key:** It's **100% Claude Agent SDK**, not Claude Code orchestration. Claude Code is just the development tool.

---

## 💡 Example Workflow

```bash
$ source .venv/bin/activate

# Create prospect
$ sales-agent prospect new "Notion" -w "https://notion.so" -p high
Created prospect: Notion (notion)

# Research it
$ sales-agent research "Notion"
Starting research for Notion...
(Scrapes web, extracts: company info, funding, competitors, market trends)

# Check what was found
$ cat data/prospects/notion/research/research_summary.md

# Build personas
$ sales-agent personas "Notion"
(Analyzes company structure, builds buyer stakeholder personas)

# Create messaging
$ sales-agent messaging "Notion"
(Generates personalized value props, email templates, call scripts)

# Continue with outreach, pipeline, follow-ups
$ sales-agent outreach "Notion"
$ sales-agent pipeline "Notion"
$ sales-agent follow-ups "Notion"

# View status
$ sales-agent status "Notion"

# Or run everything at once next time
$ sales-agent full-cycle "Figma"
```

---

## 🛠️ Troubleshooting

### "sales-agent: command not found"
```bash
# Forgot to activate environment
source .venv/bin/activate
```

### "ANTHROPIC_API_KEY not found"
```bash
# Create .env file
echo "ANTHROPIC_API_KEY=your-key-here" > .env
```

### "No such prospect"
```bash
# Create it first
sales-agent prospect new "Company"

# Or list existing
sales-agent prospect list
```

### Want to run tests?
```bash
pytest tests/           # All tests
pytest tests/ -v        # Verbose
pytest tests/ -k cli    # Just CLI tests
```

---

## 📊 Pricing

Each prospect costs approximately:

| Stage | Cost |
|-------|------|
| Research (Haiku) | ~2¢ |
| Personas (Sonnet) | ~8¢ |
| Messaging (Sonnet) | ~8¢ |
| Outreach (Sonnet) | ~4¢ |
| Pipeline (Sonnet) | ~4¢ |
| Follow-ups (Sonnet) | ~4¢ |
| **Full Cycle** | **~30¢** |

Your $2 test budget = 6-7 full cycles

---

## 📚 Learn More

- **Setup Guide:** See `QUICKSTART.md`
- **Command Reference:** See `TERMINAL_REFERENCE.md`
- **Auto Demo:** Run `bash demo.sh`

---

## ✅ What's Included

✓ Click CLI framework
✓ 6 Claude Agent SDK agents
✓ Bright Data MCP web scraping
✓ Prospect folder management
✓ JSON + Markdown data storage
✓ 248 passing tests
✓ Full documentation

---

## 🚀 Next Steps

```bash
# 1. Activate
source .venv/bin/activate

# 2. Create a prospect
sales-agent prospect new "Shopify" -w "https://shopify.com" -p high

# 3. Run a stage
sales-agent research "Shopify"

# 4. Check results
cat data/prospects/shopify/research/research_summary.md

# 5. Run everything
sales-agent full-cycle "Stripe"
```

---

**That's everything you need.** Open your terminal and start using the Sales Agent! 🎉
