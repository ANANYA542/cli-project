"""Date parsing utilities for handling natural language relative dates."""

from datetime import datetime, timedelta
import re


def parse_relative_date(text: str, reference_date: datetime = None) -> str:
    """Parse relative dates like 'tomorrow', 'next week' into YYYY-MM-DD.
    
    Args:
        text: Text containing relative date references
        reference_date: Base date (defaults to today)
        
    Returns:
        Formatted date string or the original text if no clear date found
    """
    ref = reference_date or datetime.now()
    text_lower = text.lower().strip()
    
    if text_lower in ("today", "tonight"):
        return ref.strftime("%Y-%m-%d")
        
    if text_lower == "tomorrow":
        return (ref + timedelta(days=1)).strftime("%Y-%m-%d")
        
    # Match "in X days"
    in_days_match = re.search(r"in\s+(\d+)\s+days?", text_lower)
    if in_days_match:
        days = int(in_days_match.group(1))
        return (ref + timedelta(days=days)).strftime("%Y-%m-%d")
        
    # Handle "next week" (assuming 7 days later for simplicity)
    if "next week" in text_lower:
        return (ref + timedelta(days=7)).strftime("%Y-%m-%d")
        
    # Handle implicit deadlines like "by friday"
    days_of_week = {
        "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
        "friday": 4, "saturday": 5, "sunday": 6
    }
    
    for day_name, target_weekday in days_of_week.items():
        if day_name in text_lower:
            current_weekday = ref.weekday()
            days_ahead = target_weekday - current_weekday
            if days_ahead <= 0:  # Target day already happened this week
                days_ahead += 7
            return (ref + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
            
    return text  # Return original if parsing fails
