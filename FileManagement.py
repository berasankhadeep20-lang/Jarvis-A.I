import os
import shutil

from SpeechVoiceRecog import SpeechVoiceRecognition


class FileManaging:
    def __init__(self, gui):
        self.assistant = SpeechVoiceRecognition(gui)
        self.gui = gui

    def manage_files(self):
        self.assistant.speak("Select management format:\n1: By file type\n2: By keyword\nEnter your command (1 or 2): ")
        command = self.assistant.taketextcommand()
        while command not in ("1", "2"):
            self.assistant.speak("Please enter 1 or 2")
            self.assistant.speak("Enter your command: ")
            command = self.assistant.taketextcommand()

        if command == "1":
            self.manage_by_filetype()
        else:
            self.manage_by_keyword()

    def manage_by_filetype(self):
        self.assistant.speak("Enter the path")
        path = self.assistant.taketextcommand()
        files = os.listdir(path)
        self.gui.write("Managing files...")

        for file in files:
            full_file_path = os.path.join(path, file)
            if not os.path.isfile(full_file_path):
                continue

            extension = os.path.splitext(file)[1][1:] or "no_extension"
            destination_dir = os.path.join(path, extension)
            os.makedirs(destination_dir, exist_ok=True)
            shutil.move(full_file_path, os.path.join(destination_dir, file))

        self.assistant.speak("Files have been organized.")

    def manage_by_keyword(self):
        self.assistant.speak("Enter the path")
        path = self.assistant.taketextcommand()
        self.assistant.speak("Enter the keyword or group of words")
        keyword = self.assistant.taketextcommand().lower().strip()

        keyword_folder = os.path.join(path, keyword)
        os.makedirs(keyword_folder, exist_ok=True)

        files = os.listdir(path)
        for file in files:
            file_path = os.path.join(path, file)
            if file_path != keyword_folder and os.path.isfile(file_path) and keyword in file.lower():
                shutil.move(file_path, os.path.join(keyword_folder, file))

        self.assistant.speak(f"Files containing '{keyword}' have been organized")
