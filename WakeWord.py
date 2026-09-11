"""
WakeWord — Always-on hotword detection for JARVIS.
Runs in a daemon background thread.

Backends:
  openwakeword (open source, no key, runs on CPU)
  porcupine    (Picovoice, needs free key, higher accuracy)

Usage:
    ww = WakeWord(gui, on_detected_callback)
    ww.start()   # starts background thread
    ww.stop()
"""

import threading
import time
import numpy as np
from config import CFG


class WakeWord:
    def __init__(self, gui, on_detected):
        self.gui = gui
        self.on_detected = on_detected
        self._running = False
        self._thread  = None
        self._backend = CFG.get("WAKE_WORD_BACKEND", "openwakeword")

    def start(self):
        self._running = True
        self._thread  = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _run(self):
        if self._backend == "porcupine":
            self._run_porcupine()
        else:
            self._run_openwakeword()

    # ── openWakeWord (fully open source) ──────────────────────────────────
    def _run_openwakeword(self):
        try:
            import pyaudio
            from openwakeword.model import Model

            model_name = CFG.get("WAKE_WORD_MODEL", "hey_jarvis")
            oww = Model(wakeword_models=[model_name], inference_framework="onnx")
            self.gui.write("Wake word: openWakeWord listening for 'Hey JARVIS'...", tag="system")

            FORMAT = pyaudio.paInt16
            CHANNELS = 1
            RATE = 16000
            CHUNK = 1280   # openWakeWord expects 80ms chunks at 16kHz

            pa = pyaudio.PyAudio()
            stream = pa.open(format=FORMAT, channels=CHANNELS, rate=RATE,
                             input=True, frames_per_buffer=CHUNK)

            cooldown = 0   # prevent repeated triggers
            while self._running:
                audio = np.frombuffer(stream.read(CHUNK, exception_on_overflow=False),
                                      dtype=np.int16)
                preds = oww.predict(audio)
                score = preds.get(model_name, 0.0)

                if score > 0.5 and time.time() > cooldown:
                    self.gui.write("◉ WAKE WORD DETECTED", tag="jarvis")
                    cooldown = time.time() + 3.0   # 3-second cooldown
                    threading.Thread(target=self.on_detected, daemon=True).start()

            stream.stop_stream()
            stream.close()
            pa.terminate()

        except ImportError:
            self.gui.write(
                "Wake word: openwakeword not installed. Run: pip install openwakeword",
                tag="system"
            )
        except Exception as e:
            self.gui.write(f"Wake word error: {e}", tag="system")

    # ── Picovoice Porcupine ───────────────────────────────────────────────
    def _run_porcupine(self):
        try:
            import pvporcupine
            import pyaudio
            import struct

            porcupine = pvporcupine.create(
                access_key=CFG.get("PORCUPINE_KEY", ""),
                keywords=["jarvis"],
            )
            self.gui.write("Wake word: Porcupine listening for 'JARVIS'...", tag="system")

            pa = pyaudio.PyAudio()
            stream = pa.open(
                rate=porcupine.sample_rate, channels=1,
                format=pyaudio.paInt16, input=True,
                frames_per_buffer=porcupine.frame_length,
            )

            cooldown = 0
            while self._running:
                pcm = stream.read(porcupine.frame_length, exception_on_overflow=False)
                pcm = struct.unpack_from("h" * porcupine.frame_length, pcm)
                result = porcupine.process(pcm)
                if result >= 0 and time.time() > cooldown:
                    self.gui.write("◉ WAKE WORD DETECTED", tag="jarvis")
                    cooldown = time.time() + 3.0
                    threading.Thread(target=self.on_detected, daemon=True).start()

            stream.stop_stream()
            stream.close()
            pa.terminate()
            porcupine.delete()

        except ImportError:
            self.gui.write(
                "Wake word: pvporcupine not installed. Run: pip install pvporcupine",
                tag="system"
            )
        except Exception as e:
            self.gui.write(f"Wake word error: {e}", tag="system")
