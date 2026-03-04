"""Configuration settings for the Slack Bot Agent."""

import os
from dotenv import load_dotenv

load_dotenv(override=True)


class Settings:
    """Central configuration loaded from environment variables."""

    SLACK_BOT_TOKEN: str = os.getenv("SLACK_BOT_TOKEN", "")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

    LLM_MODEL: str = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0"))

    DEFAULT_CHANNEL: str = os.getenv("DEFAULT_CHANNEL", "general")
    TIMEZONE: str = os.getenv("TIMEZONE", "Asia/Kolkata")
    MAX_MESSAGES: int = int(os.getenv("MAX_MESSAGES", "20"))
    MAX_ITERATIONS: int = int(os.getenv("MAX_ITERATIONS", "10"))

    TODO_FILE: str = os.getenv("TODO_FILE", "data/todos.json")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

    GOOGLE_SCOPES: list = ["https://www.googleapis.com/auth/calendar"]
    CREDENTIALS_FILE: str = "credentials.json"
    TOKEN_FILE: str = "token.json"

    @classmethod
    def validate(cls) -> list[str]:
        """Validate that required settings are configured. Returns list of errors."""
        errors = []
        if not cls.SLACK_BOT_TOKEN:
            errors.append("SLACK_BOT_TOKEN is not set")
        if not cls.GROQ_API_KEY:
            errors.append("GROQ_API_KEY is not set")
        return errors

    @classmethod
    def display(cls) -> str:
        """Return a safe display string of current settings (no secrets)."""
        return (
            f"Model: {cls.LLM_MODEL}\n"
            f"Temperature: {cls.LLM_TEMPERATURE}\n"
            f"Channel: {cls.DEFAULT_CHANNEL}\n"
            f"Timezone: {cls.TIMEZONE}\n"
            f"Max Messages: {cls.MAX_MESSAGES}\n"
            f"Max Iterations: {cls.MAX_ITERATIONS}\n"
            f"Log Level: {cls.LOG_LEVEL}"
        )


settings = Settings()
