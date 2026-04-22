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

    def find_file(self, filename, directory):
        if directory:
            directories = [f"{directory}:\\"]
        else:
            directories = ("C:\\", "D:\\", "E:\\")

        for root_dir in directories:
            for root, _dirs, files in os.walk(root_dir):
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

    def read_file(self):
        self.assistant.speak("Enter the file's name (along with extension): ")
        file_name = self.assistant.taketextcommand().strip()
        self.assistant.speak("Enter the drive where the file is stored (for faster searching, optional):")
        directory = self.assistant.taketextcommand().strip().upper()

        self.gui.write(f"Locating file {file_name}. This may take a while...")
        file_path = self.find_file(file_name, directory)
        if not file_path:
            self.assistant.speak("Sorry, I could not locate that file.")
            return

        extension = os.path.splitext(file_path)[1].lower()
        if extension == ".pdf":
            text = self.read_pdf(file_path)
        elif extension == ".pptx":
            text = self.read_ppt(file_path)
        elif extension == ".xlsx":
            text = self.read_excel(file_path)
        elif extension == ".docx":
            text = self.read_word(file_path)
        else:
            text = None

        if text:
            self.assistant.speak("Here are the file contents")
            self.gui.write(text)
        else:
            self.assistant.speak(f"Sorry, file format '{extension}' is unsupported")
