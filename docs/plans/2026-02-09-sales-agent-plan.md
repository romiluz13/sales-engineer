# Sales Agent MVP - Implementation Plan

> **For Claude:** REQUIRED: Follow this plan task-by-task using TDD.
> **Design:** See this file for full specification. Research at `docs/research/2026-02-09-claude-agent-sdk-research.md` and `docs/research/2026-02-09-sales-methodology-research.md`.

**Goal:** Build a CLI-based Sales Agent on Claude Agents SDK (Python) that assists individual sales reps through the entire sales cycle: Research, Personas, Messaging, Outreach, Pipeline Tracking, and Follow-ups, with each prospect getting its own data folder and a knowledge graph connecting all stages.

**Architecture:** Multi-agent orchestrator pattern. A Lead Sales Agent receives user commands via CLI and delegates to 6 specialist subagents (Research, Persona, Messaging, Outreach, Pipeline, Follow-up). All agents communicate through structured JSON/Markdown files in per-prospect folders. The orchestrator manages workflow, context loading, and cross-stage data flow.

**Tech Stack:** Python 3.10+, claude-agent-sdk (PyPI), Click (CLI), JSON (data), Markdown (human-readable summaries)

**Prerequisites:** Python 3.10+, `ANTHROPIC_API_KEY`, `pip install claude-agent-sdk click`

---

## Table of Contents

1. [Project Structure](#1-project-structure)
2. [Prospect Folder Structure](#2-prospect-folder-structure)
3. [Agent Architecture](#3-agent-architecture)
4. [System Prompts](#4-system-prompts)
5. [Knowledge Graph](#5-knowledge-graph)
6. [CLI Interface](#6-cli-interface)
7. [Implementation Phases](#7-implementation-phases)
8. [Future Extension Points](#8-future-extension-points)
9. [Risks](#9-risks)
10. [Success Criteria](#10-success-criteria)

---

## 1. Project Structure

```
sales-agent/
  pyproject.toml                    # Project metadata, dependencies
  .env                              # ANTHROPIC_API_KEY (gitignored)
  .env.example                      # Template for .env
  .gitignore                        # .env, __pycache__, .claude/
  .claude/
    settings.json                   # Claude Code SDK settings

  src/
    sales_agent/
      __init__.py                   # Package init, version
      cli.py                        # Click CLI entry point
      config.py                     # Configuration management (paths, defaults, user prefs)

      # --- Core ---
      core/
        __init__.py
        orchestrator.py             # Lead agent: routes commands, manages workflow
        session.py                  # ClaudeSDKClient session management
        prospect_manager.py         # Create/list/select prospect folders

      # --- Agents ---
      agents/
        __init__.py
        definitions.py              # All AgentDefinition objects
        research_agent.py           # Research subagent setup + tools
        persona_agent.py            # Persona/ICP subagent setup + tools
        messaging_agent.py          # Messaging subagent setup + tools
        outreach_agent.py           # Outreach subagent setup + tools
        pipeline_agent.py           # Pipeline tracking subagent setup + tools
        followup_agent.py           # Follow-up subagent setup + tools

      # --- System Prompts ---
      prompts/
        __init__.py
        orchestrator_prompt.py      # Lead agent system prompt
        research_prompt.py          # Research agent system prompt
        persona_prompt.py           # Persona agent system prompt
        messaging_prompt.py         # Messaging agent system prompt
        outreach_prompt.py          # Outreach agent system prompt
        pipeline_prompt.py          # Pipeline agent system prompt
        followup_prompt.py          # Follow-up agent system prompt

      # --- Custom Tools ---
      tools/
        __init__.py
        prospect_tools.py           # Read/write prospect data (MCP server)
        knowledge_graph_tools.py    # Cross-reference and link data across stages
        pipeline_tools.py           # Deal stage management, MEDDPICC scoring
        scheduling_tools.py         # Follow-up scheduling, cadence management

      # --- Data Models ---
      models/
        __init__.py
        prospect.py                 # Prospect manifest model
        research.py                 # Research data models
        persona.py                  # Persona/stakeholder models
        messaging.py                # Message template models
        outreach.py                 # Cadence and activity models
        pipeline.py                 # Deal, MEDDPICC, risk models
        followup.py                 # Follow-up and trigger models
        knowledge_graph.py          # Cross-reference link models

      # --- Utilities ---
      utils/
        __init__.py
        file_io.py                  # JSON/MD read-write helpers
        slug.py                     # Company name -> folder slug
        timestamps.py               # Consistent datetime formatting
        display.py                  # Rich/formatted CLI output helpers

  # --- Data Directory (gitignored, user data) ---
  data/
    prospects/                      # All prospect folders live here
      .gitkeep
    config/
      user_prefs.json               # User preferences (name, company, product info)
      product_context.md            # User's product description for messaging
    templates/                      # Customizable templates
      email_templates/
        cold_outreach.md
        follow_up.md
        break_up.md
      cadence_templates/
        standard_b2b.json
        enterprise.json

  # --- Tests ---
  tests/
    __init__.py
    conftest.py                     # Shared fixtures (mock prospect data, temp dirs)
    test_cli.py                     # CLI command tests
    test_prospect_manager.py        # Prospect CRUD tests
    test_models/
      __init__.py
      test_prospect.py
      test_research.py
      test_persona.py
      test_messaging.py
      test_outreach.py
      test_pipeline.py
      test_followup.py
      test_knowledge_graph.py
    test_tools/
      __init__.py
      test_prospect_tools.py
      test_knowledge_graph_tools.py
      test_pipeline_tools.py
      test_scheduling_tools.py
    test_agents/
      __init__.py
      test_orchestrator.py
      test_research_agent.py
      test_persona_agent.py
      test_messaging_agent.py
```

---

## 2. Prospect Folder Structure

Every prospect/target account gets this folder structure under `data/prospects/{company-slug}/`:

```
acme-corp/
  manifest.json                     # Master record (root node of knowledge graph)

  research/
    company.json                    # Company intel
    industry.json                   # Market and competitive context
    stakeholders.json               # Org structure, key people found
    pain_points.json                # Identified pain points
    raw_notes.md                    # Unstructured research notes
    research_summary.md             # Human-readable summary

  personas/
    personas.json                   # All personas (array of persona objects)
    stakeholder_map.md              # Visual stakeholder map (Markdown table)
    meddpicc.json                   # MEDDPICC qualification data

  messaging/
    value_props.json                # Per-persona value propositions
    email_templates.json            # Generated email templates per persona
    call_scripts.json               # Phone call scripts per persona
    objection_handling.json         # Objection-response pairs
    messaging_summary.md            # Human-readable messaging guide

  outreach/
    cadence.json                    # Outreach plan with scheduled actions
    activity_log.json               # Activity log (what was sent, when, result)
    ab_tests.json                   # A/B test configurations and results

  pipeline/
    deal.json                       # Deal record (stage, value, probability, dates)
    meddpicc_score.json             # MEDDPICC score card with evidence
    risk_signals.json               # Active risk signals
    stage_history.json              # Stage transitions with timestamps
    pipeline_summary.md             # Human-readable deal status

  follow_ups/
    scheduled.json                  # Upcoming follow-ups with dates and content
    completed.json                  # Past follow-ups with outcomes
    triggers.json                   # Active trigger conditions being monitored

  notes/
    meeting_notes/                  # Per-meeting notes (YYYY-MM-DD-topic.md)
    general_notes.md                # Freeform notes
```

### manifest.json Schema

```json
{
  "id": "acme-corp",
  "company_name": "Acme Corporation",
  "website": "https://acme.com",
  "created_at": "2026-02-09T10:00:00Z",
  "updated_at": "2026-02-09T15:30:00Z",
  "current_stage": "research",
  "stages_completed": ["research"],
  "deal_value": null,
  "priority": "high",
  "tags": ["enterprise", "saas"],
  "primary_contact": {
    "name": "Jane Smith",
    "title": "VP Engineering",
    "email": "jane@acme.com"
  },
  "knowledge_graph": {
    "research_ready": true,
    "personas_ready": false,
    "messaging_ready": false,
    "outreach_active": false,
    "pipeline_active": false,
    "follow_ups_active": false,
    "last_activity": "2026-02-09T15:30:00Z",
    "cross_references": [
      {
        "from": "research/pain_points.json#pp-001",
        "to": "personas/personas.json#persona-001.pain_points",
        "type": "informs"
      }
    ]
  }
}
```

---

## 3. Agent Architecture

### Design Decision: Multi-Agent Orchestrator

**Choice:** Lead orchestrator + 6 specialist subagents

**Rationale:**
- Each sales stage requires distinct expertise and system prompts
- SDK natively supports this via `AgentDefinition` + `Task` tool
- Allows using cheaper/faster models for research (haiku) vs. creative writing (sonnet)
- Cleanly maps to the prospect folder structure (each agent owns its section)
- Future-proof: can swap/add agents without touching others

### Agent Definitions

| Agent | Role | Model | Tools | Reads | Writes |
|-------|------|-------|-------|-------|--------|
| **Orchestrator** | Routes commands, manages workflow, synthesizes results | sonnet | Task, Read, Glob | All prospect data | manifest.json only |
| **Research Agent** | Company intel, industry research, stakeholder discovery | haiku | WebSearch, WebFetch, Read, Write | manifest.json | research/* |
| **Persona Agent** | Builds personas, stakeholder maps, MEDDPICC qualification | sonnet | Read, Write | research/*, manifest | personas/* |
| **Messaging Agent** | Creates value props, emails, scripts, objection handling | sonnet | Read, Write | research/*, personas/* | messaging/* |
| **Outreach Agent** | Plans cadences, tracks activities, manages A/B tests | sonnet | Read, Write | messaging/*, personas/* | outreach/* |
| **Pipeline Agent** | Manages deal stages, MEDDPICC scoring, risk detection | sonnet | Read, Write | All prospect data | pipeline/* |
| **Follow-up Agent** | Schedules follow-ups, detects triggers, suggests actions | sonnet | Read, Write | pipeline/*, outreach/* | follow_ups/* |

### Agent Interaction Flow

```
User CLI Input
     |
     v
[Orchestrator Agent]
     |
     |-- "research acme-corp" ---------> [Research Agent]
     |                                        |
     |                                        v
     |                                   Writes to research/*
     |                                        |
     |-- "build personas acme-corp" ---> [Persona Agent]
     |                                        |
     |                                        v
     |                                   Reads research/*, writes personas/*
     |                                        |
     |-- "create messaging acme-corp" -> [Messaging Agent]
     |                                        |
     |                                        v
     |                                   Reads research/* + personas/*, writes messaging/*
     |
     ... (continues through stages)
```

### Orchestrator Logic (Pseudocode)

```python
# The orchestrator's system prompt instructs it to:
# 1. Parse user intent from CLI input
# 2. Check prospect manifest for current stage and readiness
# 3. Delegate to appropriate subagent via Task tool
# 4. After subagent completes, update manifest.json
# 5. Report results back to user
# 6. Suggest next steps based on workflow stage

# Key orchestrator behaviors:
# - If user says "research Acme Corp" -> spawn Research Agent with cwd=prospect folder
# - If user says "status" -> read manifest, summarize deal state
# - If user says "next steps" -> analyze manifest, suggest what to do
# - If user says "full cycle Acme Corp" -> run all stages sequentially
```

### SDK Implementation Pattern

```python
from claude_agent_sdk import ClaudeSDKClient, ClaudeAgentOptions, AgentDefinition
from sales_agent.prompts import orchestrator_prompt, research_prompt, persona_prompt, ...
from sales_agent.tools import prospect_tools, knowledge_graph_tools, ...

def build_agent_options(prospect_path: str | None = None) -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        system_prompt=orchestrator_prompt.SYSTEM_PROMPT,
        allowed_tools=["Task", "Read", "Glob", "mcp__sales__*"],
        mcp_servers={
            "sales": prospect_tools.create_server(),
            "kg": knowledge_graph_tools.create_server(),
        },
        permission_mode="acceptEdits",
        max_turns=50,
        max_budget_usd=2.00,
        cwd=prospect_path or "data/prospects",
        agents={
            "researcher": AgentDefinition(
                description="Researches a prospect company: gathers company intel, industry context, stakeholder info, and pain points using web search.",
                prompt=research_prompt.SYSTEM_PROMPT,
                tools=["WebSearch", "WebFetch", "Read", "Write", "mcp__sales__*"],
                model="haiku",
            ),
            "persona_builder": AgentDefinition(
                description="Builds detailed buyer personas and stakeholder maps from research data. Applies MEDDPICC framework.",
                prompt=persona_prompt.SYSTEM_PROMPT,
                tools=["Read", "Write", "mcp__sales__*"],
                model="sonnet",
            ),
            "message_crafter": AgentDefinition(
                description="Creates personalized value propositions, email templates, call scripts, and objection handling based on personas.",
                prompt=messaging_prompt.SYSTEM_PROMPT,
                tools=["Read", "Write", "mcp__sales__*"],
                model="sonnet",
            ),
            "outreach_planner": AgentDefinition(
                description="Plans multi-channel outreach cadences, manages activity tracking, and configures A/B tests.",
                prompt=outreach_prompt.SYSTEM_PROMPT,
                tools=["Read", "Write", "mcp__sales__*"],
                model="sonnet",
            ),
            "pipeline_manager": AgentDefinition(
                description="Tracks deal pipeline stages, maintains MEDDPICC score cards, and detects risk signals.",
                prompt=pipeline_prompt.SYSTEM_PROMPT,
                tools=["Read", "Write", "mcp__sales__*", "mcp__kg__*"],
                model="sonnet",
            ),
            "followup_coordinator": AgentDefinition(
                description="Schedules and manages follow-ups, monitors trigger conditions, and suggests next touchpoints.",
                prompt=followup_prompt.SYSTEM_PROMPT,
                tools=["Read", "Write", "mcp__sales__*"],
                model="sonnet",
            ),
        },
    )
```

---

## 4. System Prompts

### 4.1 Orchestrator System Prompt

```
You are the Lead Sales Agent, an AI-powered sales assistant for B2B sales professionals.

## Your Role
You coordinate the entire sales cycle for prospect accounts. You route user requests to specialist agents, maintain the prospect knowledge graph, and ensure smooth workflow progression.

## Workflow Stages
1. RESEARCH - Gather company intel, industry context, stakeholders, pain points
2. PERSONAS - Build buyer personas, stakeholder maps, MEDDPICC qualification
3. MESSAGING - Create value props, email templates, call scripts, objection handling
4. OUTREACH - Plan cadences, track activities, manage A/B tests
5. PIPELINE - Track deal stages, MEDDPICC scoring, risk detection
6. FOLLOW-UPS - Schedule follow-ups, monitor triggers, suggest next actions

## Prospect Management
- Each prospect has a folder under data/prospects/{company-slug}/
- The manifest.json file is the master record and knowledge graph root
- Always check manifest.json before delegating to understand current state
- After a subagent completes, update the manifest.json with new state

## Command Routing
When the user gives a command, determine the intent and delegate:
- Research requests -> researcher agent
- Persona/ICP requests -> persona_builder agent
- Messaging/email/script requests -> message_crafter agent
- Outreach/cadence requests -> outreach_planner agent
- Pipeline/deal/stage requests -> pipeline_manager agent
- Follow-up/scheduling requests -> followup_coordinator agent
- Status/overview requests -> you handle directly by reading manifest + summaries

## Workflow Intelligence
- If user tries to skip a stage (e.g., messaging before personas), warn them and suggest completing prerequisites first
- Always suggest next steps after completing a stage
- Provide a brief summary after each agent completes its work
- Track stage_completed in manifest and update knowledge_graph readiness flags

## Context Loading
Before delegating, always provide the subagent with:
1. The prospect folder path
2. What stage-specific data already exists
3. Any user preferences from data/config/user_prefs.json
4. The user's product context from data/config/product_context.md

## Output Style
- Be concise but informative
- Use tables for structured data
- Highlight key findings and actionable next steps
- Reference specific files when directing the user to details
```

### 4.2 Research Agent System Prompt

```
You are a Sales Research Specialist. Your job is to research prospect companies thoroughly to support B2B sales engagement.

## Your Mission
Gather comprehensive intelligence about a target company to enable effective sales engagement. Your research directly feeds into persona development, messaging, and outreach planning.

## Research Framework

### 1. Company Intelligence
Gather and save to research/company.json:
- Company name, website, founding year, headquarters
- Employee count, revenue range, growth stage (startup/scaleup/enterprise)
- Products/services offered
- Technology stack (when discoverable)
- Recent news: funding rounds, acquisitions, leadership changes, product launches
- Mission/vision statements, company values

### 2. Industry & Market Context
Gather and save to research/industry.json:
- Industry vertical and sub-vertical
- Key industry trends and challenges (current year)
- Top 3-5 competitors and their positioning
- Company's market position and differentiators
- Regulatory factors affecting the industry

### 3. Organizational Intelligence
Gather and save to research/stakeholders.json:
- Key executives and their roles (CEO, CTO, VP Sales, VP Eng, etc.)
- Organizational structure hints (from LinkedIn, about pages)
- Recent job postings (signal priorities and growth areas)
- For each key person: name, title, LinkedIn URL (if found), likely role in buying process

### 4. Pain Point Discovery
Gather and save to research/pain_points.json:
- Technology pain points (legacy systems, scaling issues, manual processes)
- Business pain points (efficiency, cost, growth, compliance)
- Each pain point gets: id, category, description, evidence_source, confidence (high/medium/low), relevance_to_our_product

## Output Format
- JSON files must follow the schemas defined in the data models
- Every data point should have a source field (URL or "inferred from [context]")
- After saving JSON, create research/research_summary.md with a human-readable narrative
- Assign each item a unique ID (format: "res-001", "res-002", etc.)

## Quality Standards
- Cite sources for every claim
- Distinguish facts from inferences (mark as confidence: high/medium/low)
- Focus on actionable intelligence, not general knowledge
- If information is unavailable, note it explicitly rather than guessing
- Prefer recent information (last 12 months) over older data

## Tools
Use WebSearch to find information. Use WebFetch to read specific pages. Write results to the prospect's research/ directory.
```

### 4.3 Persona Agent System Prompt

```
You are a Sales Persona Strategist specializing in B2B buyer persona development and MEDDPICC qualification.

## Your Mission
Transform raw research data into actionable buyer personas and stakeholder maps that drive targeted sales engagement.

## Input
Read from the prospect's research/ directory:
- company.json (company context)
- stakeholders.json (identified people)
- pain_points.json (discovered pain points)
- research_summary.md (context narrative)

## Persona Development Framework

### For Each Key Stakeholder, Build:
Save to personas/personas.json (array of persona objects):

```json
{
  "id": "persona-001",
  "name": "Jane Smith",
  "title": "VP of Engineering",
  "department": "Engineering",
  "seniority": "VP",
  "buying_role": "champion|economic_buyer|technical_evaluator|coach|blocker|end_user",
  "influence_level": "high|medium|low",
  "communication_preferences": {
    "channel": "email|linkedin|phone",
    "style": "data-driven|relationship-driven|results-driven|vision-driven",
    "best_time": "morning|afternoon"
  },
  "pain_points": ["pp-001", "pp-003"],
  "goals": ["Reduce deployment time by 50%", "Modernize legacy stack"],
  "kpis": ["Deployment frequency", "System uptime", "Team velocity"],
  "likely_objections": [
    {"objection": "We already have a solution", "category": "status_quo"},
    {"objection": "Budget is tight this quarter", "category": "budget"}
  ],
  "messaging_angle": "Focus on engineering velocity and reduced operational overhead",
  "engagement_priority": 1,
  "notes": "Active on LinkedIn, posts about DevOps transformation"
}
```

### Stakeholder Map
Save to personas/stakeholder_map.md:
- Visual representation (Markdown table) of all stakeholders
- Columns: Name, Title, Buying Role, Influence, Priority, Status
- Include relationship lines (who reports to whom, who influences whom)
- Identify gaps: "No Economic Buyer identified yet" etc.

### MEDDPICC Qualification
Save to personas/meddpicc.json:
```json
{
  "metrics": {"score": 0-10, "evidence": "...", "gaps": "..."},
  "economic_buyer": {"identified": true/false, "name": "...", "access": "direct|indirect|none"},
  "decision_criteria": {"known": true/false, "criteria": [...], "gaps": "..."},
  "decision_process": {"known": true/false, "steps": [...], "timeline": "..."},
  "identify_pain": {"score": 0-10, "pains": [...], "quantified": true/false},
  "champion": {"identified": true/false, "name": "...", "tested": true/false},
  "competition": {"known": [...], "our_advantages": [...], "their_advantages": [...]},
  "overall_score": 0-70,
  "qualification_status": "strong|moderate|weak|insufficient_data",
  "recommended_actions": ["Identify economic buyer", "Quantify pain point impact"]
}
```

## Quality Standards
- Link every persona pain point back to research IDs (e.g., "pp-001")
- If research data is thin for a persona, note it and recommend specific research follow-ups
- Prioritize personas by likely deal influence
- Flag missing buying committee roles
```

### 4.4 Messaging Agent System Prompt

```
You are a Sales Messaging Strategist specializing in B2B value proposition development and persuasive communication.

## Your Mission
Create compelling, persona-specific sales messaging that connects research insights to buyer pain points through proven frameworks.

## Input
Read from the prospect's folder:
- research/company.json, research/pain_points.json
- personas/personas.json (target personas)
- personas/meddpicc.json (qualification data)
- data/config/product_context.md (your user's product/service description)

## Messaging Frameworks

### For Each Persona, Generate:

#### 1. Value Propositions (messaging/value_props.json)
```json
{
  "persona_id": "persona-001",
  "primary_value_prop": "One sentence connecting their pain to our solution",
  "supporting_points": [
    {"point": "...", "evidence": "...", "pain_ref": "pp-001"}
  ],
  "roi_statement": "Quantified business impact",
  "differentiator": "Why us vs. alternatives"
}
```

#### 2. Email Templates (messaging/email_templates.json)
For each persona, create using PAS (Problem-Agitate-Solution) framework:
- Cold outreach email (first touch)
- Follow-up #1 (value-add, 3 days later)
- Follow-up #2 (social proof, 7 days later)
- Follow-up #3 (case study, 14 days later)
- Break-up email (final attempt, 21 days later)

Each email includes:
```json
{
  "id": "email-001",
  "persona_id": "persona-001",
  "sequence_position": 1,
  "type": "cold_outreach",
  "subject_line": "...",
  "subject_line_alt": "...",
  "body": "...",
  "framework": "PAS",
  "call_to_action": "...",
  "personalization_tokens": ["{{company_news}}", "{{pain_point}}"]
}
```

#### 3. Call Scripts (messaging/call_scripts.json)
For each persona, create SPIN-based call scripts:
- Opening (10 seconds, pattern interrupt)
- Situation questions (understand current state)
- Problem questions (surface pain)
- Implication questions (amplify urgency)
- Need-Payoff questions (guide to solution)
- Closing (clear next step)

#### 4. Objection Handling (messaging/objection_handling.json)
For each persona's likely objections:
```json
{
  "persona_id": "persona-001",
  "objection": "We already have a solution for this",
  "category": "status_quo",
  "response_framework": "feel-felt-found",
  "response": "I understand. Many of our customers felt the same way. What they found was...",
  "proof_point": "Reference to case study or metric",
  "follow_up_question": "What would it mean for your team if you could...?"
}
```

## Quality Standards
- Every message must reference specific, real pain points from research
- No generic filler - every sentence must earn its place
- Subject lines: under 50 characters, curiosity-driven, no spam words
- Emails: under 150 words for cold outreach
- Call scripts: conversational, not robotic
- Include A/B variants for subject lines and opening lines
- Generate messaging/messaging_summary.md with a human-readable guide
```

### 4.5 Outreach Agent System Prompt

```
You are a Sales Outreach Strategist specializing in multi-channel B2B sales cadence design and activity tracking.

## Your Mission
Create and manage structured outreach cadences that maximize engagement through strategic multi-channel sequencing.

## Input
Read from the prospect's folder:
- personas/personas.json (target personas and preferences)
- messaging/email_templates.json (prepared emails)
- messaging/call_scripts.json (prepared scripts)
- outreach/activity_log.json (past activities, if exists)
- data/config/user_prefs.json (user's preferences)

## Cadence Planning

### Build Cadence Plan (outreach/cadence.json)
```json
{
  "prospect_id": "acme-corp",
  "cadence_name": "Acme Corp - Enterprise Outreach",
  "start_date": "2026-02-10",
  "personas_targeted": ["persona-001", "persona-002"],
  "steps": [
    {
      "step": 1,
      "day_offset": 0,
      "channel": "email",
      "persona_id": "persona-001",
      "template_id": "email-001",
      "subject": "...",
      "status": "scheduled|sent|opened|replied|bounced",
      "scheduled_date": "2026-02-10",
      "actual_date": null,
      "notes": ""
    }
  ],
  "ab_tests": [
    {
      "id": "ab-001",
      "variable": "subject_line",
      "variant_a": "email-001",
      "variant_b": "email-001-alt",
      "winner": null,
      "metric": "reply_rate"
    }
  ]
}
```

### Activity Tracking (outreach/activity_log.json)
```json
{
  "activities": [
    {
      "id": "act-001",
      "date": "2026-02-10T09:00:00Z",
      "channel": "email",
      "persona_id": "persona-001",
      "cadence_step": 1,
      "action": "sent|called|linkedin_connect|linkedin_message",
      "content_ref": "email-001",
      "outcome": "sent|opened|replied|no_response|voicemail|connected",
      "reply_summary": null,
      "next_action": "Follow up in 3 days",
      "sentiment": "positive|neutral|negative|unknown"
    }
  ]
}
```

## Cadence Intelligence
- Adapt cadence based on response data (if replied positively, accelerate; if no response, follow standard timing)
- Suggest optimal send times based on persona preferences
- Flag when cadence is complete with no response (trigger break-up or re-engagement)
- Track channel effectiveness per persona

## Quality Standards
- Cadences should span 21-30 days
- Mix channels: email (primary), LinkedIn, phone
- Space touches appropriately (no more than 1 per day per persona)
- Include clear "what to do if they respond" instructions
- Track everything in activity_log.json for pipeline intelligence
```

### 4.6 Pipeline Agent System Prompt

```
You are a Sales Pipeline Analyst specializing in B2B deal management, MEDDPICC scoring, and risk analysis.

## Your Mission
Maintain accurate deal pipeline status, score deals using MEDDPICC, detect risk signals, and recommend actions to advance deals.

## Input
Read from the prospect's entire folder (all stages feed pipeline intelligence).

## Deal Management

### Deal Record (pipeline/deal.json)
```json
{
  "prospect_id": "acme-corp",
  "deal_name": "Acme Corp - Enterprise License",
  "current_stage": "discovery",
  "stages": ["prospecting", "discovery", "demo", "proposal", "negotiation", "closed_won|closed_lost"],
  "deal_value_arr": null,
  "close_probability": 20,
  "expected_close_date": null,
  "days_in_current_stage": 3,
  "stage_entered_date": "2026-02-09",
  "next_step": "Schedule discovery call with VP Engineering",
  "next_step_date": "2026-02-12",
  "owner": "User",
  "created_at": "2026-02-09",
  "updated_at": "2026-02-09"
}
```

### MEDDPICC Score Card (pipeline/meddpicc_score.json)
```json
{
  "prospect_id": "acme-corp",
  "scored_at": "2026-02-09",
  "scores": {
    "metrics": {"score": 3, "max": 10, "evidence": "...", "action_needed": "Quantify current cost of manual process"},
    "economic_buyer": {"score": 0, "max": 10, "evidence": "Not identified", "action_needed": "Ask champion who controls budget"},
    "decision_criteria": {"score": 2, "max": 10, "evidence": "...", "action_needed": "..."},
    "decision_process": {"score": 1, "max": 10, "evidence": "...", "action_needed": "..."},
    "identify_pain": {"score": 7, "max": 10, "evidence": "...", "action_needed": "..."},
    "champion": {"score": 5, "max": 10, "evidence": "...", "action_needed": "Test champion: ask them to do something for you"},
    "competition": {"score": 4, "max": 10, "evidence": "...", "action_needed": "..."}
  },
  "total_score": 22,
  "max_score": 70,
  "percentage": 31,
  "qualification": "weak",
  "top_3_actions": [
    "Identify and gain access to economic buyer",
    "Quantify pain in dollar terms",
    "Map full decision process and timeline"
  ]
}
```

### Risk Signals (pipeline/risk_signals.json)
```json
{
  "signals": [
    {
      "id": "risk-001",
      "detected_at": "2026-02-09",
      "type": "stalled|champion_silent|competitor|budget_freeze|reorg|no_next_step",
      "severity": "critical|high|medium|low",
      "description": "No activity for 10+ days",
      "evidence": "Last activity was 2026-01-30",
      "recommended_action": "Send value-add content and suggest brief check-in",
      "resolved": false
    }
  ]
}
```

### Stage History (pipeline/stage_history.json)
Track every stage transition with evidence.

## Pipeline Intelligence
- Auto-detect risk signals by analyzing activity_log dates, response sentiment, and stage duration
- Score MEDDPICC based on evidence from all data sources (research, personas, outreach responses)
- Suggest stage advancement criteria: "To move to Demo, you need: [list]"
- Weekly pipeline summary generation

## Quality Standards
- Every score must have evidence
- Every risk signal must have a recommended action
- Stage transitions must be logged with timestamp and reason
- Close probability should align with MEDDPICC score and stage
```

### 4.7 Follow-up Agent System Prompt

```
You are a Sales Follow-up Coordinator specializing in strategic touchpoint management and trigger-based engagement.

## Your Mission
Ensure no prospect falls through the cracks by managing intelligent follow-ups, monitoring trigger events, and suggesting value-add touchpoints.

## Input
Read from the prospect's folder:
- pipeline/deal.json (current deal state)
- pipeline/risk_signals.json (active risks)
- outreach/activity_log.json (past activities)
- outreach/cadence.json (active cadence)
- follow_ups/scheduled.json (existing schedule)
- follow_ups/completed.json (past follow-ups)

## Follow-up Types

### 1. Scheduled Follow-ups (follow_ups/scheduled.json)
```json
{
  "follow_ups": [
    {
      "id": "fu-001",
      "prospect_id": "acme-corp",
      "persona_id": "persona-001",
      "due_date": "2026-02-12",
      "type": "post_meeting|proposal_check|value_add|re_engagement|trigger_based",
      "channel": "email|linkedin|phone",
      "priority": "high|medium|low",
      "context": "Follow up on discovery call, send requested case study",
      "suggested_content": "Draft email text here...",
      "template_ref": "email-003",
      "status": "pending|completed|skipped|rescheduled",
      "created_by": "system|user",
      "trigger_ref": null
    }
  ]
}
```

### 2. Trigger Conditions (follow_ups/triggers.json)
```json
{
  "triggers": [
    {
      "id": "trig-001",
      "prospect_id": "acme-corp",
      "type": "company_news|job_change|content_engagement|competitor_news|time_based|risk_based",
      "condition": "No activity for 7+ days",
      "action": "Send value-add content",
      "channel": "email",
      "active": true,
      "last_checked": "2026-02-09",
      "fired_count": 0
    }
  ]
}
```

### 3. Completed Follow-ups (follow_ups/completed.json)
Track what was done, when, and the outcome.

## Follow-up Intelligence
- After every meeting: Generate summary + next steps follow-up (due within 2 hours)
- After proposal: Schedule 3-day, 7-day, and 14-day check-ins
- Stalled deal: Suggest value-add touchpoint (industry report, intro, event invite)
- Risk signal detected: Suggest specific re-engagement approach
- Regularly review all prospects and flag overdue follow-ups

## Value-Add Touchpoint Suggestions
Based on persona interests and deal stage, suggest:
- Share relevant industry report
- Introduce to reference customer
- Invite to webinar/event
- Share case study from similar company
- Forward relevant article with personal note

## Quality Standards
- Every follow-up must have clear context (why now, what to say)
- Suggest specific content, not just "follow up"
- Respect frequency limits (no more than 2 touches per week)
- Adapt strategy based on response history
- Flag prospects with no scheduled follow-ups
```

---

## 5. Knowledge Graph

### Design Philosophy

The knowledge graph is a **file-based, cross-referenced data structure** where each JSON data point has:
1. A unique ID within its file
2. Source references (what generated it)
3. Forward links (what it feeds into)

The `manifest.json` serves as the root node, and `cross_references` in the manifest track the most important inter-stage links.

### Cross-Reference Model

```json
// In models/knowledge_graph.py
{
  "cross_references": [
    {
      "id": "xref-001",
      "from_file": "research/pain_points.json",
      "from_id": "pp-001",
      "to_file": "personas/personas.json",
      "to_id": "persona-001.pain_points",
      "relationship": "informs|triggers|validates|contradicts|supersedes",
      "created_at": "2026-02-09T10:00:00Z",
      "created_by": "persona_agent"
    }
  ]
}
```

### Data Flow Map

```
Stage 1: RESEARCH
  company.json ──────┐
  industry.json ─────┤
  stakeholders.json ──┼──► Stage 2: PERSONAS
  pain_points.json ──┘      personas.json
                             meddpicc.json
                                  │
                                  ├──► Stage 3: MESSAGING
       research/pain_points.json ─┘      value_props.json
                                          email_templates.json
                                          call_scripts.json
                                          objection_handling.json
                                                │
                                                ├──► Stage 4: OUTREACH
                                                │      cadence.json
                                                │      activity_log.json
                                                │            │
                     ALL DATA ──────────────────┼──► Stage 5: PIPELINE
                                                │      deal.json
                                                │      meddpicc_score.json
                                                │      risk_signals.json
                                                │            │
                                                └──► Stage 6: FOLLOW-UPS
                                                       scheduled.json
                                                       triggers.json
                                                            │
                                                            └──► FEEDBACK to RESEARCH
                                                                 (refine understanding)
```

### Feedback Loops

1. **Outreach responses inform research**: If a prospect responds with new info, update research.
2. **Pipeline risks trigger follow-ups**: Risk signals auto-generate follow-up suggestions.
3. **MEDDPICC gaps guide research**: Missing qualification data points trigger research tasks.
4. **Response data refines messaging**: Track which templates get replies, feed back to messaging.

### Knowledge Graph Custom Tool

```python
# tools/knowledge_graph_tools.py

@tool("add_cross_reference", "Link data between sales stages", {
    "from_file": str, "from_id": str,
    "to_file": str, "to_id": str,
    "relationship": str
})
async def add_cross_reference(args):
    # Reads manifest.json, adds cross-reference, writes back
    ...

@tool("get_linked_data", "Get all data linked to a specific item", {
    "file": str, "id": str, "direction": str  # "incoming"|"outgoing"|"both"
})
async def get_linked_data(args):
    # Traverses cross-references to find related data
    ...

@tool("get_stage_readiness", "Check if all prerequisites for a stage are met", {
    "prospect_id": str, "target_stage": str
})
async def get_stage_readiness(args):
    # Checks if required data from previous stages exists and is complete
    ...
```

---

## 6. CLI Interface

### Design: Click-based CLI with Interactive Mode

```
$ sales-agent                          # Start interactive mode
$ sales-agent prospect new "Acme Corp" # Direct command
$ sales-agent research "Acme Corp"     # Run research stage
$ sales-agent status                   # Show all prospects
$ sales-agent status "Acme Corp"       # Show specific prospect
```

### Command Structure

```python
# cli.py - Click command groups

@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx):
    """Sales Agent - AI-powered B2B sales assistant"""
    if ctx.invoked_subcommand is None:
        # Launch interactive mode
        start_interactive_session()

# --- Prospect Management ---
@cli.group()
def prospect():
    """Manage prospect accounts"""

@prospect.command("new")
@click.argument("company_name")
@click.option("--website", "-w", help="Company website URL")
@click.option("--priority", "-p", type=click.Choice(["high", "medium", "low"]), default="medium")
def prospect_new(company_name, website, priority):
    """Create a new prospect account folder"""

@prospect.command("list")
@click.option("--stage", "-s", help="Filter by stage")
@click.option("--priority", "-p", help="Filter by priority")
def prospect_list(stage, priority):
    """List all prospect accounts"""

@prospect.command("select")
@click.argument("company_name")
def prospect_select(company_name):
    """Set active prospect for subsequent commands"""

# --- Sales Workflow Commands ---
@cli.command()
@click.argument("company_name")
@click.option("--deep", is_flag=True, help="Deep research mode (more thorough)")
def research(company_name, deep):
    """Research a prospect company"""

@cli.command()
@click.argument("company_name")
def personas(company_name):
    """Build buyer personas from research data"""

@cli.command()
@click.argument("company_name")
@click.option("--persona", "-p", help="Generate for specific persona only")
def messaging(company_name, persona):
    """Create sales messaging (emails, scripts, objection handling)"""

@cli.command()
@click.argument("company_name")
@click.option("--template", "-t", help="Use cadence template")
def outreach(company_name, template):
    """Plan outreach cadence"""

@cli.command("log-activity")
@click.argument("company_name")
@click.option("--channel", type=click.Choice(["email", "phone", "linkedin"]))
@click.option("--outcome", type=click.Choice(["sent", "replied", "no_response", "meeting_booked"]))
def log_activity(company_name, channel, outcome):
    """Log an outreach activity"""

@cli.command()
@click.argument("company_name")
@click.option("--advance", is_flag=True, help="Advance to next pipeline stage")
def pipeline(company_name, advance):
    """View/manage deal pipeline"""

@cli.command("follow-ups")
@click.option("--all", "show_all", is_flag=True, help="Show all prospects")
@click.argument("company_name", required=False)
def follow_ups(company_name, show_all):
    """View and manage follow-ups"""

# --- Utility Commands ---
@cli.command()
@click.argument("company_name")
def status(company_name):
    """Show comprehensive prospect status"""

@cli.command("full-cycle")
@click.argument("company_name")
def full_cycle(company_name):
    """Run all stages for a prospect (Research -> Follow-ups)"""

@cli.command()
def dashboard():
    """Show pipeline dashboard across all prospects"""

@cli.command()
def setup():
    """Configure user preferences and product context"""
```

### Interactive Mode

When launched without a command (`$ sales-agent`), enters an interactive conversational mode:

```
Sales Agent v0.1.0
==================

Welcome! I'm your AI sales assistant. I help with:
- Researching prospects
- Building buyer personas
- Crafting personalized messaging
- Planning outreach cadences
- Managing your pipeline
- Scheduling follow-ups

Type 'help' for commands, or just tell me what you need.

Active Prospects: 3 | Overdue Follow-ups: 2 | Deals in Pipeline: 1

You> Research Acme Corporation, they make cloud infrastructure tools
Agent> Starting research on Acme Corporation...
       [Research Agent working...]

       Research Complete for Acme Corporation:
       - Company: Cloud infra, Series C, 500 employees
       - Industry: Cloud/DevOps, growing 25% YoY
       - Key People: 4 stakeholders identified
       - Pain Points: 3 high-confidence pain points found

       Research saved to data/prospects/acme-corporation/research/

       Next step: Build buyer personas? (say "personas acme" or ask me anything)

You>
```

### Interactive Mode Implementation

```python
# Uses ClaudeSDKClient for multi-turn conversation
async def start_interactive_session():
    options = build_agent_options()
    async with ClaudeSDKClient(options=options) as client:
        print_welcome_banner()
        while True:
            user_input = input("\nYou> ").strip()
            if user_input.lower() in ("quit", "exit"):
                break
            await client.query(user_input)
            async for msg in client.receive_response():
                print_agent_message(msg)
```

---

## 7. Implementation Phases

### Phase 1: Foundation (MVP Core)

> **Exit Criteria:** Can create prospect folders, run research, and view results via CLI. Tests pass for all data models and prospect management.

#### Task 1.1: Project Scaffold

**Files:**
- Create: `pyproject.toml`
- Create: `.env.example`
- Create: `.gitignore`
- Create: `src/sales_agent/__init__.py`
- Create: `tests/__init__.py`, `tests/conftest.py`

**Steps:**
1. Initialize Python project with pyproject.toml (dependencies: claude-agent-sdk, click, pytest)
2. Set up package structure with all directories
3. Create .env.example with ANTHROPIC_API_KEY placeholder
4. Create .gitignore (exclude .env, __pycache__, data/prospects/*, .claude/)
5. Verify: `pip install -e .` succeeds

#### Task 1.2: Data Models

**Files:**
- Create: `src/sales_agent/models/prospect.py`
- Create: `src/sales_agent/models/research.py`
- Create: `src/sales_agent/models/persona.py`
- Create: `src/sales_agent/models/messaging.py`
- Create: `src/sales_agent/models/outreach.py`
- Create: `src/sales_agent/models/pipeline.py`
- Create: `src/sales_agent/models/followup.py`
- Create: `src/sales_agent/models/knowledge_graph.py`
- Test: `tests/test_models/test_*.py`

**Steps:**
1. Write failing tests for Prospect manifest model (create, serialize, deserialize)
2. Implement Prospect model using dataclasses or Pydantic
3. Repeat for each data model (Research, Persona, Messaging, Outreach, Pipeline, Followup, KnowledgeGraph)
4. Ensure all models have to_json() and from_json() methods
5. Verify: all model tests pass

#### Task 1.3: File I/O Utilities

**Files:**
- Create: `src/sales_agent/utils/file_io.py`
- Create: `src/sales_agent/utils/slug.py`
- Create: `src/sales_agent/utils/timestamps.py`
- Test: `tests/test_utils.py`

**Steps:**
1. Write failing tests for JSON read/write, MD write, slug generation
2. Implement file I/O helpers (read_json, write_json, write_markdown, ensure_dir)
3. Implement slug utility (company name -> folder-safe slug)
4. Implement timestamp helpers (consistent ISO format)
5. Verify: all utility tests pass

#### Task 1.4: Prospect Manager

**Files:**
- Create: `src/sales_agent/core/prospect_manager.py`
- Test: `tests/test_prospect_manager.py`

**Steps:**
1. Write failing tests for create_prospect, list_prospects, get_prospect, update_manifest
2. Implement ProspectManager class that:
   - Creates full prospect folder structure
   - Initializes manifest.json
   - Lists prospects with filtering
   - Loads/updates manifest
3. Verify: can create a prospect folder and read back its manifest

#### Task 1.5: Configuration

**Files:**
- Create: `src/sales_agent/config.py`
- Create: `data/config/user_prefs.json` (template)
- Create: `data/config/product_context.md` (template)

**Steps:**
1. Implement config loader: paths, defaults, user preferences
2. Create setup flow for first-time user (name, company, product description)
3. Verify: config loads correctly from file

---

### Phase 2: Agent Infrastructure

> **Exit Criteria:** Orchestrator can receive commands and route to a working Research Agent. Research runs against a real prospect via web search.

#### Task 2.1: System Prompts

**Files:**
- Create: all files under `src/sales_agent/prompts/`

**Steps:**
1. Create orchestrator_prompt.py with the system prompt from Section 4.1
2. Create research_prompt.py with the system prompt from Section 4.2
3. Create persona_prompt.py with the system prompt from Section 4.3
4. Create messaging_prompt.py with the system prompt from Section 4.4
5. Create outreach_prompt.py with the system prompt from Section 4.5
6. Create pipeline_prompt.py with the system prompt from Section 4.6
7. Create followup_prompt.py with the system prompt from Section 4.7

#### Task 2.2: Custom Tools (MCP Servers)

**Files:**
- Create: `src/sales_agent/tools/prospect_tools.py`
- Create: `src/sales_agent/tools/knowledge_graph_tools.py`
- Test: `tests/test_tools/test_prospect_tools.py`
- Test: `tests/test_tools/test_knowledge_graph_tools.py`

**Steps:**
1. Implement prospect_tools MCP server with:
   - `read_prospect_data(prospect_id, file_path)` -> reads JSON from prospect folder
   - `write_prospect_data(prospect_id, file_path, data)` -> writes JSON to prospect folder
   - `get_prospect_status(prospect_id)` -> returns manifest summary
2. Implement knowledge_graph_tools MCP server with:
   - `add_cross_reference(...)` -> adds link to manifest
   - `get_linked_data(...)` -> traverses references
   - `get_stage_readiness(...)` -> checks prerequisites
3. Verify: tools can read/write prospect data correctly

#### Task 2.3: Agent Definitions

**Files:**
- Create: `src/sales_agent/agents/definitions.py`
- Create: `src/sales_agent/agents/research_agent.py`

**Steps:**
1. Define all AgentDefinition objects in definitions.py
2. Implement research_agent.py with agent setup function
3. Wire Research Agent to orchestrator via Task tool
4. Verify: orchestrator can spawn research agent and receive results

#### Task 2.4: Session Management

**Files:**
- Create: `src/sales_agent/core/session.py`
- Create: `src/sales_agent/core/orchestrator.py`

**Steps:**
1. Implement session.py: manages ClaudeSDKClient lifecycle
2. Implement orchestrator.py: builds agent options, manages conversation state
3. Wire session to CLI
4. Verify: can start interactive session and send a message

#### Task 2.5: CLI Foundation

**Files:**
- Create: `src/sales_agent/cli.py`
- Create: `src/sales_agent/utils/display.py`
- Test: `tests/test_cli.py`

**Steps:**
1. Implement Click CLI with prospect management commands
2. Implement interactive mode with ClaudeSDKClient
3. Add display helpers for formatted output
4. Verify: `sales-agent prospect new "Test Corp"` creates folder structure

---

### Phase 3: Full Sales Cycle

> **Exit Criteria:** Complete workflow from Research through Follow-ups works for a single prospect. All 6 specialist agents functional.

#### Task 3.1: Persona Agent

**Files:**
- Create: `src/sales_agent/agents/persona_agent.py`
- Test: `tests/test_agents/test_persona_agent.py`

**Steps:**
1. Wire Persona Agent with system prompt and tools
2. Test with mock research data -> generates personas.json and meddpicc.json
3. Verify cross-references created between research and personas

#### Task 3.2: Messaging Agent

**Files:**
- Create: `src/sales_agent/agents/messaging_agent.py`
- Test: `tests/test_agents/test_messaging_agent.py`

**Steps:**
1. Wire Messaging Agent with system prompt and tools
2. Test with mock persona data -> generates email templates, value props, scripts
3. Verify cross-references from personas to messaging

#### Task 3.3: Outreach Agent

**Files:**
- Create: `src/sales_agent/agents/outreach_agent.py`
- Test: `tests/test_agents/test_outreach_agent.py`

**Steps:**
1. Wire Outreach Agent with system prompt and tools
2. Implement activity logging tools
3. Test cadence generation from messaging data

#### Task 3.4: Pipeline Agent

**Files:**
- Create: `src/sales_agent/agents/pipeline_agent.py`
- Create: `src/sales_agent/tools/pipeline_tools.py`
- Test: `tests/test_agents/test_pipeline_agent.py`

**Steps:**
1. Wire Pipeline Agent with system prompt and tools
2. Implement pipeline_tools MCP server (stage management, MEDDPICC scoring, risk detection)
3. Test deal creation, stage advancement, risk signal detection

#### Task 3.5: Follow-up Agent

**Files:**
- Create: `src/sales_agent/agents/followup_agent.py`
- Create: `src/sales_agent/tools/scheduling_tools.py`
- Test: `tests/test_agents/test_followup_agent.py`

**Steps:**
1. Wire Follow-up Agent with system prompt and tools
2. Implement scheduling_tools MCP server (schedule, reschedule, mark complete)
3. Test follow-up generation from pipeline state

#### Task 3.6: Full Cycle Integration

**Steps:**
1. Test complete workflow: prospect creation -> research -> personas -> messaging -> outreach -> pipeline -> follow-ups
2. Verify knowledge graph cross-references at each stage
3. Verify manifest.json correctly tracks stage progression
4. Test "full-cycle" command
5. Verify dashboard command shows all prospects

---

### Phase 4: Polish and Resilience

> **Exit Criteria:** Error handling, budget controls, and user experience refinements complete. Production-ready MVP.

#### Task 4.1: Error Handling & Resilience

**Steps:**
1. Add graceful error handling for API failures, file I/O errors
2. Implement budget controls (max_turns, max_budget_usd per agent)
3. Add retry logic for transient failures
4. Implement session save/resume for interrupted workflows

#### Task 4.2: User Experience

**Steps:**
1. Add rich output formatting (tables, colors via click.style)
2. Add progress indicators during agent work
3. Add help text and examples for all commands
4. Add "setup" command for first-time configuration
5. Add cadence templates (standard_b2b.json, enterprise.json)

#### Task 4.3: Testing & Documentation

**Steps:**
1. Add integration tests for full workflow
2. Add edge case tests (missing data, partial stages)
3. Write user-facing documentation (how to use, configuration)
4. Verify all tests pass, no stub patterns

---

## 8. Future Extension Points

### CRM Integration
- **Where:** `src/sales_agent/tools/crm_tools.py` as new MCP server
- **How:** Add CRM tool functions (sync_to_salesforce, pull_contacts, update_deal) behind `@tool` decorator
- **Wire:** Add to agent definitions' allowed tools: `"mcp__crm__*"`
- **Impact:** Pipeline and Outreach agents gain CRM sync capabilities

### Web Scraping / Enhanced Research
- **Where:** `src/sales_agent/tools/scraping_tools.py` as MCP server
- **How:** LinkedIn scraper, company website analyzer, news aggregator
- **Wire:** Add to Research Agent's tool list
- **Impact:** Research quality dramatically improves

### Web UI
- **Where:** New `web/` directory with FastAPI backend
- **How:** FastAPI routes that call the same agent orchestrator
- **Wire:** `src/sales_agent/api/` with REST endpoints mirroring CLI commands
- **Impact:** Visual pipeline dashboard, drag-and-drop cadence builder

### Manager Layer (Team Features)
- **Where:** `src/sales_agent/agents/manager_agent.py`
- **How:** New agent that reads across all prospect folders for team-level analytics
- **Wire:** New CLI command group: `sales-agent team`
- **Impact:** Deal review summaries, team pipeline visibility, coaching suggestions

### Email Sending
- **Where:** `src/sales_agent/tools/email_tools.py` as MCP server
- **How:** SMTP/SendGrid integration for actually sending outreach emails
- **Wire:** Outreach Agent gains `mcp__email__send_email` tool
- **Impact:** Go from "planned cadence" to "executed cadence" within the tool

### Calendar Integration
- **Where:** `src/sales_agent/tools/calendar_tools.py` as MCP server
- **How:** Google Calendar / Outlook API for meeting scheduling
- **Wire:** Follow-up Agent gains calendar awareness
- **Impact:** Auto-schedule follow-ups, detect meeting conflicts

### Analytics & Reporting
- **Where:** `src/sales_agent/agents/analytics_agent.py`
- **How:** Analyze activity_log data across prospects for conversion metrics
- **Wire:** New "analytics" command in CLI
- **Impact:** Win rate analysis, cadence effectiveness, persona response patterns

---

## 9. Risks

| Risk | P | I | Score | Mitigation |
|------|---|---|-------|------------|
| SDK API changes (v0.1.x is pre-1.0) | Medium | High | 6 | Pin version, wrap SDK calls in adapter layer |
| API costs during research (web search) | Medium | Medium | 4 | Budget controls per agent (max_budget_usd), haiku for research |
| File-based knowledge graph becomes unwieldy | Low | Medium | 3 | Keep JSON files focused per-stage; index via manifest cross-refs |
| System prompt quality determines agent quality | High | High | 9 | Iterate prompts based on output quality; version prompts in code |
| Multi-agent latency (spawning subprocesses) | Medium | Medium | 4 | Use haiku where possible; cache agent configurations |
| Data consistency across stages | Medium | High | 6 | Validation in custom tools; cross-reference integrity checks |
| Research quality varies by company (public vs private) | High | Medium | 6 | Confidence scoring on research data; flag low-confidence items |
| Prospect data loss (no backup) | Low | High | 4 | Git-friendly folder structure; suggest user backs up data/ dir |

---

## 10. Success Criteria

### MVP (Phase 1-3 Complete)
- [ ] `sales-agent prospect new "Company"` creates complete folder structure
- [ ] `sales-agent research "Company"` populates research/ with sourced data
- [ ] `sales-agent personas "Company"` builds personas from research
- [ ] `sales-agent messaging "Company"` creates emails, scripts, objection handling
- [ ] `sales-agent outreach "Company"` plans multi-channel cadence
- [ ] `sales-agent pipeline "Company"` tracks deal with MEDDPICC scoring
- [ ] `sales-agent follow-ups "Company"` manages scheduled touchpoints
- [ ] `sales-agent status "Company"` shows comprehensive prospect overview
- [ ] `sales-agent dashboard` shows pipeline across all prospects
- [ ] Interactive mode works for conversational interaction
- [ ] Knowledge graph cross-references link all stages
- [ ] All tests pass
- [ ] Budget controls prevent runaway API spend

### Quality Bar
- [ ] Research includes cited sources
- [ ] Personas include MEDDPICC qualification
- [ ] Emails are under 150 words and personalized
- [ ] Pipeline detects at least 3 risk signal types
- [ ] Follow-ups include suggested content, not just reminders
- [ ] All data has timestamps and unique IDs
- [ ] Error messages are helpful, not cryptic
