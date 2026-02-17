# 🌐 Sales Agent Web Interface

**Interactive Streamlit chat app** for sales reps to conversationally interact with AI agents.

## ⚡ Quick Start (Web Interface)

```bash
cd ~/Dev/cc100x-test-app
source .venv/bin/activate

# Run the web app
streamlit run src/sales_agent/web/app.py
```

Your browser will open automatically to `http://localhost:8501`

## 🎯 Features

✅ **Conversational UI**: Chat naturally with AI agents ("Research Slack" → research runs)
✅ **Multi-turn Conversations**: Context is preserved across messages
✅ **Beautiful Output**: Rich formatting (tables, panels, markdown) embedded in Streamlit
✅ **Prospect Selection**: Switch between prospects in the sidebar
✅ **Chat History**: Automatic saving and loading of conversations
✅ **Export Feature**: Download conversation history as JSON
✅ **Same Backend**: Uses the 6-agent orchestrator (all Haiku model)
✅ **Zero Configuration**: Works out of the box with your existing data

## 🗣️ How to Use

### 1. Select a Prospect (Sidebar)

First create a prospect in the terminal:
```bash
sales-agent prospect new "Slack"
```

Then select it from the **Prospect** dropdown in the sidebar.

### 2. Chat with Agents

Type commands naturally:

```
Research Slack
→ Researcher agent gathers company info

Build personas
→ Persona builder creates buyer profiles

Create messaging
→ Message crafter generates email templates

Plan outreach
→ Outreach planner creates cadence

Manage pipeline
→ Pipeline manager qualifies deals

Schedule follow-ups
→ Follow-up coordinator creates triggers
```

### 3. View Results

- Beautiful formatted output appears in the chat
- All output is saved automatically
- Data files update in real-time

### 4. Export Conversation

Click the "📥 Export Conversation" button in the sidebar to download the full chat history as JSON.

## 📁 File Structure

```
src/sales_agent/web/
├── __init__.py           # Module init
├── app.py               # Main Streamlit app
├── chat_state.py        # Conversation state management
└── formatting.py        # Rich → Streamlit formatting adapters

tests/test_web/
├── __init__.py
├── test_app.py          # App integration tests
├── test_chat_state.py   # State management tests
└── test_formatting.py   # Formatting adapter tests
```

## 🔌 Integration with Backend

The web app integrates with the existing 6-agent orchestrator:

1. **Orchestrator**: Routes commands to the right agent
2. **Researcher**: Gathers company intelligence
3. **Persona Builder**: Creates buyer personas
4. **Message Crafter**: Generates email templates & call scripts
5. **Outreach Planner**: Creates multi-touch campaigns
6. **Pipeline Manager**: Qualifies deals with MEDDPICC
7. **Follow-up Coordinator**: Schedules automated follow-ups

Each agent runs as a Claude Agent SDK task with Haiku model.

## 💾 Data Storage

Conversations are saved to:
```
data/prospects/{company-name}/conversation.json
```

Format:
```json
{
  "prospect_id": "slack",
  "current_stage": "research",
  "messages": [
    {
      "role": "user",
      "content": "Research Slack",
      "timestamp": 1707070000.0
    },
    {
      "role": "assistant",
      "content": "Research complete...",
      "timestamp": 1707070002.0
    }
  ]
}
```

## 🧪 Testing

The web module includes comprehensive tests:

```bash
# Run all web tests
python -m pytest tests/test_web/ -v

# Run specific module
python -m pytest tests/test_web/test_chat_state.py -v
python -m pytest tests/test_web/test_formatting.py -v
python -m pytest tests/test_web/test_app.py -v

# Run all tests (should be 298 total)
python -m pytest tests/ -q
```

### Test Coverage

- **Chat State** (13 tests): Message creation, context management, persistence
- **Formatting** (11 tests): Rich→Streamlit conversion, markdown handling
- **App Integration** (11 tests): User input, workflow, multi-turn conversations

## 🎨 Customization

### Change Title/Branding

Edit `app.py` line 137:
```python
st.markdown("# 🎯 Your Company - Sales Agent Chat")
```

### Change Commands

Edit `formatting.py` or add new command routes in `app.py` around line 200.

### Modify Chat UI

All chat rendering is in `render_chat_message()` and `render_chat_history()` in `app.py`.

## 🚀 Production Deployment

To deploy to production:

```bash
# Install production dependencies
pip install -r requirements.txt streamlit

# Run with production settings
streamlit run src/sales_agent/web/app.py --logger.level=error

# Use systemd, Docker, or your preferred deployment method
```

### Environment Variables

```bash
export SALES_AGENT_DATA_DIR="/path/to/data"
export ANTHROPIC_API_KEY="sk-ant-..."
streamlit run src/sales_agent/web/app.py
```

## 🔐 Security Notes

- Conversations are saved locally to `data/prospects/`
- API keys should be in `.env` (not committed to git)
- Web app runs locally by default
- For remote deployment, use authentication (not included)

## 📊 Performance

- **Fast Load**: Conversations load in <100ms
- **Responsive UI**: Chat updates in real-time
- **Scalable State**: Handles 100+ message conversations
- **Memory Efficient**: State saved to disk automatically

## 🐛 Troubleshooting

### "Port 8501 already in use"
```bash
streamlit run src/sales_agent/web/app.py --server.port 8502
```

### "No prospects found"
Create one first:
```bash
sales-agent prospect new "Your Company" -w "https://example.com" -p high
```

### "Chat not saving"
Check that `data/prospects/{company}/` directory exists and is writable.

### Tests failing
```bash
# Reinstall in dev mode
pip install -e ".[dev]"
python -m pytest tests/test_web/ -v
```

## 🎓 Architecture

```
┌─────────────────────────────────────────┐
│         Streamlit Web UI                │
│  (Beautiful chat interface in browser)  │
└────────────┬────────────────────────────┘
             │
      ┌──────┴──────┐
      ▼             ▼
┌──────────────┐ ┌──────────────┐
│ Chat State   │ │ Formatting   │
│ Management   │ │ Adapters     │
└──────┬───────┘ └──────┬───────┘
       │                │
       └────────┬───────┘
                ▼
        ┌──────────────────┐
        │ Orchestrator     │
        │ (Route commands) │
        └────────┬─────────┘
                 │
        ┌────────┴─────────┐
        ▼                   ▼
    ┌─────────┐         ┌──────────┐
    │ Agents  │◄──────►│ File I/O │
    │ (Haiku) │         │ Storage  │
    └─────────┘         └──────────┘
```

## 📚 Related Documentation

- **CLI Reference**: `QUICKSTART.md` (terminal interface)
- **Architecture**: `README_TERMINAL.md` (how the system works)
- **Standalone Mode**: `RUN_STANDALONE.md` (no agent SDK)

## ✨ What's Next?

Future enhancements:

- [ ] Live agent execution streaming (show research in progress)
- [ ] Voice input/output support
- [ ] Real-time deal scoring dashboard
- [ ] Multi-user support with authentication
- [ ] Webhook integration for external CRMs
- [ ] Advanced analytics and reporting
- [ ] Team collaboration features

---

**Ready to chat?**

```bash
streamlit run src/sales_agent/web/app.py
```

Then select a prospect and start asking questions! 🚀
