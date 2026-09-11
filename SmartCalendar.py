"""
SmartCalendar — Natural language Google Calendar integration.
Upgrades the basic GoogleCalendar module with:
  - dateparser for natural language dates ("next Tuesday at 3pm")
  - Daily briefing on boot
  - Upcoming event reminders (fires 15 min before)
  - LLM-powered slot finding
"""

import datetime
import os
import threading
import time
from config import CFG


def _build_service():
    """Authenticate and return a Google Calendar service object."""
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    SCOPES = ["https://www.googleapis.com/auth/calendar"]
    creds  = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists("credentials.json"):
                return None
            flow  = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as f:
            f.write(creds.to_json())
    return build("calendar", "v3", credentials=creds)


class SmartCalendar:
    def __init__(self, gui, tts):
        self.gui     = gui
        self.tts     = tts
        self._svc    = None
        self._tz     = "Asia/Kolkata"
        self._init()

    def _init(self):
        try:
            self._svc = _build_service()
            if self._svc:
                self.gui.write("Calendar: Google Calendar online.", tag="system")
            else:
                self.gui.write(
                    "Calendar: credentials.json not found. "
                    "Follow README setup for Google Calendar.",
                    tag="system"
                )
        except Exception as e:
            self.gui.write(f"Calendar init error: {e}", tag="system")

    # ── Daily briefing ────────────────────────────────────────────────────

    def daily_briefing(self) -> str:
        """Return a spoken summary of today's events."""
        if not self._svc:
            return "Google Calendar is not configured, sir."
        try:
            import pytz
            tz    = pytz.timezone(self._tz)
            now   = datetime.datetime.now(tz)
            end   = now.replace(hour=23, minute=59, second=59)
            events = self._get_events(now, end, max_results=10)
            if not events:
                return "You have no events scheduled for today, sir."
            lines = []
            for e in events:
                start = e["start"].get("dateTime", e["start"].get("date", ""))
                if "T" in start:
                    dt  = datetime.datetime.fromisoformat(start).astimezone(tz)
                    t   = dt.strftime("%I:%M %p")
                else:
                    t = "all day"
                lines.append(f"{t}: {e.get('summary','Unnamed event')}")
            return "Today's schedule: " + ". ".join(lines) + "."
        except Exception as e:
            return f"Could not fetch calendar: {e}"

    # ── Reminder thread ───────────────────────────────────────────────────

    def start_reminders(self):
        threading.Thread(target=self._reminder_loop, daemon=True).start()

    def _reminder_loop(self):
        notified = set()
        while True:
            try:
                if self._svc:
                    import pytz
                    tz   = pytz.timezone(self._tz)
                    now  = datetime.datetime.now(tz)
                    soon = now + datetime.timedelta(minutes=16)
                    events = self._get_events(now, soon, max_results=5)
                    for e in events:
                        eid   = e.get("id", "")
                        start = e["start"].get("dateTime", "")
                        if not start or eid in notified:
                            continue
                        dt  = datetime.datetime.fromisoformat(start)
                        if dt.tzinfo is None:
                            dt = pytz.timezone(self._tz).localize(dt)
                        diff = (dt - now).total_seconds()
                        if 0 < diff <= 900:   # within 15 minutes
                            name = e.get("summary", "an event")
                            mins = int(diff / 60)
                            self.tts.speak(
                                f"Sir, {name} starts in {mins} minutes."
                            )
                            notified.add(eid)
            except Exception:
                pass
            time.sleep(60)   # check every minute

    # ── Natural language scheduling ───────────────────────────────────────

    def schedule_natural(self, user_text: str):
        """Parse natural language and create an event. Runs in background."""
        threading.Thread(
            target=self._schedule_worker, args=(user_text,), daemon=True
        ).start()

    def _schedule_worker(self, user_text: str):
        if not self._svc:
            self.tts.speak("Google Calendar is not configured, sir.")
            return
        try:
            import dateparser
            import pytz

            # Extract title (before the time phrase)
            title = user_text
            for kw in ("at ", "on ", "for ", "tomorrow", "next ", "today"):
                idx = user_text.lower().find(kw)
                if idx > 0:
                    title = user_text[:idx].strip()
                    break

            # Parse datetime
            dt = dateparser.parse(
                user_text,
                settings={"PREFER_DATES_FROM": "future",
                          "TIMEZONE": self._tz,
                          "RETURN_AS_TIMEZONE_AWARE": True},
            )
            if not dt:
                self.tts.speak("I could not parse the date and time from that, sir.")
                return

            end_dt = dt + datetime.timedelta(hours=1)
            event  = {
                "summary": title or "JARVIS Event",
                "start":   {"dateTime": dt.isoformat(),      "timeZone": self._tz},
                "end":     {"dateTime": end_dt.isoformat(),  "timeZone": self._tz},
            }
            created = self._svc.events().insert(calendarId="primary", body=event).execute()
            t_str   = dt.strftime("%A %d %B at %I:%M %p")
            self.tts.speak(
                f"Done, sir. I've scheduled '{title}' for {t_str}."
            )
            self.gui.write(f"Event created: {created.get('htmlLink', '')}", tag="system")

        except ImportError:
            self.tts.speak("dateparser not installed. Run: pip install dateparser")
        except Exception as e:
            self.gui.write(f"Calendar schedule error: {e}", tag="system")
            self.tts.speak("I couldn't create that event, sir.")

    # ── Helpers ───────────────────────────────────────────────────────────

    def _get_events(self, time_min, time_max, max_results=10):
        result = self._svc.events().list(
            calendarId="primary",
            timeMin=time_min.isoformat(),
            timeMax=time_max.isoformat(),
            maxResults=max_results,
            singleEvents=True,
            orderBy="startTime",
        ).execute()
        return result.get("items", [])
