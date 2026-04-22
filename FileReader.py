import os

import PyPDF2
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation

from SpeechVoiceRecog import SpeechVoiceRecognition


class FileReader:
    def __init__(self, gui):
        self.assistant = SpeechVoiceRecognition(gui)
        self.gui = gui

    def find_file(self, filename, base_directory):
        if not base_directory:
            return None

        for root, _dirs, files in os.walk(base_directory):
            if filename in files:
                return os.path.join(root, filename)
        return None

    @staticmethod
    def read_pdf(file_path):
        text = ""
        with open(file_path, "rb") as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() or ""
        return text

    @staticmethod
    def read_ppt(file_path):
        text = ""
        presentation = Presentation(file_path)
        for slide in presentation.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + "\n"
        return text

    @staticmethod
    def read_excel(file_path):
        text = ""
        workbook = load_workbook(filename=file_path)
        for sheet in workbook.sheetnames:
            worksheet = workbook[sheet]
            text += f"Sheet: {sheet}\n"
            for row in worksheet.iter_rows(values_only=True):
                text += "\t".join([str(cell) if cell is not None else "" for cell in row]) + "\n"
        return text

    @staticmethod
    def read_word(file_path):
        text = ""
        document = Document(file_path)
        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"
        return text

    def _resolve_file_path(self):
        self.assistant.speak("Enter full file path, or press Enter to search by filename")
        direct_path = self.assistant.taketextcommand().strip().strip('"')
        if direct_path:
            return direct_path if os.path.isfile(direct_path) else None

        self.assistant.speak("Enter the file name with extension")
        file_name = self.assistant.taketextcommand().strip()
        self.assistant.speak("Enter a folder path to search in (required)")
        search_folder = self.assistant.taketextcommand().strip().strip('"')

        if not os.path.isdir(search_folder):
            self.assistant.speak("That folder does not exist.")
            return None

        self.gui.write(f"Searching for {file_name} in {search_folder} ...")
        self.gui.window.update_idletasks()
        return self.find_file(file_name, search_folder)

    def read_file(self):
        file_path = self._resolve_file_path()
        if not file_path:
            self.assistant.speak("Sorry, I could not locate that file.")
            return

        extension = os.path.splitext(file_path)[1].lower()
        try:
            if extension == ".pdf":
                text = self.read_pdf(file_path)
            elif extension == ".pptx":
                text = self.read_ppt(file_path)
            elif extension == ".xlsx":
                text = self.read_excel(file_path)
            elif extension == ".docx":
                text = self.read_word(file_path)
            else:
                self.assistant.speak(f"Sorry, file format '{extension}' is unsupported")
                return
        except Exception as exc:
            self.assistant.speak(f"I could not read this file: {exc}")
            return

        if text.strip():
            self.assistant.speak("Here are the file contents")
            self.gui.write(text)
        else:
            self.assistant.speak("The file was read, but no extractable text was found.")
