"""Tool for managing a local to-do list."""

import os
import json
import logging
from langchain_core.tools import tool
from config import settings

logger = logging.getLogger(__name__)


def _load_todos() -> list[dict]:
    """Load todos from JSON file."""
    try:
        os.makedirs(os.path.dirname(settings.TODO_FILE), exist_ok=True)
        if not os.path.exists(settings.TODO_FILE):
            return []
            
        with open(settings.TODO_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load todos: {e}")
        return []

def _save_todos(todos: list[dict]):
    """Save todos to JSON file."""
    try:
        os.makedirs(os.path.dirname(settings.TODO_FILE), exist_ok=True)
        with open(settings.TODO_FILE, 'w') as f:
            json.dump(todos, f, indent=2)
    except Exception as e:
        logger.error(f"Failed to save todos: {e}")


@tool
def add_to_todo_list(title: str, description: str, category: str, due_date: str = "") -> str:
    """Add a new task to the local to-do list.
    
    Use this when an actionable item is found but doesn't need to be
    scheduled on the calendar (e.g., general tasks, bugs, follow-ups).
    
    Args:
        title: Short task title
        description: Detailed task description
        category: meeting, deadline, bug_fix, follow_up, or project
        due_date: Due date if applicable (YYYY-MM-DD), otherwise empty string
    """
    logger.info(f"Tool execution: add_to_todo_list(title='{title}')")
    
    try:
        todos = _load_todos()
        new_task = {
            "id": len(todos) + 1,
            "title": title,
            "description": description,
            "category": category,
            "due_date": due_date,
            "status": "pending"
        }
        
        todos.append(new_task)
        _save_todos(todos)
        
        return f"Successfully added task: {title} (ID: {new_task['id']})"
        
    except Exception as e:
        return f"Error adding task to to-do list: {str(e)}"


@tool
def get_todo_list(status: str = "pending") -> str:
    """Retrieve the current to-do list.
    
    Args:
        status: Filter by status ('pending', 'completed', or 'all')
    """
    logger.info(f"Tool execution: get_todo_list(status='{status}')")
    
    try:
        todos = _load_todos()
        
        if status != "all":
            todos = [t for t in todos if t.get("status") == status]
            
        if not todos:
            return f"No {status} tasks found."
            
        formatted = [f"To-Do List ({status}):"]
        for t in todos:
            due = f" (Due: {t.get('due_date')})" if t.get('due_date') else ""
            formatted.append(f"- [{t['id']}] {t['title']} [{t['category']}]{due}")
            
        return "\n".join(formatted)
        
    except Exception as e:
        return f"Error retrieving to-do list: {str(e)}"
