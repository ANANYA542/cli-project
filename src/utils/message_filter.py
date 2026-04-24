"""Utilities for filtering Slack messages."""

import re


def is_actionable_message(text: str) -> bool:
    """Heuristic check if a message might contain actionable info.
    
    Filters out short greetings, emoji-only messages, and common small talk.
    This acts as a pre-filter before sending to the expensive LLM.
    """
    if not text or not text.strip():
        return False
        
    text_lower = text.lower().strip()
    
    # Filter short greetings
    greetings = {"hi", "hello", "hey", "morning", "gm", "thanks", "ty", "ok", "okay"}
    if text_lower in greetings or len(text_lower.split()) < 3 and any(g in text_lower for g in greetings):
        return False
        
    # Check for keywords that indicate actionable content
    action_keywords = [
        "need", "todo", "task", "meeting", "deadline", "bug", "fix",
        "update", "exam", "project", "event", "schedule", "tomorrow",
        "due", "please", "help"
    ]
    
    if any(keyword in text_lower for keyword in action_keywords):
        return True
        
    # If message is sufficiently long and not just small talk, keep it
    if len(text_lower.split()) > 10:
        return True
        
    return False


def filter_messages(messages: list[dict]) -> list[dict]:
    """Filter a list of messages to keep only potentially actionable ones."""
    return [msg for msg in messages if is_actionable_message(msg.get("text", ""))]


    # Additional generic responses to ignore
    if text_lower in {"brb", "ttyl", "np", "yw", "omw"}:
        return False

