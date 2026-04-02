# Slack Bot AI Agent

An autonomous AI agent built with LangGraph that reads Slack messages, identifies actionable items (tasks, meetings, deadlines), and schedules them on Google Calendar or a local to-do list.

## Features

- **Autonomous Reasoning**: Uses a ReAct loop to decide when to read Slack, when to schedule events, and when to ask for clarification.
- **Slack Integration**: Reads messages from public and private channels.
- **Google Calendar Integration**: Automatically creates calendar events for meetings and time-sensitive tasks.
- **Local To-Do List**: Manages general tasks and deadlines in a local JSON store.
- **Human-in-the-Loop**: Optional mode to pause execution and request human approval before making API calls.
- **Contextual Memory**: Remembers past interactions within the same session.

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Variables**:
   Copy `.env.example` to `.env` and fill in your keys:
   - `SLACK_BOT_TOKEN`: From api.slack.com/apps
   - `GROQ_API_KEY`: From console.groq.com

3. **Google Calendar Auth**:
   - Create a project in Google Cloud Console
   - Enable Calendar API
   - Create OAuth Desktop credentials and download as `credentials.json`
   - Place `credentials.json` in the project root

## Usage

Run the diagnostics first to ensure APIs are connected:
```bash
python scripts/test_connections.py
```

Run the agent:
```bash
# Basic run
python scripts/run_agent.py --channel general

# With Human-in-the-Loop (prompts for approval before actions)
python scripts/run_agent.py --channel general --hitl

# Custom instruction
python scripts/run_agent.py --channel general --prompt "Are there any exams mentioned?"
```

## Architecture

See `docs/ARCHITECTURE.md` for a detailed breakdown of the ReAct graph, state management, and tool integration.

## Troubleshooting
If you see an SSL error, ensure `certifi` is installed and up to date.
