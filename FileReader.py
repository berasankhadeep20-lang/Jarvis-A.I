import os
import threading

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

    # ------------------------------------------------------------------
    # File search — runs in a background thread to avoid blocking Tkinter
    # ------------------------------------------------------------------

    def find_file(self, filename: str, directory: str) -> str | None:
        """
        Search for filename. Runs synchronously — call only from a
        non-main thread (see read_file below).
        """
        if directory and len(directory) == 1 and directory.isalpha():
            root_dirs = [f"{directory}:\\"]
        else:
            # Try common drives on Windows; fall back to home dir elsewhere
            candidates = [f"{d}:\\" for d in ("C", "D", "E", "F")]
            root_dirs = [d for d in candidates if os.path.exists(d)]
            if not root_dirs:
                root_dirs = [os.path.expanduser("~")]

        for root_dir in root_dirs:
            try:
                for root, _dirs, files in os.walk(root_dir):
                    if filename in files:
                        return os.path.join(root, filename)
            except (PermissionError, OSError):
                continue
        return None

    # ------------------------------------------------------------------
    # Format readers (all static, all return str)
    # ------------------------------------------------------------------

    @staticmethod
    def read_pdf(file_path: str) -> str:
        text = ""
        try:
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted
        except Exception as e:
            return f"[Error reading PDF: {e}]"
        return text or "[No text could be extracted from this PDF]"

    @staticmethod
    def read_ppt(file_path: str) -> str:
        text = ""
        try:
            prs = Presentation(file_path)
            for i, slide in enumerate(prs.slides, 1):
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
            wb = load_workbook(filename=file_path, data_only=True, read_only=True)
            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                text += f"\n=== Sheet: {sheet_name} ===\n"
                for row in ws.iter_rows(values_only=True):
                    row_str = "\t".join(str(c) if c is not None else "" for c in row)
                    if row_str.strip():
                        text += row_str + "\n"
            wb.close()
        except Exception as e:
            return f"[Error reading Excel: {e}]"
        return text or "[No data found in this spreadsheet]"

    @staticmethod
    def read_word(file_path: str) -> str:
        text = ""
        try:
            doc = Document(file_path)
            for para in doc.paragraphs:
                if para.text.strip():
                    text += para.text + "\n"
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

    # ------------------------------------------------------------------
    # Main entry point
    # ------------------------------------------------------------------

    def read_file(self):
        self.assistant.speak("Enter the file name with extension, for example report dot pdf:")
        file_name = self.assistant.taketextcommand().strip()

        if not file_name:
            self.assistant.speak("No file name entered. Cancelling.")
            return

        self.assistant.speak(
            "Enter the drive letter for faster searching, or press Enter to search all drives:"
        )
        directory = self.assistant.taketextcommand().strip().upper()
        if len(directory) != 1 or not directory.isalpha():
            directory = ""

        self.gui.write(f"Searching for '{file_name}'... Please wait.", tag="system")

        # --- Run the blocking os.walk search in a background thread ---
        result_holder = {"path": None}

        def search_worker():
            result_holder["path"] = self.find_file(file_name, directory)
            # Schedule the rest of the work back on the main thread
            self.gui.window.after(0, lambda: self._on_file_found(file_name, result_holder["path"]))

        thread = threading.Thread(target=search_worker, daemon=True)
        thread.start()
        # Control returns immediately; _on_file_found fires via after() when done

    def _on_file_found(self, file_name: str, file_path: str | None):
        """Called on the main thread once the background search finishes."""
        if not file_path:
            self.assistant.speak(
                f"Could not find '{file_name}'. Check the name and extension and try again."
            )
            return

        self.gui.write(f"Found: {file_path}", tag="system")
        extension = os.path.splitext(file_path)[1].lower()

        readers = {
            ".pdf":  self.read_pdf,
            ".pptx": self.read_ppt,
            ".xlsx": self.read_excel,
            ".docx": self.read_word,
            ".txt":  self.read_txt,
        }

        reader = readers.get(extension)
        if reader:
            self.assistant.speak(f"Reading {extension[1:].upper()} file. Please wait.")
            # Read the file in a background thread too (large files can block)
            def read_worker():
                text = reader(file_path)
                self.gui.window.after(0, lambda: self._on_file_read(text))

            threading.Thread(target=read_worker, daemon=True).start()
        else:
            self.assistant.speak(
                f"Unsupported format '{extension}'. "
                f"Supported: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
            )

    def _on_file_read(self, text: str):
        """Called on the main thread once file contents are ready."""
        self.assistant.speak("Here are the file contents:")
        self.gui.write(text)
