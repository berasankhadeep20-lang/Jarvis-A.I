"""
ObjectDetector — "JARVIS, what is this?" via webcam + YOLOv8 or Vision LLM.

Commands handled by main.py:
  "what is this" | "identify object" | "scan object" | "what do you see"

If GEMINI_API_KEY is set, sends frame to Gemini Vision for richer description.
Otherwise uses YOLOv8 nano (runs fully offline).
"""

import base64
import io
import threading
from config import CFG


class ObjectDetector:
    def __init__(self, gui, tts):
        self.gui = gui
        self.tts = tts
        self._yolo = None

    def _load_yolo(self):
        if self._yolo is None:
            try:
                from ultralytics import YOLO
                self._yolo = YOLO("yolov8n.pt")   # auto-downloads on first run
            except ImportError:
                self.gui.write(
                    "ObjectDetector: ultralytics not installed. "
                    "Run: pip install ultralytics",
                    tag="system"
                )
        return self._yolo

    def scan(self):
        """Capture a webcam frame and identify objects. Non-blocking wrapper."""
        threading.Thread(target=self._scan_worker, daemon=True).start()

    def _scan_worker(self):
        try:
            import cv2
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                self.tts.speak("No webcam available for scanning, sir.")
                return

            self.tts.speak("Scanning environment, sir. Please hold still.")
            ret, frame = cap.read()
            cap.release()
            if not ret:
                self.tts.speak("Could not capture frame, sir.")
                return

            if CFG.get("GEMINI_API_KEY"):
                self._identify_gemini(frame)
            else:
                self._identify_yolo(frame)

        except Exception as e:
            self.gui.write(f"Object scan error: {e}", tag="system")
            self.tts.speak("Object scan failed, sir.")

    def _identify_yolo(self, frame):
        yolo = self._load_yolo()
        if yolo is None:
            self.tts.speak("YOLOv8 not available, sir.")
            return

        results = yolo(frame, verbose=False)
        names   = []
        for r in results:
            for cls_id in r.boxes.cls.tolist():
                label = yolo.names[int(cls_id)]
                if label not in names:
                    names.append(label)

        if names:
            items = ", ".join(names)
            self.gui.write(f"Objects detected: {items}", tag="system")
            self.tts.speak(f"I can see: {items}, sir.")
        else:
            self.tts.speak("No objects clearly identifiable, sir.")

    def _identify_gemini(self, frame):
        try:
            import cv2
            import google.generativeai as genai

            _, buf = cv2.imencode(".jpg", frame)
            b64    = base64.b64encode(buf.tobytes()).decode()

            genai.configure(api_key=CFG["GEMINI_API_KEY"])
            model  = genai.GenerativeModel("gemini-1.5-flash")
            prompt = (
                "You are JARVIS. In one concise sentence, describe the main objects "
                "or scene visible in this image as if reporting to Tony Stark."
            )
            resp   = model.generate_content([
                prompt,
                {"mime_type": "image/jpeg", "data": b64},
            ])
            reply  = resp.text.strip()
            self.gui.write(f"Vision: {reply}", tag="system")
            self.tts.speak(reply)
        except Exception as e:
            self.gui.write(f"Gemini vision error: {e}", tag="system")
            self._identify_yolo(frame)
