"""Logging callbacks and observability for LangGraph."""

import logging
from typing import Any

logger = logging.getLogger(__name__)


def log_agent_step(state: dict) -> None:
    """Log the current state after the agent node executes."""
    messages = state.get("messages", [])
    if not messages:
        return
        
    last_msg = messages[-1]
    
    # If the LLM decided to call a tool
    if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
        for tc in last_msg.tool_calls:
            logger.info(f"🤖 Agent decided to call: {tc['name']}")
    # If the LLM returned a final text response
    elif last_msg.content:
        preview = last_msg.content[:100] + ("..." if len(last_msg.content) > 100 else "")
        logger.info(f"🤖 Agent response: {preview}")


def log_tool_step(state: dict) -> None:
    """Log the current state after the tools node executes."""
    messages = state.get("messages", [])
    if not messages:
        return
        
    last_msg = messages[-1]
    
    # Tool response is typically a ToolMessage
    if hasattr(last_msg, "name"):
        preview = str(last_msg.content)[:100] + ("..." if len(str(last_msg.content)) > 100 else "")
        logger.info(f"🔧 Tool '{last_msg.name}' returned: {preview}")
