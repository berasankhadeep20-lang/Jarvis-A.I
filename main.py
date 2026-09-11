"""
JARVIS — Main entry point.
Wires all modules together. Run: python main.py
"""

import threading
from GUI              import GUI
from SpeechVoiceRecog import SpeechVoiceRecognition
from NeuralTTS        import NeuralTTS
from LLMBrain         import LLMBrain
from WakeWord         import WakeWord
from FaceRecognition  import FaceRecognizer
from EmotionDetector  import EmotionDetector, EmotionState
from ObjectDetector   import ObjectDetector
from SmartHome        import SmartHome
from MusicControl     import MusicControl
from SmartCalendar    import SmartCalendar
from EmailManager     import EmailManager
from PhysicsSolver    import PhysicsSolver
from VoiceNotes       import VoiceNotes
from NewsBriefing     import NewsBriefing
from MemoryEngine     import MemoryEngine
from F1Dashboard      import F1Dashboard
from WebSurfing       import WebSurfing
from FileManagement   import FileManaging
from FileReader       import FileReader
from DateTime         import DateTime
from config           import CFG


class JarvisApp:
    def __init__(self):
        # ── Core ──────────────────────────────────────────────────────────
        self.gui       = GUI()
        self.tts       = NeuralTTS(self.gui)
        self.assistant = SpeechVoiceRecognition(self.gui)
        self.brain     = LLMBrain(self.gui)
        self.memory    = MemoryEngine(self.gui)

        # ── Awareness ─────────────────────────────────────────────────────
        self.face      = FaceRecognizer(self.gui, self._on_face_recognized)
        self.emotion   = EmotionDetector(self.gui)
        self.wake_word = WakeWord(self.gui, self._on_wake_word)

        # ── Feature modules ───────────────────────────────────────────────
        self.objects   = ObjectDetector(self.gui, self.tts)
        self.smart_home= SmartHome(self.gui, self.tts)
        self.music     = MusicControl(self.gui, self.tts)
        self.calendar  = SmartCalendar(self.gui, self.tts)
        self.email     = EmailManager(self.gui, self.tts, self.brain)
        self.physics   = PhysicsSolver(self.gui, self.tts, self.brain)
        self.notes     = VoiceNotes(self.gui, self.tts, self.brain)
        self.news      = NewsBriefing(self.gui, self.tts, self.brain)
        self.f1        = F1Dashboard(self.gui, self.tts)

        # ── Legacy modules (kept, enhanced by LLM fallback) ───────────────
        self.web       = WebSurfing(self.gui)
        self.files     = FileManaging(self.gui)
        self.reader    = FileReader(self.gui)
        self.dt        = DateTime(self.gui)

        # ── State ─────────────────────────────────────────────────────────
        self._listening       = False   # True when mic is active
        self._last_email_idx  = 1
        self._recording_notes = False

    # ── Startup ───────────────────────────────────────────────────────────

    def start(self):
        """Start all background services, then speak the morning briefing."""
        # Background daemons
        self.face.start()
        self.emotion.start()
        self.wake_word.start()
        self.calendar.start_reminders()

        # Morning briefing in its own thread so GUI doesn't freeze
        threading.Thread(target=self._morning_start, daemon=True).start()

    def _morning_start(self):
        import time
        time.sleep(2.5)   # let boot animation finish
        self.news.morning_briefing()
        daily = self.calendar.daily_briefing()
        self.tts.speak(daily)
        self.tts.speak(
            "All systems are online, sir. "
            "Say 'Hey JARVIS' or type a command below."
        )

    # ── Wake word callback ────────────────────────────────────────────────

    def _on_wake_word(self):
        """Called by WakeWord daemon when hotword is detected."""
        self.tts.speak("Yes, sir?")
        command = self.assistant.takevoicecommand()
        if command:
            self._handle(command)

    # ── Face recognition callback ─────────────────────────────────────────

    def _on_face_recognized(self, name: str):
        if name == "Unknown":
            self.tts.speak("Unknown individual detected, sir.")
        else:
            self.tts.speak(
                f"Welcome back, {name}. Good to see you."
            )
        self.memory.save(
            f"Saw {name} at the terminal.",
            metadata={"type": "face_event"}
        )

    # ── Main command loop ─────────────────────────────────────────────────

    def run(self):
        while True:
            self.tts.speak("Awaiting your command, sir.")
            command = self.assistant.takevoicecommand().strip()
            if not command:
                continue
            self._handle(command)

    def _handle(self, command: str):
        cmd = command.lower().strip()

        # ── Exit ──────────────────────────────────────────────────────────
        if cmd in ("exit", "shutdown", "shut down", "goodbye", "bye"):
            self.tts.speak(
                "Shutting down all systems. Stay safe, sir. Goodbye."
            )
            self.gui.destroy()
            return

        # ── Help ──────────────────────────────────────────────────────────
        if cmd == "help":
            self._print_help()
            return

        # ── Memory: explicit save ──────────────────────────────────────────
        if "remember that" in cmd or "remember this" in cmd or "note that" in cmd:
            fact = cmd.replace("remember that","").replace("remember this","").replace("note that","").strip()
            self.memory.remember_fact(fact)
            self.tts.speak(f"Noted, sir. I'll remember: {fact}")
            return

        if "forget" in cmd:
            query = cmd.replace("forget", "").strip()
            self.memory.forget(query)
            self.tts.speak(f"Memory cleared for: {query}, sir.")
            return

        # ── Object detection ──────────────────────────────────────────────
        if any(k in cmd for k in ("what is this", "identify", "scan object",
                                   "what do you see", "analyse room")):
            self.objects.scan()
            return

        # ── Smart home ────────────────────────────────────────────────────
        if any(k in cmd for k in ("light", "lamp", "fan", "switch",
                                   "temperature", "ac", "air con",
                                   "lock", "unlock", "door", "device status")):
            self.smart_home.handle_command(cmd)
            return

        # ── Music ─────────────────────────────────────────────────────────
        if any(k in cmd for k in ("play ", "pause music", "resume music",
                                   "stop music", "next song", "next track",
                                   "previous song", "skip", "what's playing",
                                   "now playing")):
            self.music.handle_command(cmd)
            return

        # ── Calendar ──────────────────────────────────────────────────────
        if any(k in cmd for k in ("schedule", "add event", "book", "set meeting",
                                   "remind me", "what's on today",
                                   "my schedule", "any meetings")):
            if any(k in cmd for k in ("what", "any", "today", "tomorrow")):
                daily = self.calendar.daily_briefing()
                self.tts.speak(daily)
            else:
                self.calendar.schedule_natural(cmd)
            return

        # ── Email ─────────────────────────────────────────────────────────
        if any(k in cmd for k in ("check email", "read email", "unread",
                                   "any mail", "inbox")):
            if "read email" in cmd:
                import re
                nums = re.findall(r"\d+", cmd)
                idx  = int(nums[0]) if nums else 1
                self.email.read_email(idx)
            elif "reply" in cmd:
                import re
                nums = re.findall(r"\d+", cmd)
                idx  = int(nums[0]) if nums else 1
                self.email.reply_to_email(idx)
            else:
                self.email.check_emails()
            return

        # ── Physics / math ────────────────────────────────────────────────
        if any(k in cmd for k in ("solve", "calculate", "differentiate",
                                   "integrate", "simplify", "wavelength",
                                   "frequency", "energy of", "speed of light",
                                   "planck", "boltzmann", "what is the formula")):
            self.physics.handle_command(cmd)
            return

        # ── Voice notes ───────────────────────────────────────────────────
        if any(k in cmd for k in ("take a note", "start recording",
                                   "record lecture", "record this")):
            self.notes.start_recording()
            return
        if any(k in cmd for k in ("stop recording", "stop note", "end recording")):
            self.notes.stop_recording()
            return
        if any(k in cmd for k in ("read my notes", "my notes", "last note")):
            self.notes.read_notes()
            return

        # ── News / briefing ───────────────────────────────────────────────
        if any(k in cmd for k in ("morning briefing", "daily briefing",
                                   "news briefing", "what's new")):
            self.news.morning_briefing()
            return
        if any(k in cmd for k in ("news", "headlines", "what happened")):
            self.news.get_news()
            return
        if "weather" in cmd:
            self.news.get_weather()
            return

        # ── F1 ────────────────────────────────────────────────────────────
        if any(k in cmd for k in ("f1", "formula 1", "formula one",
                                   "race result", "championship",
                                   "fastest lap", "tyre strategy",
                                   "compare driver", "lap analysis",
                                   "race schedule", "next race",
                                   "grand prix")):
            self.f1.handle_command(cmd)
            return

        # ── Legacy modules ────────────────────────────────────────────────
        if any(k in cmd for k in ("open website", "open a website",
                                   "browse", "web surfing")):
            self.web.open_website()
            return
        if any(k in cmd for k in ("manage files", "file management",
                                   "organise files", "organize files")):
            self.files.manage_files()
            return
        if any(k in cmd for k in ("read file", "read a file", "file reading")):
            self.reader.read_file()
            return
        if any(k in cmd for k in ("date time", "give date time",
                                   "what time", "time zone")):
            self.dt.get_time_date()
            return
        if any(k in cmd for k in ("google calendar", "schedule event")):
            self.calendar.schedule_natural(cmd)
            return

        # ── LLM fallback — handles EVERYTHING else ────────────────────────
        self._llm_respond(cmd)

    def _llm_respond(self, user_text: str):
        """Send to LLM brain with memory context injected."""
        # Retrieve relevant memories and prepend to query
        mem_ctx = self.memory.build_context(user_text)
        prompt  = mem_ctx + user_text if mem_ctx else user_text

        # Add emotion context if detected
        emotion = EmotionState.get()
        if emotion not in ("neutral", ""):
            prompt = f"[User appears {emotion}] " + prompt

        reply = self.brain.chat(prompt)
        self.tts.speak(reply)
        self.gui.write(reply, tag="jarvis")

        # Auto-save exchange to long-term memory
        self.memory.save_conversation(user_text, reply)

    # ── Help ──────────────────────────────────────────────────────────────

    def _print_help(self):
        lines = [
            "══════════════════════════════════════════════════",
            "  J.A.R.V.I.S  COMMAND REFERENCE",
            "══════════════════════════════════════════════════",
            "  AI / General",
            "    Any question        → LLM brain answers",
            "    remember that <x>   → Save a fact to memory",
            "    forget <x>          → Delete memory",
            "  Smart Home",
            "    turn on/off lights  → Home Assistant",
            "    dim lights to 40%   → Brightness control",
            "    set temperature 22  → AC control",
            "    lock the door       → Smart lock",
            "  Music",
            "    play <song/artist>  → Spotify",
            "    play something energetic / for studying",
            "    pause / resume / next / previous",
            "    what's playing",
            "  Calendar",
            "    schedule <event> at <time>",
            "    what's on today / tomorrow",
            "  Email",
            "    check email         → Read unread Gmail",
            "    read email 1        → Full message",
            "    reply to email 1    → LLM-drafted reply",
            "  Physics & Maths",
            "    solve x^2 + 3x = 0",
            "    differentiate / integrate <expr>",
            "    speed of light / planck constant",
            "    wavelength 450 nm",
            "  Voice Notes",
            "    start recording / record lecture",
            "    stop recording      → Whisper transcription",
            "    read my notes",
            "  F1 Analytics",
            "    f1 standings        → Championship table",
            "    last race results   → Full podium",
            "    fastest lap         → Best lap info",
            "    tyre strategy       → Strategy chart",
            "    compare HAM and VER → Telemetry comparison",
            "  News & Briefing",
            "    morning briefing    → News + weather + F1",
            "    news / headlines",
            "    weather",
            "  Vision",
            "    what is this / scan object → Webcam scan",
            "  Legacy",
            "    open website / manage files",
            "    read file / date time",
            "  System",
            "    help                → This list",
            "    exit / shutdown     → Quit JARVIS",
            "══════════════════════════════════════════════════",
        ]
        for line in lines:
            self.gui.write(line, tag="system")
        self.tts.speak("Command list displayed on screen, sir.")


if __name__ == "__main__":
    app = JarvisApp()
    app.start()

    # Run command loop in background — Tkinter mainloop must own main thread
    t = threading.Thread(target=app.run, daemon=True)
    t.start()

    app.gui.run()
