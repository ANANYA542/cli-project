# Architecture

The Slack Bot Agent is built using a **ReAct (Reasoning and Acting)** paradigm, powered by **LangGraph** and **LangChain**.

## System Components

1. **Agent (LLM)**: The core reasoning engine (Groq / LLaMA-3). It receives the conversation history and system prompt, and decides whether to output a final answer or call a tool.
2. **State (`AgentState`)**: A shared dictionary containing the `messages` list. This acts as the agent's short-term memory during a single execution loop.
3. **Tools**: Functions exposed to the LLM. 
    - `read_slack_channel`: Connects to Slack API to pull recent messages.
    - `schedule_calendar_event`: Connects to Google Calendar API to create events.
    - `add_to_todo_list`: Saves non-calendar tasks to a local JSON file.
    - `get_todo_list`: Retrieves the local JSON tasks.
4. **Services**: Wrappers around external APIs (Slack, Google Calendar) to handle authentication, caching, and rate-limiting.
5. **Checkpointer (`MemorySaver`)**: Persists the `AgentState` across invocations, enabling multi-turn dialogues and human-in-the-loop workflows.

## Control Flow (ReAct Loop)

1. User provides an instruction (e.g., "Check #general and schedule any meetings").
2. The instruction is added to `AgentState` and passed to the **Agent Node**.
3. The LLM reasons about the state. It decides to call `read_slack_channel`.
4. The graph routes execution to the **Tools Node**.
5. The `read_slack_channel` tool executes and returns the recent Slack messages.
6. The result is appended to `AgentState`.
7. Execution routes back to the **Agent Node**.
8. The LLM reads the Slack messages in the state, identifies a meeting, and decides to call `schedule_calendar_event`.
9. The graph routes to the **Tools Node** again.
10. The event is scheduled. The result is appended to `AgentState`.
11. Execution routes back to the **Agent Node**.
12. The LLM sees the task is complete and generates a final summary text.
13. The graph routes to **END**.
