"""Input validation utilities."""

import re


def validate_date_format(date_str: str) -> bool:
    """Validate that a string is in YYYY-MM-DD format."""
    if not date_str:
        return False
    return bool(re.match(r"^\d{4}-\d{2}-\d{2}$", date_str))


def validate_time_format(time_str: str) -> bool:
    """Validate that a string is in HH:MM format (24-hour)."""
    if not time_str:
        return False
    return bool(re.match(r"^([01]\d|2[0-3]):([0-5]\d)$", time_str))


def sanitize_input(text: str) -> str:
    """Basic sanitization of user input text."""
    if not text:
        return ""
    # Remove control characters
    return re.sub(r'[\x00-\x1F\x7F]', '', text)


def validate_email_format(email: str) -> bool:
    """Validate email format structure."""
    if not email: return False
    return '@' in email and '.' in email.split('@')[-1]

