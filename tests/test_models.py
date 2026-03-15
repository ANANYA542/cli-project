import pytest
from src.models.task import Task, TaskList, TaskCategory, TaskPriority
from src.models.calendar_event import CalendarEvent


def test_task_creation():
    task = Task(
        title="Fix login bug",
        description="Users getting 500 error on login",
        category=TaskCategory.BUG_FIX,
        priority=TaskPriority.HIGH
    )
    
    assert task.title == "Fix login bug"
    assert task.is_actionable() is True
    assert task.has_deadline() is False
    assert task.is_complete is False


def test_task_list_filtering():
    t1 = Task(title="T1", description="D1", category="meeting", priority="high", due_date="2026-03-15")
    t2 = Task(title="T2", description="D2", category="bug_fix", priority="medium")
    t3 = Task(title="T3", description="D3", category="non_actionable", priority="low")
    
    task_list = TaskList(tasks=[t1, t2, t3])
    
    actionable = task_list.actionable_tasks()
    assert len(actionable) == 2
    assert t3 not in actionable
    
    with_deadlines = task_list.with_deadlines()
    assert len(with_deadlines) == 1
    assert with_deadlines[0].title == "T1"
    
    high_priority = task_list.by_priority("high")
    assert len(high_priority) == 1


def test_calendar_event_to_google_format():
    event = CalendarEvent(
        title="Team Sync",
        start_time="2026-03-15T10:00:00",
        end_time="2026-03-15T11:00:00",
        description="Weekly sync",
        priority="high"
    )
    
    google_format = event.to_google_event()
    
    assert google_format["summary"] == "[HIGH] Team Sync"
    assert google_format["start"]["dateTime"] == "2026-03-15T10:00:00"
    assert google_format["start"]["timeZone"] == "Asia/Kolkata"
