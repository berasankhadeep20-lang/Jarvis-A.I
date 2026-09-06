"""
JARVIS — Entry point
Run:  python main.py
"""
from GUI import GUI
from SpeechVoiceRecog import SpeechVoiceRecognition
from WebSurfing import WebSurfing
from FileManagement import FileManaging
from DateTime import DateTime
from FileReader import FileReader
from GoogleCalendar import GoogleCalendar


class JarvisApp:
    def __init__(self):
        self.gui = GUI()
        self.assistant = SpeechVoiceRecognition(self.gui)
        self.web_surfing     = WebSurfing(self.gui)
        self.file_management = FileManaging(self.gui)
        self.date_time       = DateTime(self.gui)
        self.file_reader     = FileReader(self.gui)
        self.google_calendar = GoogleCalendar(self.gui)

        self._commands = {
            frozenset({"open website", "open a website", "browse", "web surfing"}):
                self.web_surfing.open_website,
            frozenset({"manage files", "file managing", "file management",
                       "organise files", "organize files"}):
                self.file_management.manage_files,
            frozenset({"date time", "give date time", "give datetime",
                       "what time is it", "current time", "time zone"}):
                self.date_time.get_time_date,
            frozenset({"read file", "read files", "read a file",
                       "file reading", "open file"}):
                self.file_reader.read_file,
            frozenset({"google calendar", "calendar", "schedule event",
                       "add event", "modify schedule"}):
                self.google_calendar.google_calendar,
        }

    # ── Helpers ─────────────────────────────────────────────────────────
    def _dispatch(self, command: str) -> bool:
        for cmd_set, handler in self._commands.items():
            if command in cmd_set:
                handler()
                return True
        return False

    def _print_help(self):
        lines = [
            "──────────────────────────────────────────",
            "  AVAILABLE COMMANDS",
            "──────────────────────────────────────────",
            "  open website      Browse the web",
            "  manage files      Organise files by type or keyword",
            "  read file         Read PDF / Word / Excel / PowerPoint",
            "  date time         World clock for any country",
            "  google calendar   Schedule Google Calendar events",
            "  help              Show this list",
            "  exit              Shut down JARVIS",
            "──────────────────────────────────────────",
        ]
        for line in lines:
            self.gui.write(line, tag="system")

    # ── Main loop ────────────────────────────────────────────────────────
    def run(self):
        self.assistant.speak(
            "Good morning. All systems are online. "
            "How may I assist you today?"
        )

        while True:
            self.assistant.speak("Awaiting your command, sir.")
            command = self.assistant.takevoicecommand().lower().strip()

            if not command:
                continue
            if command == "exit":
                self.assistant.speak(
                    "Shutting down all systems. Stay safe, sir. Goodbye."
                )
                self.gui.destroy()
                break
            if command == "help":
                self._print_help()
                continue
            if not self._dispatch(command):
                self.assistant.speak(
                    f"I did not recognise that command. "
                    "Say 'help' to see what I can do."
                )


if __name__ == "__main__":
    app = JarvisApp()

    # Run the main loop in a background thread so Tkinter keeps the window
    import threading
    t = threading.Thread(target=app.run, daemon=True)
    t.start()

    # Tkinter main loop must stay on the main thread
    app.gui.run()
