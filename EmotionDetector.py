"""
EmotionDetector — Webcam emotion analysis via DeepFace.
Runs in a daemon background thread; updates a shared EmotionState.
The LLM system prompt reads from EmotionState to adapt JARVIS tone.
"""

import threading
import time


class EmotionState:
    """Shared singleton — readable from LLMBrain system prompt."""
    emotion   = "neutral"
    score     = 0.0
    _lock     = threading.Lock()

    @classmethod
    def update(cls, emotion: str, score: float):
        with cls._lock:
            cls.emotion = emotion
            cls.score   = score

    @classmethod
    def get(cls) -> str:
        with cls._lock:
            return cls.emotion


class EmotionDetector:
    def __init__(self, gui):
        self.gui      = gui
        self._running = False
        self._thread  = None

    def start(self):
        self._running = True
        self._thread  = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _run(self):
        try:
            import cv2
            from deepface import DeepFace

            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                self.gui.write("Emotion: No webcam found.", tag="system")
                return

            self.gui.write("Emotion detection: active.", tag="system")

            while self._running:
                ret, frame = cap.read()
                if not ret:
                    time.sleep(0.5)
                    continue

                try:
                    result = DeepFace.analyze(
                        frame,
                        actions=["emotion"],
                        enforce_detection=False,
                        silent=True,
                    )
                    if result:
                        dominant = result[0]["dominant_emotion"]
                        score    = result[0]["emotion"].get(dominant, 0.0)
                        EmotionState.update(dominant, score)
                        self.gui.write(
                            f"Emotion scan: {dominant} ({score:.0f}%)",
                            tag="system"
                        )
                except Exception:
                    pass

                # Analyse every 5 seconds — DeepFace is heavy
                time.sleep(5.0)

            cap.release()

        except ImportError:
            self.gui.write(
                "Emotion: deepface not installed. Run: pip install deepface",
                tag="system"
            )
        except Exception as e:
            self.gui.write(f"Emotion detector error: {e}", tag="system")
