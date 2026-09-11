"""
NeuralTTS — Drop-in replacement for pyttsx3 with neural voice.

Priority: ElevenLabs → Coqui TTS → pyttsx3 fallback.
Set TTS_BACKEND in config.py to choose.
"""

import io
import os
import threading
import tempfile
from config import CFG


class NeuralTTS:
    def __init__(self, gui):
        self.gui = gui
        self._backend = CFG.get("TTS_BACKEND", "pyttsx3")
        self._lock = threading.Lock()
        self._engine = None
        self._init()

    def _init(self):
        if self._backend == "elevenlabs" and CFG.get("ELEVENLABS_KEY"):
            try:
                from elevenlabs.client import ElevenLabs
                self._el_client = ElevenLabs(api_key=CFG["ELEVENLABS_KEY"])
                self._el_voice  = CFG.get("ELEVENLABS_VOICE", "JARVIS")
                self.gui.write("TTS: ElevenLabs neural voice online.", tag="system")
                return
            except Exception as e:
                self.gui.write(f"TTS: ElevenLabs failed ({e}), falling back.", tag="system")
                self._backend = "pyttsx3"

        if self._backend == "coqui":
            try:
                from TTS.api import TTS as CoquiTTS
                self._coqui = CoquiTTS(model_name="tts_models/en/ljspeech/tacotron2-DDC",
                                        progress_bar=False, gpu=False)
                self.gui.write("TTS: Coqui neural TTS online.", tag="system")
                return
            except Exception as e:
                self.gui.write(f"TTS: Coqui failed ({e}), falling back.", tag="system")
                self._backend = "pyttsx3"

        # pyttsx3 fallback
        import pyttsx3
        self._engine = pyttsx3.init()
        voices = self._engine.getProperty("voices")
        if len(voices) > 1:
            self._engine.setProperty("voice", voices[1].id)
        self._engine.setProperty("rate", 175)
        self.gui.write("TTS: pyttsx3 voice engine online.", tag="system")

    def speak(self, text: str):
        """Speak text. Thread-safe."""
        with self._lock:
            if self._backend == "elevenlabs":
                self._speak_elevenlabs(text)
            elif self._backend == "coqui":
                self._speak_coqui(text)
            else:
                self._speak_pyttsx3(text)

    def _speak_elevenlabs(self, text: str):
        try:
            import pygame
            audio = self._el_client.generate(
                text=text,
                voice=self._el_voice,
                model="eleven_turbo_v2",
            )
            audio_bytes = b"".join(audio)
            pygame.mixer.init()
            sound = pygame.mixer.Sound(io.BytesIO(audio_bytes))
            sound.play()
            # Block until done
            while pygame.mixer.get_busy():
                pygame.time.wait(100)
        except Exception as e:
            self.gui.write(f"TTS error: {e} — falling back.", tag="system")
            self._speak_pyttsx3(text)

    def _speak_coqui(self, text: str):
        try:
            import pygame
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                tmp = f.name
            self._coqui.tts_to_file(text=text, file_path=tmp)
            pygame.mixer.init()
            pygame.mixer.music.load(tmp)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.wait(100)
            os.unlink(tmp)
        except Exception as e:
            self.gui.write(f"TTS error: {e} — falling back.", tag="system")
            self._speak_pyttsx3(text)

    def _speak_pyttsx3(self, text: str):
        if self._engine:
            self._engine.say(text)
            self._engine.runAndWait()
