"""LLM provider initialization using Groq."""

import logging
from langchain_groq import ChatGroq
from config import settings

logger = logging.getLogger(__name__)


def get_llm() -> ChatGroq:
    """Initialize and return the LLM instance."""
    errors = settings.validate()
    if "GROQ_API_KEY is not set" in errors:
        raise ValueError("GROQ_API_KEY environment variable is required")

    logger.info(f"Initializing LLM: {settings.LLM_MODEL} (temp={settings.LLM_TEMPERATURE})")

    return ChatGroq(
        model=settings.LLM_MODEL,
        temperature=settings.LLM_TEMPERATURE,
        api_key=settings.GROQ_API_KEY,
    )


def get_llm_with_tools(tools: list) -> ChatGroq:
    """Initialize LLM and bind it with the provided tools.

    This gives the LLM awareness of available tools so it can
    decide which ones to call during the ReAct loop.
    """
    llm = get_llm()
    logger.info(f"Binding {len(tools)} tools to LLM: {[t.name for t in tools]}")
    return llm.bind_tools(tools)
