"""
EmailManager — Gmail read, summarise, and voice-draft replies.
Uses the Gmail API (same OAuth flow as Google Calendar).
Requires google-api-python-client, google-auth-oauthlib.

Commands:
  "check email" / "read emails"
  "read that email" / "reply to that email"
  "send email to <name>"
"""

import base64
import os
import threading
from email.mime.text import MIMEText
from config import CFG


def _build_gmail():
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    SCOPES = [
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/gmail.send",
    ]
    token_path = "gmail_token.json"
    creds = None
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists("credentials.json"):
                return None
            flow  = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, "w") as f:
            f.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)


class EmailManager:
    def __init__(self, gui, tts, brain=None):
        self.gui   = gui
        self.tts   = tts
        self.brain = brain     # LLMBrain — optional, for drafting
        self._svc  = None
        self._last_emails = []   # cache for "read that / reply to that"
        self._init()

    def _init(self):
        try:
            self._svc = _build_gmail()
            if self._svc:
                self.gui.write("Email: Gmail API online.", tag="system")
            else:
                self.gui.write(
                    "Email: credentials.json not found. "
                    "Add Google Cloud credentials to enable Gmail.",
                    tag="system"
                )
        except Exception as e:
            self.gui.write(f"Email init error: {e}", tag="system")

    # ── Public ────────────────────────────────────────────────────────────

    def check_emails(self):
        threading.Thread(target=self._check_worker, daemon=True).start()

    def read_email(self, index: int = 0):
        threading.Thread(target=self._read_worker, args=(index,), daemon=True).start()

    def reply_to_email(self, index: int = 0, draft_text: str = ""):
        threading.Thread(
            target=self._reply_worker, args=(index, draft_text), daemon=True
        ).start()

    # ── Workers ───────────────────────────────────────────────────────────

    def _check_worker(self):
        if not self._svc:
            self.tts.speak("Gmail is not configured, sir.")
            return
        try:
            results = self._svc.users().messages().list(
                userId="me", labelIds=["INBOX", "UNREAD"], maxResults=5
            ).execute()
            msgs = results.get("messages", [])
            if not msgs:
                self.tts.speak("No unread emails, sir.")
                return

            self._last_emails = []
            summaries = []
            for m in msgs:
                msg   = self._svc.users().messages().get(
                    userId="me", id=m["id"], format="metadata",
                    metadataHeaders=["From", "Subject"]
                ).execute()
                hdrs  = {h["name"]: h["value"]
                         for h in msg["payload"]["headers"]}
                snip  = msg.get("snippet", "")
                entry = {
                    "id":      m["id"],
                    "from":    hdrs.get("From", "Unknown"),
                    "subject": hdrs.get("Subject", "No subject"),
                    "snippet": snip,
                }
                self._last_emails.append(entry)
                sender = hdrs.get("From", "Unknown").split("<")[0].strip()
                summaries.append(f"From {sender}: {hdrs.get('Subject', 'No subject')}")

            count = len(summaries)
            intro = f"You have {count} unread email{'s' if count != 1 else ''}, sir. "
            body  = ". ".join(summaries)
            self.tts.speak(intro + body + ". Say 'read email 1' to hear the full message.")
            for i, e in enumerate(self._last_emails, 1):
                self.gui.write(f"  [{i}] {e['subject']} — {e['from']}", tag="system")

        except Exception as e:
            self.gui.write(f"Email check error: {e}", tag="system")
            self.tts.speak("Email check failed, sir.")

    def _read_worker(self, index: int):
        if not self._last_emails:
            self.tts.speak("Please check emails first, sir. Say 'check email'.")
            return
        if index < 1 or index > len(self._last_emails):
            index = 1
        entry = self._last_emails[index - 1]
        self.tts.speak(
            f"Email {index}. From: {entry['from']}. "
            f"Subject: {entry['subject']}. "
            f"Preview: {entry['snippet'][:200]}"
        )

        # Offer LLM summary if brain available
        if self.brain:
            summary = self.brain.chat(
                f"Summarise this email in one sentence: {entry['snippet']}"
            )
            self.tts.speak(f"JARVIS summary: {summary}")

    def _reply_worker(self, index: int, draft_text: str):
        if not self._last_emails or index < 1:
            self.tts.speak("No email selected to reply to, sir.")
            return
        entry = self._last_emails[index - 1]

        if not draft_text and self.brain:
            draft_text = self.brain.chat(
                f"Draft a brief, professional reply to this email. "
                f"From: {entry['from']}. Subject: {entry['subject']}. "
                f"Content: {entry['snippet']}"
            )
            self.tts.speak(f"Suggested reply: {draft_text}. Shall I send it, sir?")
            self.gui.write(f"Draft reply:\n{draft_text}", tag="system")
        else:
            self._send_reply(entry, draft_text)

    def send_confirmed_reply(self, index: int, text: str):
        if not self._last_emails or index < 1:
            return
        entry = self._last_emails[index - 1]
        threading.Thread(
            target=self._send_reply, args=(entry, text), daemon=True
        ).start()

    def _send_reply(self, entry: dict, text: str):
        try:
            recipient = entry["from"]
            subject   = "Re: " + entry["subject"]
            mime      = MIMEText(text)
            mime["To"]      = recipient
            mime["Subject"] = subject
            raw = base64.urlsafe_b64encode(mime.as_bytes()).decode()
            self._svc.users().messages().send(
                userId="me", body={"raw": raw}
            ).execute()
            self.tts.speak("Reply sent, sir.")
        except Exception as e:
            self.gui.write(f"Email send error: {e}", tag="system")
            self.tts.speak("Could not send the reply, sir.")
