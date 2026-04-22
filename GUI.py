import tkinter as tk


class GUI:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("JARVIS")

        self.text_area = tk.Text(self.window, width=150, height=25, wrap="word", font=("Times New Roman", 14))
        self.text_area.pack(expand=True, fill="both")

        self.frame = tk.Frame(self.window)
        self.frame.pack(fill="x")

        self.entry = tk.Entry(self.frame, font=("Times New Roman", 12))
        self.entry.pack(side="left", fill="x", expand=True)
        self.end = tk.END

        self.window.update()
        x = int((self.window.winfo_screenwidth() - self.window.winfo_width()) / 2)
        y = int((self.window.winfo_screenheight() - self.window.winfo_height()) / 2)
        self.window.geometry(f"{self.window.winfo_width()}x{self.window.winfo_height()}+{x}+{y}")

    def write(self, text: str):
        self.text_area.insert("end", text + "\n")
        self.text_area.see("end")
        self.window.update_idletasks()

    def process_command(self):
        return self.entry.get()

    def run(self):
        self.window.mainloop()
