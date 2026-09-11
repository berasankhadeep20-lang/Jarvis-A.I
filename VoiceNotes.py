"""
VoiceNotes — Record, transcribe, and summarise with OpenAI Whisper.
Whisper runs 100% locally — no API key needed.

Commands:
  "take a note"       "start recording"   "stop recording"
  "transcribe"        "read my notes"     "summarise notes"
  "record lecture"
"""

import os
import threading
import time
import wave
from datetime import datetime
from config import CFG

NOTES_DIR = "./jarvis_notes"


class VoiceNotes:
    def __init__(self, gui, tts, brain=None):
        self.gui        = gui
        self.tts        = tts
        self.brain      = brain
        self._recording = False
        self._frames    = []
        self._thread    = None
        os.makedirs(NOTES_DIR, exist_ok=True)

    # ── Recording ─────────────────────────────────────────────────────────

    def start_recording(self):
        if self._recording:
            self.tts.speak("Already recording, sir.")
            return
        self._recording = True
        self._frames    = []
        self._thread    = threading.Thread(target=self._record_worker, daemon=True)
        self._thread.start()
        self.tts.speak("Recording started, sir. Say 'stop recording' when done.")
        self.gui.write("● Recording...", tag="system")

    def stop_recording(self):
        if not self._recording:
            self.tts.speak("Not currently recording, sir.")
            return
        self._recording = False
        self.tts.speak("Recording stopped. Transcribing now, sir.")
        self.gui.write("■ Recording stopped. Transcribing...", tag="system")

    def _record_worker(self):
        try:
            import pyaudio
            CHUNK   = 1024
            FORMAT  = pyaudio.paInt16
            CHANNELS= 1
            RATE    = 16000

            pa     = pyaudio.PyAudio()
            stream = pa.open(format=FORMAT, channels=CHANNELS,
                             rate=RATE, input=True,
                             frames_per_buffer=CHUNK)

            while self._recording:
                data = stream.read(CHUNK, exception_on_overflow=False)
                self._frames.append(data)

            stream.stop_stream()
            stream.close()
            pa.terminate()

            if self._frames:
                self._save_and_transcribe()

        except ImportError:
            self.tts.speak("PyAudio not installed. Run: pip install pyaudio")
        except Exception as e:
            self.gui.write(f"Recording error: {e}", tag="system")

    def _save_and_transcribe(self):
        try:
            import pyaudio
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            wav_path  = os.path.join(NOTES_DIR, f"note_{timestamp}.wav")
            txt_path  = os.path.join(NOTES_DIR, f"note_{timestamp}.txt")

            with wave.open(wav_path, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(pyaudio.PyAudio().get_sample_size(pyaudio.paInt16))
                wf.setframerate(16000)
                wf.writeframes(b"".join(self._frames))

            # Transcribe with Whisper
            try:
                import whisper
                model  = whisper.load_model("base")
                result = model.transcribe(wav_path)
                text   = result["text"].strip()
            except ImportError:
                self.tts.speak(
                    "Whisper not installed. Run: pip install openai-whisper. "
                    "Audio saved, sir."
                )
                return

            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(text)

            self.gui.write(f"Transcript:\n{text}", tag="jarvis")
            self.tts.speak("Transcription complete, sir.")

            if self.brain and len(text.split()) > 30:
                summary = self.brain.chat(
                    f"Summarise these notes in 3 bullet points (spoken, "
                    f"no symbols): {text[:1500]}"
                )
                self.tts.speak(f"Summary: {summary}")
                self.gui.write(f"Summary:\n{summary}", tag="jarvis")

        except Exception as e:
            self.gui.write(f"Transcription error: {e}", tag="system")
            self.tts.speak("Transcription failed, sir.")

    # ── Read / list notes ─────────────────────────────────────────────────

    def read_notes(self):
        threading.Thread(target=self._read_worker, daemon=True).start()

    def _read_worker(self):
        txt_files = sorted(
            [f for f in os.listdir(NOTES_DIR) if f.endswith(".txt")],
            reverse=True,
        )
        if not txt_files:
            self.tts.speak("No saved notes found, sir.")
            return

        latest = txt_files[0]
        path   = os.path.join(NOTES_DIR, latest)
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()

        date_str = latest.replace("note_", "").replace(".txt", "")
        self.tts.speak(f"Latest note from {date_str}: {text[:300]}")
        self.gui.write(f"Note ({date_str}):\n{text}", tag="jarvis")

    def list_notes(self) -> list:
        return sorted(
            [f for f in os.listdir(NOTES_DIR) if f.endswith(".txt")],
            reverse=True,
        )
