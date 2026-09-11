"""
FaceRecognition — Webcam-based face identification.
Runs in a daemon background thread, fires a callback on recognition.
Known faces: put labelled JPG/PNG files in CFG["USER_FACES_DIR"].
  e.g.  known_faces/Ronnie.jpg
"""

import os
import threading
import time
import numpy as np
from config import CFG


class FaceRecognizer:
    def __init__(self, gui, on_recognized):
        self.gui = gui
        self.on_recognized = on_recognized   # callback(name: str)
        self._running = False
        self._thread  = None
        self._known_encodings = []
        self._known_names     = []

    def start(self):
        self._load_known_faces()
        if not self._known_encodings:
            self.gui.write(
                f"Face: No known faces found in '{CFG['USER_FACES_DIR']}'. "
                "Add labelled images (Name.jpg) to that folder.",
                tag="system"
            )
        self._running = True
        self._thread  = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def _load_known_faces(self):
        try:
            import face_recognition
            faces_dir = CFG.get("USER_FACES_DIR", "./known_faces")
            os.makedirs(faces_dir, exist_ok=True)
            for fname in os.listdir(faces_dir):
                if not fname.lower().endswith((".jpg", ".jpeg", ".png")):
                    continue
                path = os.path.join(faces_dir, fname)
                img  = face_recognition.load_image_file(path)
                encs = face_recognition.face_encodings(img)
                if encs:
                    self._known_encodings.append(encs[0])
                    self._known_names.append(os.path.splitext(fname)[0])
            self.gui.write(
                f"Face: Loaded {len(self._known_names)} known face(s): "
                f"{', '.join(self._known_names)}",
                tag="system"
            )
        except ImportError:
            self.gui.write(
                "Face: face_recognition not installed. "
                "Run: pip install face_recognition (needs cmake + dlib).",
                tag="system"
            )
        except Exception as e:
            self.gui.write(f"Face: Load error — {e}", tag="system")

    def _run(self):
        try:
            import cv2
            import face_recognition

            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                self.gui.write("Face: No webcam found.", tag="system")
                return

            self.gui.write("Face recognition: webcam active.", tag="system")
            greeted   = set()
            last_scan = 0

            while self._running:
                ret, frame = cap.read()
                if not ret:
                    time.sleep(0.1)
                    continue

                # Only process every 2 seconds to save CPU
                if time.time() - last_scan < 2.0:
                    time.sleep(0.05)
                    continue
                last_scan = time.time()

                # Downscale for speed
                small  = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
                rgb    = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
                locs   = face_recognition.face_locations(rgb)
                encs   = face_recognition.face_encodings(rgb, locs)

                for enc in encs:
                    if not self._known_encodings:
                        break
                    dists  = face_recognition.face_distance(self._known_encodings, enc)
                    best   = int(np.argmin(dists))
                    if dists[best] < 0.55:
                        name = self._known_names[best]
                        if name not in greeted:
                            greeted.add(name)
                            threading.Thread(
                                target=self.on_recognized,
                                args=(name,), daemon=True
                            ).start()
                    else:
                        if "Unknown" not in greeted:
                            greeted.add("Unknown")
                            threading.Thread(
                                target=self.on_recognized,
                                args=("Unknown",), daemon=True
                            ).start()

            cap.release()

        except ImportError:
            self.gui.write(
                "Face: cv2 or face_recognition not installed. "
                "Run: pip install opencv-python face_recognition",
                tag="system"
            )
        except Exception as e:
            self.gui.write(f"Face recognition error: {e}", tag="system")
