"""LangGraph ReAct Agent construction."""

import logging
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

from config import settings
from src.agent.state import AgentState
from src.agent.prompts import get_system_prompt
from src.agent.callbacks import log_agent_step, log_tool_step
from src.services.llm_provider import get_llm_with_tools
from src.tools import read_slack_channel, schedule_calendar_event, add_to_todo_list, get_todo_list

logger = logging.getLogger(__name__)


def should_continue(state: AgentState) -> str:
    """Determine the next node based on the LLM's response.
    
    If the LLM returned a tool_call, route to the 'tools' node.
    Otherwise, the LLM gave a final response, so route to 'end'.
    """
    messages = state["messages"]
    last_message = messages[-1]
    
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return "end"


def build_agent(human_in_the_loop: bool = False):
    """Build and compile the LangGraph ReAct agent.
    
    Args:
        human_in_the_loop: If True, execution will pause before tools run
                           to allow human approval.
    """
    logger.info("Building ReAct agent graph...")
    
    # 1. Define Tools
    tools = [
        read_slack_channel,
        schedule_calendar_event,
        add_to_todo_list,
        get_todo_list
    ]
    
    # 2. Initialize LLM bound with tools
    llm = get_llm_with_tools(tools)
    
    # 3. Define the LLM Agent Node
    def call_agent(state: AgentState) -> dict:
        """Call the LLM with the current conversation history."""
        # Prepend the system prompt dynamically
        messages = [SystemMessage(content=get_system_prompt())] + state["messages"]
        response = llm.invoke(messages)
        
        # We return a dict to update the state.
        # Because we use the `add_messages` reducer, this new message is appended.
        result = {"messages": [response]}
        log_agent_step(result)
        return result
        
    # 4. Define the Tools Node
    def call_tools(state: AgentState) -> dict:
        """Execute the tool chosen by the LLM."""
        node = ToolNode(tools)
        result = node.invoke(state)
        log_tool_step(result)
        return result
        
    # 5. Build Graph Structure
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("agent", call_agent)
    graph.add_node("tools", call_tools)
    
    # Add edges
    graph.add_edge(START, "agent")
    
    # Conditional edge from agent to either tools or END
    graph.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "end": END
        }
    )
    
    # After tools run, go back to the agent to reason again
    graph.add_edge("tools", "agent")
    
    # 6. Compile Graph
    memory = MemorySaver()
    interrupt = ["tools"] if human_in_the_loop else []
    
    app = graph.compile(
        checkpointer=memory,
        interrupt_before=interrupt
    )
    
    logger.info("Agent built and compiled successfully.")
    return app
