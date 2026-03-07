"""State definition for the ReAct Agent."""

import operator
from typing import TypedDict, Annotated


class AgentState(TypedDict):
    """Shared state for the ReAct Agent.
    
    The `messages` field accumulates all conversation history,
    including HumanMessage, AIMessage, and ToolMessage objects.
    The `add_messages` reducer appends new messages instead of overwriting.
    """
    messages: Annotated[list, operator.add]
