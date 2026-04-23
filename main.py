"""
JARVIS — AI Assistant entry point.
Run with: python main.py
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
        self.web_surfing = WebSurfing(self.gui)
        self.file_management = FileManaging(self.gui)
        self.date_time = DateTime(self.gui)      # NOTE: named date_time, NOT datetime (avoids stdlib collision)
        self.file_reader = FileReader(self.gui)
        self.google_calendar = GoogleCalendar(self.gui)

        # Command sets — all lowercase
        self._commands = {
            frozenset({"open website", "open a website", "browse", "web surfing"}): self.web_surfing.open_website,
            frozenset({"manage files", "file managing", "file management", "organise files", "organize files"}): self.file_management.manage_files,
            frozenset({"date time", "give date time", "give datetime", "what time is it", "current time", "time zone"}): self.date_time.get_time_date,
            frozenset({"read file", "read files", "read a file", "file reading", "open file"}): self.file_reader.read_file,
            frozenset({"google calendar", "calendar", "schedule event", "add event", "modify schedule"}): self.google_calendar.google_calendar,
        }

    def _dispatch(self, command: str) -> bool:
        """Return True if command matched and handler was called."""
        for command_set, handler in self._commands.items():
            if command in command_set:
                handler()
                return True
        return False

    def _print_help(self):
        help_text = (
            "Available commands:\n"
            "  open website      — Browse the web\n"
            "  manage files      — Organise files by type or keyword\n"
            "  read file         — Read PDF, Word, Excel, or PowerPoint files\n"
            "  date time         — Get current date and time for any country\n"
            "  google calendar   — Schedule events in Google Calendar\n"
            "  help              — Show this help\n"
            "  exit              — Quit JARVIS"
        )
        self.gui.write(help_text, tag="system")
        self.assistant.speak("Commands are displayed on screen.")

    def run(self):
        self.assistant.speak(
            "Hello! I am JARVIS, your AI Assistant. How can I help you today? "
            "Type 'help' to see available commands."
        )

        while True:
            self.assistant.speak("Waiting for your command:")
            command = self.assistant.takevoicecommand().lower().strip()

            if not command:
                continue

            if command == "exit":
                self.assistant.speak("Goodbye! Have a great day!")
                break

            if command == "help":
                self._print_help()
                continue

            if not self._dispatch(command):
                self.assistant.speak(
                    f"Sorry, I didn't understand '{command}'. "
                    "Say 'help' to see a list of commands."
                )

        self.gui.window.destroy()


if __name__ == "__main__":
    app = JarvisApp()
    app.run()
    app.gui.run()
