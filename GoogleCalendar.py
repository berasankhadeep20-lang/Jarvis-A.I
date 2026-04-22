import datetime
import os

import pytz
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from SpeechVoiceRecog import SpeechVoiceRecognition


class GoogleCalendar:
    def __init__(self, gui):
        self.scopes = ["https://www.googleapis.com/auth/calendar"]
        self.creds = None
        if os.path.exists("token.json"):
            self.creds = Credentials.from_authorized_user_file("token.json", self.scopes)
        self.assistant = SpeechVoiceRecognition(gui)

    def authenticate_google_calendar(self):
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file("credentials.json", self.scopes)
                self.creds = flow.run_local_server(port=0)
            with open("token.json", "w", encoding="utf-8") as token:
                token.write(self.creds.to_json())
        return build("calendar", "v3", credentials=self.creds)

    def get_event_details(self):
        self.assistant.speak("Please enter the event title")
        summary = self.assistant.taketextcommand().strip()

        self.assistant.speak("Please enter the date (YYYY-MM-DD)")
        date_str = self.assistant.taketextcommand().strip()
        self.assistant.speak("Please enter the time (HH:MM in 24-hour format)")
        time_str = self.assistant.taketextcommand().strip()

        try:
            naive_start_time = datetime.datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %H:%M")
            timezone = pytz.timezone("Asia/Kolkata")
            start_time = timezone.localize(naive_start_time)
        except ValueError:
            self.assistant.speak("The date or time format is incorrect.")
            return None, None

        if start_time <= datetime.datetime.now(pytz.utc):
            self.assistant.speak("The specified time is in the past. Please choose a future date and time.")
            return None, None

        return summary, start_time

    def schedule_event(self, service, summary, start_time):
        end_time = start_time + datetime.timedelta(hours=1)
        event = {
            "summary": summary,
            "start": {"dateTime": start_time.isoformat(), "timeZone": "Asia/Kolkata"},
            "end": {"dateTime": end_time.isoformat(), "timeZone": "Asia/Kolkata"},
        }
        created = service.events().insert(calendarId="primary", body=event).execute()
        self.assistant.speak(f"Event created: {created.get('htmlLink')}")

    def google_calendar(self):
        service = self.authenticate_google_calendar()
        summary, start_time = self.get_event_details()
        if summary and start_time:
            self.schedule_event(service, summary, start_time)
