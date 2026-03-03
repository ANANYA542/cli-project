"""Task and TaskList Pydantic models for structured task extraction."""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class TaskCategory(str, Enum):
    """Categories for extracted tasks."""
    MEETING = "meeting"
    DEADLINE = "deadline"
    BUG_FIX = "bug_fix"
    FOLLOW_UP = "follow_up"
    PROJECT = "project"
    ATTENDANCE = "attendance"
    EXAM = "exam"
    EVENT = "event"
    NON_ACTIONABLE = "non_actionable"


class TaskPriority(str, Enum):
    """Priority levels for tasks."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Task(BaseModel):
    """Represents a single actionable task extracted from Slack messages."""

    title: str = Field(
        description="Short, descriptive task title"
    )
    description: str = Field(
        description="Detailed description of what needs to be done"
    )
    category: str = Field(
        description="Task category: meeting, deadline, bug_fix, follow_up, project, attendance, exam, event, non_actionable"
    )
    priority: str = Field(
        default="medium",
        description="Priority level: high, medium, low"
    )
    due_date: Optional[str] = Field(
        default=None,
        description="Due date in YYYY-MM-DD format, if identified"
    )
    source_message: Optional[str] = Field(
        default=None,
        description="Original Slack message this task was extracted from"
    )
    assigned_to: Optional[str] = Field(
        default=None,
        description="Person assigned to this task, if mentioned"
    )
    is_complete: bool = Field(
        default=False,
        description="Whether the task has been completed"
    )

    def is_actionable(self) -> bool:
        """Check if this task is actionable (not non_actionable)."""
        return self.category != TaskCategory.NON_ACTIONABLE

    def has_deadline(self) -> bool:
        """Check if this task has a due date."""
        return self.due_date is not None

    def to_display_string(self) -> str:
        """Format task for human-readable display."""
        status = "✅" if self.is_complete else "⬜"
        priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(
            self.priority, "⚪"
        )
        deadline = f" (due: {self.due_date})" if self.due_date else ""
        return f"{status} {priority_icon} [{self.category}] {self.title}{deadline}"


class TaskList(BaseModel):
    """Collection of extracted tasks from a Slack conversation."""

    tasks: list[Task] = Field(
        default_factory=list,
        description="List of extracted tasks"
    )

    def actionable_tasks(self) -> list[Task]:
        """Return only actionable tasks."""
        return [t for t in self.tasks if t.is_actionable()]

    def by_priority(self, priority: str) -> list[Task]:
        """Filter tasks by priority level."""
        return [t for t in self.tasks if t.priority == priority]

    def with_deadlines(self) -> list[Task]:
        """Return tasks that have deadlines."""
        return [t for t in self.tasks if t.has_deadline()]

    def summary(self) -> str:
        """Generate a summary of the task list."""
        total = len(self.tasks)
        actionable = len(self.actionable_tasks())
        high = len(self.by_priority("high"))
        with_deadline = len(self.with_deadlines())
        return (
            f"Total tasks: {total}\n"
            f"Actionable: {actionable}\n"
            f"High priority: {high}\n"
            f"With deadlines: {with_deadline}"
        )
