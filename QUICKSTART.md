# 🚀 Quick Start - Sales Agent CLI

## ⚡ 60-Second Setup

```bash
# 1. Navigate to project
cd ~/Dev/cc100x-test-app

# 2. Activate virtual environment (ALWAYS do this first!)
source .venv/bin/activate

# 3. Run a command - that's it!
sales-agent prospect list
```

**Your API key is already configured in `.env`** ✓

---

## 🎬 Run the Impressive Demo (5 minutes)

```bash
cd ~/Dev/cc100x-test-app
source .venv/bin/activate
bash demo.sh
```

This will automatically:
- Create a Slack prospect
- Run AI research on the company
- Build buyer personas
- Generate email templates
- Plan outreach cadence
- Qualify the deal
- Set up follow-ups

**All automatically! Cost: ~25¢**

---

## 🎯 Real-Life Scenario: Your First Prospect

### Example 1: Research GitHub as a Sales Prospect

```bash
source .venv/bin/activate

# Create prospect
sales-agent prospect new "GitHub" -w "https://github.com" -p high

# Research the company
sales-agent research "GitHub"
# → Claude Haiku gathers: revenue, team size, industry, market position

# Build personas (who you'll sell to)
sales-agent personas "GitHub"
# → Claude Sonnet creates: VP Engineering, DevOps Lead, Security Officer

# Generate messaging
sales-agent messaging "GitHub"
# → Email templates, call scripts, pain point mapping

# View your work
sales-agent status "GitHub"
```

### Example 2: Full Sales Cycle in One Command

```bash
# Do everything at once
sales-agent full-cycle "Figma"
# → Research + Personas + Messaging + Outreach + Pipeline + Follow-ups
# → All 6 stages run automatically (~35¢ total)
```

---

## 📊 Commands Reference

### Prospect Management
```bash
sales-agent prospect new "Company Name" -w "https://company.com" -p high
sales-agent prospect list
sales-agent prospect select "Company Name"
```

### Sales Workflow
```bash
sales-agent research "Company Name"
sales-agent personas "Company Name"
sales-agent messaging "Company Name"
sales-agent outreach "Company Name"
sales-agent pipeline "Company Name"
sales-agent follow-ups "Company Name"
sales-agent full-cycle "Company Name"  # All stages at once
```

### Info & Status
```bash
sales-agent status "Company Name"
sales-agent prospect list
```

---

## 💰 Cost Breakdown

Per prospect cycle:
- Research: ~1-2¢
- Personas: ~5-10¢
- Messaging: ~5-10¢
- Outreach: ~3-5¢
- Pipeline: ~3-5¢
- Follow-ups: ~3-5¢

**Total: ~20-35¢ per prospect**

Your test budget: **$2** = 50-100 prospects

---

## 🔐 API Key Configuration

Your API key is already in `.env`:
```
ANTHROPIC_API_KEY=sk-ant-api03-...
```

**Loaded automatically when you run commands ✓**

Verify it works:
```bash
sales-agent research "Slack"
```

---

## 📁 Data Storage

All prospect data saved to: `data/prospects/{company-name}/`

```
data/prospects/github/
├── manifest.json
├── research/
│   ├── company.json
│   ├── industry.json
│   └── research_summary.md
├── personas/
├── messaging/
├── outreach/
├── pipeline/
└── follow_ups/
```

View your data:
```bash
cat data/prospects/slack/research/research_summary.md
```

---

## 🎨 Features (Now Available)

✅ Modern Typer CLI with beautiful help
✅ Rich terminal output (colors, tables, spinners)
✅ Claude Agent SDK orchestration (6 specialists)
✅ Real web research via Bright Data MCP
✅ JSON + Markdown data persistence
✅ Multi-touch sales campaigns
✅ Deal qualification (MEDDPICC)
✅ Trigger-based follow-ups

---

## 🐛 Troubleshooting

### "sales-agent: command not found"
```bash
source .venv/bin/activate
pip install -e .
```

### "ANTHROPIC_API_KEY not found"
```bash
cat .env | grep ANTHROPIC_API_KEY
# If empty: recreate .env with your key
```

### "No such prospect"
```bash
sales-agent prospect new "Company" -w "https://company.com" -p high
```

---

## 🚀 You're Ready!

Just activate the venv and start running commands. Everything is configured. Enjoy! ✨
