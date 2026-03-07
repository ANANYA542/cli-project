"""Tool for scheduling events on Google Calendar."""

import logging
from datetime import datetime, timedelta
from langchain_core.tools import tool
from src.services.google_calendar import GoogleCalendarService
from src.utils.validators import validate_date_format, validate_time_format

logger = logging.getLogger(__name__)


@tool
def schedule_calendar_event(
    title: str,
    date: str,
    time: str,
    duration_minutes: int,
    priority: str,
    description: str
) -> str:
    """Schedule an event on Google Calendar.
    
    Args:
        title: Short title for the event
        date: Date in YYYY-MM-DD format
        time: Start time in HH:MM format (24-hour)
        duration_minutes: Event duration in minutes
        priority: high, medium, or low
        description: Details and context for the event
    """
    logger.info(f"Tool execution: schedule_calendar_event(title='{title}', date={date})")
    
    # Validate inputs
    if not validate_date_format(date):
        return f"Error: Invalid date format '{date}'. Must be YYYY-MM-DD."
    if not validate_time_format(time):
        return f"Error: Invalid time format '{time}'. Must be HH:MM."
        
    try:
        start_dt = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
        end_dt = start_dt + timedelta(minutes=int(duration_minutes))
        
        service = GoogleCalendarService()
        if not service.authenticate():
            return "Error: Could not authenticate with Google Calendar."
            
        event_body = {
            "summary": f"[{priority.upper()}] {title}",
            "description": description,
            "start": {
                "dateTime": start_dt.isoformat(),
                "timeZone": "Asia/Kolkata",
            },
            "end": {
                "dateTime": end_dt.isoformat(),
                "timeZone": "Asia/Kolkata",
            },
        }
        
        link = service.create_event(event_body)
        if link:
            return f"Successfully scheduled '{title}' on {date} at {time}.\nLink: {link}"
        else:
            return "Failed to schedule event. Check logs for details."
            
    except Exception as e:
        error_msg = f"Error scheduling event: {str(e)}"
        logger.error(error_msg)
        return error_msg
