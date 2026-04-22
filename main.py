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
        self.datetime = DateTime(self.gui)
        self.file_reader = FileReader(self.gui)
        self.google_calendar = GoogleCalendar(self.gui)

        self.web_surfing_commands = {"open website", "open a website"}
        self.file_management_commands = {"manage files", "file managing", "file management"}
        self.datetime_commands = {
            "give date time",
            "give date time of a country",
            "give date time of countries",
            "date time",
            "give datetime",
        }
        self.file_reader_commands = {"read files", "read file", "read a file", "file reading"}
        self.google_calendar_commands = {
            "google calendar",
            "modify google calendar",
            "modify schedule",
            "calendar",
        }

    def run(self):
        self.assistant.speak("Hello! I am JARVIS, your AI Assistant. How can I help you today?")
        while True:
            self.assistant.speak(
                "Enter your command: open website, manage files, give date time, read file, google calendar, or exit"
            )
            command = self.assistant.takevoicecommand().strip().lower()

            if command == "exit":
                self.assistant.speak("Goodbye!")
                break
            if command in self.web_surfing_commands:
                self.web_surfing.open_website()
            elif command in self.file_management_commands:
                self.file_management.manage_files()
            elif command in self.datetime_commands:
                self.datetime.get_time_date()
            elif command in self.file_reader_commands:
                self.file_reader.read_file()
            elif command in self.google_calendar_commands:
                self.google_calendar.google_calendar()
            else:
                self.assistant.speak("I didn't understand that. Please try again.")


if __name__ == "__main__":
    app = JarvisApp()
    app.run()
