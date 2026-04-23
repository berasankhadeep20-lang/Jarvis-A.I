import datetime
import os

import pytz
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from SpeechVoiceRecog import SpeechVoiceRecognition

_SCOPES = ["https://www.googleapis.com/auth/calendar"]
_IST = pytz.timezone("Asia/Kolkata")


class GoogleCalendar:
    def __init__(self, gui):
        self.creds = None
        self.assistant = SpeechVoiceRecognition(gui)
        self.gui = gui

        # Load cached credentials if available
        if os.path.exists("token.json"):
            try:
                self.creds = Credentials.from_authorized_user_file("token.json", _SCOPES)
            except Exception:
                self.creds = None

    def authenticate_google_calendar(self):
        """Authenticate and return a Google Calendar service object."""
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                try:
                    self.creds.refresh(Request())
                except Exception:
                    self.creds = None  # Force re-auth if refresh fails

            if not self.creds:
                if not os.path.exists("credentials.json"):
                    self.assistant.speak(
                        "credentials.json not found. Please download it from Google Cloud Console "
                        "and place it in the project directory."
                    )
                    return None
                flow = InstalledAppFlow.from_client_secrets_file("credentials.json", _SCOPES)
                self.creds = flow.run_local_server(port=0)

            with open("token.json", "w", encoding="utf-8") as token:
                token.write(self.creds.to_json())

        return build("calendar", "v3", credentials=self.creds)

    def get_event_details(self):
        """Prompt user for event title, date, time, and duration."""
        self.assistant.speak("Enter the event title:")
        summary = self.assistant.taketextcommand().strip()
        if not summary:
            self.assistant.speak("No title entered. Cancelling.")
            return None, None, None

        # Date
        self.assistant.speak("Enter the date in YYYY-MM-DD format:")
        date_str = self.assistant.taketextcommand().strip()

        # Time
        self.assistant.speak("Enter the start time in 24-hour HH:MM format:")
        time_str = self.assistant.taketextcommand().strip()

        try:
            naive_dt = datetime.datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            start_time = _IST.localize(naive_dt)
        except ValueError:
            self.assistant.speak(
                "Invalid date or time format. Use YYYY-MM-DD for date and HH:MM for time."
            )
            return None, None, None

        now_ist = datetime.datetime.now(_IST)
        if start_time <= now_ist:
            self.assistant.speak(
                "That date and time is in the past. Please choose a future date and time."
            )
            return None, None, None

        # Duration
        self.assistant.speak("Enter the event duration in hours (e.g. 1 or 1.5). Default is 1 hour.")
        duration_str = self.assistant.taketextcommand().strip()
        try:
            duration_hours = float(duration_str) if duration_str else 1.0
            if duration_hours <= 0:
                raise ValueError
        except ValueError:
            self.assistant.speak("Invalid duration. Using 1 hour as default.")
            duration_hours = 1.0

        return summary, start_time, duration_hours

    def schedule_event(self, service, summary: str, start_time: datetime.datetime, duration_hours: float):
        """Create a calendar event via the API."""
        end_time = start_time + datetime.timedelta(hours=duration_hours)
        event = {
            "summary": summary,
            "start": {"dateTime": start_time.isoformat(), "timeZone": "Asia/Kolkata"},
            "end": {"dateTime": end_time.isoformat(), "timeZone": "Asia/Kolkata"},
        }
        try:
            created = service.events().insert(calendarId="primary", body=event).execute()
            link = created.get("htmlLink", "")
            self.assistant.speak(f"Event '{summary}' has been created successfully.")
            if link:
                self.gui.write(f"Event link: {link}", tag="system")
        except HttpError as e:
            self.assistant.speak(f"Failed to create event. Google API error: {e.reason}")

    def google_calendar(self):
        service = self.authenticate_google_calendar()
        if service is None:
            return
        summary, start_time, duration_hours = self.get_event_details()
        if summary and start_time:
            self.schedule_event(service, summary, start_time, duration_hours)
