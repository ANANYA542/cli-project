"""Google Calendar API authentication and service wrapper."""

import os
import logging
from typing import Optional

import httplib2
import certifi
import google_auth_httplib2
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

from config import settings

logger = logging.getLogger(__name__)


class GoogleCalendarService:
    """Wrapper around Google Calendar API with OAuth authentication."""

    def __init__(self):
        self.service = None
        self._authenticated = False

    def authenticate(self) -> bool:
        """Authenticate with Google Calendar using OAuth 2.0.

        Uses credentials.json for initial auth, saves token to token.json.
        Subsequent calls use the cached token.
        """
        creds = None

        if os.path.exists(settings.TOKEN_FILE):
            creds = Credentials.from_authorized_user_file(
                settings.TOKEN_FILE, settings.GOOGLE_SCOPES
            )

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                logger.info("Refreshing expired Google Calendar token")
                creds.refresh(Request())
            else:
                if not os.path.exists(settings.CREDENTIALS_FILE):
                    logger.error(
                        f"Missing {settings.CREDENTIALS_FILE}. "
                        "Download from Google Cloud Console."
                    )
                    return False

                logger.info("Starting Google Calendar OAuth flow")
                flow = InstalledAppFlow.from_client_secrets_file(
                    settings.CREDENTIALS_FILE, settings.GOOGLE_SCOPES
                )
                creds = flow.run_local_server(port=11991, open_browser=False)

            with open(settings.TOKEN_FILE, "w") as token_file:
                token_file.write(creds.to_json())

        http = httplib2.Http(ca_certs=certifi.where())
        authed_http = google_auth_httplib2.AuthorizedHttp(creds, http=http)
        self.service = build("calendar", "v3", http=authed_http)
        self._authenticated = True

        logger.info("Google Calendar authenticated successfully")
        return True

    def test_connection(self) -> dict:
        """Test the Google Calendar connection."""
        if not self._authenticated:
            return {"ok": False, "error": "Not authenticated"}

        try:
            from datetime import datetime

            now = datetime.utcnow().isoformat() + "Z"
            events = (
                self.service.events()
                .list(calendarId="primary", timeMin=now, maxResults=1)
                .execute()
            )
            count = len(events.get("items", []))
            return {"ok": True, "upcoming_events": count}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def create_event(self, event_body: dict) -> Optional[str]:
        """Create a calendar event and return the event link.

        Args:
            event_body: Google Calendar event dict with summary, start, end, etc.

        Returns:
            HTML link to the created event, or None on failure.
        """
        if not self._authenticated:
            logger.error("Cannot create event: not authenticated")
            return None

        try:
            created = (
                self.service.events()
                .insert(calendarId="primary", body=event_body)
                .execute()
            )
            link = created.get("htmlLink", "")
            logger.info(f"Created calendar event: {event_body.get('summary')}")
            return link
        except Exception as e:
            logger.error(f"Failed to create calendar event: {e}")
            return None

    def list_upcoming_events(self, max_results: int = 10) -> list[dict]:
        """List upcoming calendar events."""
        if not self._authenticated:
            return []

        try:
            from datetime import datetime

            now = datetime.utcnow().isoformat() + "Z"
            result = (
                self.service.events()
                .list(
                    calendarId="primary",
                    timeMin=now,
                    maxResults=max_results,
                    singleEvents=True,
                    orderBy="startTime",
                )
                .execute()
            )
            return result.get("items", [])
        except Exception as e:
            logger.error(f"Failed to list events: {e}")
            return []
