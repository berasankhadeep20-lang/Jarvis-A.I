import os

import PyPDF2
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation

from SpeechVoiceRecog import SpeechVoiceRecognition

SUPPORTED_EXTENSIONS = {".pdf", ".pptx", ".xlsx", ".docx", ".txt"}


class FileReader:
    def __init__(self, gui):
        self.assistant = SpeechVoiceRecognition(gui)
        self.gui = gui

    def find_file(self, filename: str, directory: str) -> str | None:
        """Search for filename across one or multiple drives."""
        if directory:
            directories = [f"{directory}:\\"]
        else:
            # Try common drives; silently skip ones that don't exist
            directories = [d + ":\\" for d in ("C", "D", "E", "F") if os.path.exists(d + ":\\")]

        if not directories:
            # Fallback for Linux/macOS or containerised environments
            directories = [os.path.expanduser("~")]

        for root_dir in directories:
            try:
                for root, _dirs, files in os.walk(root_dir):
                    if filename in files:
                        return os.path.join(root, filename)
            except (PermissionError, OSError):
                continue  # Skip inaccessible directories
        return None

    @staticmethod
    def read_pdf(file_path: str) -> str:
        text = ""
        try:
            with open(file_path, "rb") as file:
                reader = PyPDF2.PdfReader(file)
                for page in reader.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted
        except (PyPDF2.errors.PdfReadError, OSError) as e:
            return f"[Error reading PDF: {e}]"
        return text or "[No text could be extracted from this PDF]"

    @staticmethod
    def read_ppt(file_path: str) -> str:
        text = ""
        try:
            presentation = Presentation(file_path)
            for i, slide in enumerate(presentation.slides, 1):
                text += f"\n--- Slide {i} ---\n"
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        text += shape.text.strip() + "\n"
        except Exception as e:
            return f"[Error reading PowerPoint: {e}]"
        return text or "[No text found in this presentation]"

    @staticmethod
    def read_excel(file_path: str) -> str:
        text = ""
        try:
            workbook = load_workbook(filename=file_path, data_only=True)
            for sheet_name in workbook.sheetnames:
                worksheet = workbook[sheet_name]
                text += f"\n=== Sheet: {sheet_name} ===\n"
                for row in worksheet.iter_rows(values_only=True):
                    row_str = "\t".join(str(cell) if cell is not None else "" for cell in row)
                    if row_str.strip():  # Skip blank rows
                        text += row_str + "\n"
        except Exception as e:
            return f"[Error reading Excel file: {e}]"
        return text or "[No data found in this spreadsheet]"

    @staticmethod
    def read_word(file_path: str) -> str:
        text = ""
        try:
            document = Document(file_path)
            for paragraph in document.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
        except Exception as e:
            return f"[Error reading Word document: {e}]"
        return text or "[No text found in this document]"

    @staticmethod
    def read_txt(file_path: str) -> str:
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                return f.read()
        except OSError as e:
            return f"[Error reading text file: {e}]"

    def read_file(self):
        self.assistant.speak("Enter the file name including extension, for example: report.pdf")
        file_name = self.assistant.taketextcommand().strip()

        if not file_name:
            self.assistant.speak("No file name entered. Cancelling.")
            return

        self.assistant.speak(
            "Enter the drive letter for faster searching, or press Enter to search all drives."
        )
        directory = self.assistant.taketextcommand().strip().upper()
        # Accept single letter, ignore everything else
        if len(directory) != 1 or not directory.isalpha():
            directory = ""

        self.gui.write(f"Searching for '{file_name}'... This may take a moment.", tag="system")
        file_path = self.find_file(file_name, directory)

        if not file_path:
            self.assistant.speak(
                f"Sorry, I could not locate '{file_name}'. "
                "Make sure the file name and extension are correct."
            )
            return

        self.gui.write(f"Found: {file_path}", tag="system")
        extension = os.path.splitext(file_path)[1].lower()

        readers = {
            ".pdf": self.read_pdf,
            ".pptx": self.read_ppt,
            ".xlsx": self.read_excel,
            ".docx": self.read_word,
            ".txt": self.read_txt,
        }

        reader = readers.get(extension)
        if reader:
            self.assistant.speak(f"Reading {extension[1:].upper()} file. Please wait.")
            text = reader(file_path)
            self.assistant.speak("Here are the file contents:")
            self.gui.write(text)
        else:
            self.assistant.speak(
                f"Unsupported file format '{extension}'. "
                f"Supported formats: {', '.join(SUPPORTED_EXTENSIONS)}"
            )
