"""Tool for reading messages from Slack."""

import logging
from langchain_core.tools import tool
from src.services.slack_client import SlackService

logger = logging.getLogger(__name__)


@tool
def read_slack_channel(channel_name: str, limit: int = 20) -> str:
    """Read recent messages from a Slack channel.
    
    Returns messages as a formatted string. Always use this to check
    what is happening in a channel before making decisions.
    
    Args:
        channel_name: Name of the channel (with or without #)
        limit: Number of recent messages to fetch (default: 20)
    """
    logger.info(f"Tool execution: read_slack_channel(channel={channel_name})")
    
    try:
        service = SlackService()
        messages = service.read_messages(channel_name, limit)
        
        if not messages:
            return f"No messages found in #{channel_name.lstrip('#')}."
            
        return f"Recent messages from #{channel_name}:\n" + service.format_messages(messages)
        
    except Exception as e:
        error_msg = f"Error reading Slack channel: {str(e)}"
        logger.error(error_msg)
        return error_msg
