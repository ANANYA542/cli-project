"""Test Slack and Google Calendar connectivity."""

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.services.slack_client import SlackService
from src.services.google_calendar import GoogleCalendarService
from config import settings


def test_slack():
    print("Testing Slack Connection...")
    if not settings.SLACK_BOT_TOKEN:
        print("  ❌ ERROR: SLACK_BOT_TOKEN is not set in .env")
        return False
        
    service = SlackService()
    result = service.test_connection()
    
    if result["ok"]:
        print(f"  ✅ SUCCESS: Connected to workspace '{result['team']}' as bot '{result['user']}'")
        return True
    else:
        print(f"  ❌ ERROR: {result['error']}")
        return False


def test_calendar():
    print("\nTesting Google Calendar Connection...")
    service = GoogleCalendarService()
    
    # Try to authenticate
    if not service.authenticate():
        print("  ❌ ERROR: Authentication failed. Check credentials.json.")
        return False
        
    # Test API call
    result = service.test_connection()
    if result["ok"]:
        print(f"  ✅ SUCCESS: Calendar API is working. Found {result['upcoming_events']} upcoming events.")
        return True
    else:
        print(f"  ❌ ERROR: {result['error']}")
        return False


if __name__ == "__main__":
    print("Running Diagnostics...\n" + "-"*30)
    slack_ok = test_slack()
    cal_ok = test_calendar()
    
    print("\n" + "-"*30)
    if slack_ok and cal_ok:
        print("All systems ready! You can now run the agent.")
    else:
        print("Some tests failed. Please fix the errors above.")
