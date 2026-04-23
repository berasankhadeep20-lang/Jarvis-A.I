import os
import shutil

from SpeechVoiceRecog import SpeechVoiceRecognition


class FileManaging:
    def __init__(self, gui):
        self.assistant = SpeechVoiceRecognition(gui)
        self.gui = gui

    def manage_files(self):
        self.assistant.speak(
            "Select management format. Say 1 for by file type, or 2 for by keyword."
        )
        command = self.assistant.taketextcommand().strip()
        while command not in ("1", "2"):
            self.assistant.speak("Invalid choice. Please enter 1 or 2.")
            command = self.assistant.taketextcommand().strip()

        if command == "1":
            self.manage_by_filetype()
        else:
            self.manage_by_keyword()

    def _get_valid_path(self) -> str | None:
        """Prompt user for a valid directory path."""
        self.assistant.speak("Enter the full directory path:")
        path = self.assistant.taketextcommand().strip().strip('"').strip("'")
        if not os.path.isdir(path):
            self.assistant.speak(f"The path '{path}' does not exist or is not a directory.")
            return None
        return path

    def manage_by_filetype(self):
        path = self._get_valid_path()
        if path is None:
            return

        self.gui.write("Organising files by type...", tag="system")
        moved = 0
        skipped = 0

        try:
            files = os.listdir(path)
        except PermissionError:
            self.assistant.speak("Permission denied. Cannot read that directory.")
            return

        for file in files:
            full_file_path = os.path.join(path, file)
            if not os.path.isfile(full_file_path):
                continue  # Skip subdirectories

            ext = os.path.splitext(file)[1]
            # Files with no extension go into a separate folder
            folder_name = ext[1:].lower() if ext else "no_extension"
            destination_dir = os.path.join(path, folder_name)

            # Don't move files that are already inside a type folder
            if os.path.dirname(full_file_path) == destination_dir:
                skipped += 1
                continue

            try:
                os.makedirs(destination_dir, exist_ok=True)
                dest_path = os.path.join(destination_dir, file)
                # Avoid overwriting existing files
                if os.path.exists(dest_path):
                    base, extension = os.path.splitext(file)
                    dest_path = os.path.join(destination_dir, f"{base}_dup{extension}")
                shutil.move(full_file_path, dest_path)
                moved += 1
            except (PermissionError, shutil.Error) as e:
                self.gui.write(f"Could not move '{file}': {e}", tag="system")
                skipped += 1

        self.assistant.speak(
            f"Done! {moved} file(s) organised, {skipped} skipped."
        )

    def manage_by_keyword(self):
        path = self._get_valid_path()
        if path is None:
            return

        self.assistant.speak("Enter the keyword to search for in file names:")
        keyword = self.assistant.taketextcommand().lower().strip()

        if not keyword:
            self.assistant.speak("No keyword entered. Cancelling.")
            return

        keyword_folder = os.path.join(path, keyword)
        try:
            os.makedirs(keyword_folder, exist_ok=True)
        except OSError as e:
            self.assistant.speak(f"Could not create folder: {e}")
            return

        try:
            files = os.listdir(path)
        except PermissionError:
            self.assistant.speak("Permission denied. Cannot read that directory.")
            return

        moved = 0
        for file in files:
            file_path = os.path.join(path, file)
            # Skip the target folder itself and non-files
            if not os.path.isfile(file_path):
                continue
            if keyword in file.lower():
                try:
                    dest = os.path.join(keyword_folder, file)
                    if os.path.exists(dest):
                        base, ext = os.path.splitext(file)
                        dest = os.path.join(keyword_folder, f"{base}_dup{ext}")
                    shutil.move(file_path, dest)
                    moved += 1
                except (PermissionError, shutil.Error) as e:
                    self.gui.write(f"Could not move '{file}': {e}", tag="system")

        if moved:
            self.assistant.speak(f"Done! {moved} file(s) containing '{keyword}' have been organised.")
        else:
            self.assistant.speak(f"No files found containing '{keyword}'.")
