"""Message summarization service using LLM."""

import logging
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

logger = logging.getLogger(__name__)

SUMMARY_SYSTEM_PROMPT = """You are a message summarizer for a Slack workspace used by NST students.
Your job is to create concise, actionable summaries of conversations.

When summarizing:
1. Group related messages by topic (projects, attendance, exams, events)
2. Highlight key decisions made
3. List any action items or tasks mentioned
4. Note any deadlines (explicit or implicit)
5. Skip greetings, emoji reactions, and small talk

Format your summary as:
## Summary
[2-3 sentence overview]

## Key Topics
- [Topic 1]: [Brief summary]
- [Topic 2]: [Brief summary]

## Action Items
- [ ] [Task description] (assigned to: @person, due: date)

## Deadlines
- [Date]: [What's due]
"""


class MessageSummarizer:
    """Summarizes Slack conversations using an LLM."""

    def __init__(self, llm: ChatGroq):
        self.llm = llm

    def summarize(self, messages: list[dict]) -> str:
        """Generate a summary of Slack messages.

        Args:
            messages: List of dicts with 'user' and 'text' keys.

        Returns:
            Formatted summary string.
        """
        if not messages:
            return "No messages to summarize."

        formatted = "\n".join(
            f"@{msg['user']}: {msg['text']}" for msg in messages
        )

        response = self.llm.invoke([
            SystemMessage(content=SUMMARY_SYSTEM_PROMPT),
            HumanMessage(
                content=f"Summarize these Slack messages:\n\n{formatted}"
            ),
        ])

        logger.info(f"Generated summary for {len(messages)} messages")
        return response.content

    def extract_topics(self, messages: list[dict]) -> list[str]:
        """Extract main topics from a conversation."""
        if not messages:
            return []

        formatted = "\n".join(
            f"@{msg['user']}: {msg['text']}" for msg in messages
        )

        response = self.llm.invoke([
            SystemMessage(
                content="Extract the main topics from these Slack messages. "
                "Return only a comma-separated list of topics, nothing else."
            ),
            HumanMessage(content=formatted),
        ])

        topics = [t.strip() for t in response.content.split(",") if t.strip()]
        return topics
