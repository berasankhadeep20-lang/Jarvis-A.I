import tkinter as tk

import pyttsx3
import speech_recognition as srcog


class SpeechVoiceRecognition:
    def __init__(self, gui):
        self.gui = gui
        self.engine = pyttsx3.init()
        self.voices = self.engine.getProperty("voices")
        if len(self.voices) > 1:
            self.engine.setProperty("voice", self.voices[1].id)

    def speak(self, audio):
        self.engine.say(audio)
        self.gui.write("JARVIS: " + str(audio))
        self.engine.runAndWait()

    def _listen_once(self):
        recognizer = srcog.Recognizer()
        recognizer.dynamic_energy_threshold = True

        with srcog.Microphone() as source:
            self.gui.write("Listening...")
            recognizer.adjust_for_ambient_noise(source, duration=0.8)
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=10)

        self.gui.write("Processing...")

        try:
            return recognizer.recognize_google(audio, language="en-US")
        except srcog.RequestError:
            try:
                return recognizer.recognize_sphinx(audio)
            except Exception:
                raise

    def takevoicecommand(self) -> str:
        for attempt in range(2):
            try:
                query = self._listen_once().strip()
                if query:
                    self.gui.write("User: " + query)
                    self.gui.write("")
                    return query
            except srcog.UnknownValueError:
                self.gui.write(f"Could not understand speech (attempt {attempt + 1}/2).")
            except srcog.WaitTimeoutError:
                self.gui.write(f"No speech detected in time (attempt {attempt + 1}/2).")
            except Exception as exc:
                self.gui.write(f"Microphone recognition issue: {exc}")

        self.speak("Sorry, couldn't capture a clear voice command. Please type your command.")
        return self.taketextcommand()

    def taketextcommand(self) -> str:
        user_input_var = tk.StringVar()

        def process_input(_event):
            user_input = self.gui.entry.get().strip()
            if not user_input:
                return
            user_input_var.set(user_input)
            self.gui.write("User: " + user_input)
            self.gui.write("")
            self.gui.entry.delete(0, self.gui.end)

        self.gui.entry.bind("<Return>", process_input)
        self.gui.entry.focus_set()
        self.gui.entry.wait_variable(user_input_var)
        return user_input_var.get()
