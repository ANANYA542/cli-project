"""Slack SDK wrapper for reading channel messages."""

import logging
from typing import Optional
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from config import settings

logger = logging.getLogger(__name__)


class SlackService:
    """Wrapper around Slack WebClient for channel operations."""

    def __init__(self, token: Optional[str] = None):
        self.token = token or settings.SLACK_BOT_TOKEN
        if not self.token:
            raise ValueError("SLACK_BOT_TOKEN is required")
        self.client = WebClient(token=self.token)
        self._user_cache: dict[str, str] = {}
        self._channel_cache: dict[str, str] = {}

    def test_connection(self) -> dict:
        """Test the Slack connection and return auth info."""
        try:
            auth = self.client.auth_test()
            return {
                "ok": True,
                "user": auth["user"],
                "team": auth["team"],
            }
        except SlackApiError as e:
            return {"ok": False, "error": e.response["error"]}

    def get_channel_id(self, channel_name: str) -> Optional[str]:
        """Look up a channel ID by name. Uses cache to avoid repeated API calls."""
        channel_name = channel_name.lstrip("#")

        if channel_name in self._channel_cache:
            return self._channel_cache[channel_name]

        try:
            channels = self.client.conversations_list(
                types="public_channel,private_channel"
            )
            for ch in channels["channels"]:
                self._channel_cache[ch["name"]] = ch["id"]
                if ch["name"] == channel_name:
                    return ch["id"]
        except SlackApiError as e:
            logger.error(f"Failed to list channels: {e.response['error']}")

        return None

    def get_user_name(self, user_id: str) -> str:
        """Resolve a Slack user ID to their real name. Uses cache."""
        if user_id in self._user_cache:
            return self._user_cache[user_id]

        try:
            info = self.client.users_info(user=user_id)
            name = info["user"]["real_name"]
            self._user_cache[user_id] = name
            return name
        except (SlackApiError, KeyError):
            self._user_cache[user_id] = user_id
            return user_id

    def read_messages(
        self,
        channel_name: str,
        limit: Optional[int] = None,
    ) -> list[dict]:
        """Read recent messages from a Slack channel.

        Returns a list of dicts with 'user', 'text', and 'timestamp' keys.
        """
        channel_name = channel_name.lstrip("#")
        limit = limit or settings.MAX_MESSAGES

        channel_id = self.get_channel_id(channel_name)
        if not channel_id:
            logger.warning(f"Channel #{channel_name} not found")
            return []

        try:
            result = self.client.conversations_history(
                channel=channel_id, limit=limit
            )
            messages = []
            for msg in result["messages"]:
                user_id = msg.get("user", "unknown")
                user_name = self.get_user_name(user_id)
                messages.append({
                    "user": user_name,
                    "text": msg.get("text", ""),
                    "timestamp": msg.get("ts", ""),
                })

            logger.info(
                f"Read {len(messages)} messages from #{channel_name}"
            )
            return messages

        except SlackApiError as e:
            logger.error(f"Failed to read messages: {e.response['error']}")
            return []

    def format_messages(self, messages: list[dict]) -> str:
        """Format a list of messages into a readable string."""
        if not messages:
            return "No messages found."

        lines = []
        for msg in messages:
            lines.append(f"- @{msg['user']}: {msg['text']}")
        return "\n".join(lines)
