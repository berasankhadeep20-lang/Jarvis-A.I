import tkinter as tk


class GUI:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("JARVIS - AI Assistant")
        self.window.configure(bg="#1a1a2e")

        # Text area with scrollbar
        self.text_frame = tk.Frame(self.window, bg="#1a1a2e")
        self.text_frame.pack(expand=True, fill="both", padx=10, pady=(10, 0))

        self.scrollbar = tk.Scrollbar(self.text_frame)
        self.scrollbar.pack(side="right", fill="y")

        self.text_area = tk.Text(
            self.text_frame,
            width=120,
            height=25,
            wrap="word",
            font=("Consolas", 12),
            bg="#16213e",
            fg="#e0e0e0",
            insertbackground="white",
            yscrollcommand=self.scrollbar.set,
            state="disabled",
        )
        self.text_area.pack(expand=True, fill="both")
        self.scrollbar.config(command=self.text_area.yview)

        # Color tags
        self.text_area.tag_config("jarvis", foreground="#00d4ff")
        self.text_area.tag_config("user", foreground="#90ee90")
        self.text_area.tag_config("system", foreground="#ffa500")

        # Input frame
        self.frame = tk.Frame(self.window, bg="#1a1a2e")
        self.frame.pack(fill="x", padx=10, pady=10)

        self.entry = tk.Entry(
            self.frame,
            font=("Consolas", 12),
            bg="#0f3460",
            fg="white",
            insertbackground="white",
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=5)

        self.send_btn = tk.Button(
            self.frame,
            text="Send",
            font=("Consolas", 11, "bold"),
            bg="#00d4ff",
            fg="#1a1a2e",
            relief="flat",
            padx=10,
            command=self._trigger_send,
        )
        self.send_btn.pack(side="left", padx=(5, 0))

        self.end = tk.END

        # Center window
        self.window.update()
        screen_w = self.window.winfo_screenwidth()
        screen_h = self.window.winfo_screenheight()
        win_w = self.window.winfo_width()
        win_h = self.window.winfo_height()
        x = (screen_w - win_w) // 2
        y = (screen_h - win_h) // 2
        self.window.geometry(f"{win_w}x{win_h}+{x}+{y}")

    def _trigger_send(self):
        """Simulate pressing Enter so SpeechVoiceRecognition picks it up."""
        self.entry.event_generate("<Return>")

    def write(self, text: str, tag: str = ""):
        self.text_area.configure(state="normal")
        if tag:
            self.text_area.insert("end", text + "\n", tag)
        else:
            self.text_area.insert("end", text + "\n")
        self.text_area.see("end")
        self.text_area.configure(state="disabled")
        self.window.update()

    def process_command(self) -> str:
        return self.entry.get()

    def run(self):
        self.window.mainloop()
