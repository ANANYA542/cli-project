"""CalendarEvent Pydantic model for Google Calendar scheduling."""

from pydantic import BaseModel, Field
from typing import Optional


class CalendarEvent(BaseModel):
    """Represents a calendar event to be scheduled on Google Calendar."""

    title: str = Field(
        description="Event title/summary"
    )
    start_time: str = Field(
        description="Start time in ISO format (YYYY-MM-DDTHH:MM:SS)"
    )
    end_time: str = Field(
        description="End time in ISO format (YYYY-MM-DDTHH:MM:SS)"
    )
    description: Optional[str] = Field(
        default=None,
        description="Event description with context from Slack"
    )
    priority: str = Field(
        default="medium",
        description="Priority level: high, medium, low"
    )
    timezone: str = Field(
        default="Asia/Kolkata",
        description="Timezone for the event"
    )
    source_task: Optional[str] = Field(
        default=None,
        description="Title of the task this event was created from"
    )

    def to_google_event(self) -> dict:
        """Convert to Google Calendar API event format."""
        return {
            "summary": f"[{self.priority.upper()}] {self.title}",
            "description": self.description or "",
            "start": {
                "dateTime": self.start_time,
                "timeZone": self.timezone,
            },
            "end": {
                "dateTime": self.end_time,
                "timeZone": self.timezone,
            },
        }

    def to_display_string(self) -> str:
        """Format event for human-readable display."""
        priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(
            self.priority, "⚪"
        )
        return (
            f"{priority_icon} {self.title}\n"
            f"   📅 {self.start_time} → {self.end_time}\n"
            f"   📝 {self.description or 'No description'}"
        )
