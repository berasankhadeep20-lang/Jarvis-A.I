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

    def takevoicecommand(self) -> str:
        r = srcog.Recognizer()

        try:
            with srcog.Microphone() as source:
                self.gui.write("Listening...")
                r.pause_threshold = 1
                audio = r.listen(source, timeout=3, phrase_time_limit=6)

            self.gui.write("Processing...")
            q = r.recognize_google(audio, language="en-in")
            self.gui.write("User: " + str(q))
            self.gui.write("")
            return q
        except Exception:
            self.speak("Sorry, couldn't get that through microphone. Please type your command.")
            return self.taketextcommand()

    def taketextcommand(self) -> str:
        user_input_var = tk.StringVar()

        def process_input(_event):
            user_input_var.set(self.gui.entry.get())
            self.gui.write("User: " + self.gui.entry.get())
            self.gui.write("")
            self.gui.entry.delete(0, self.gui.end)

        self.gui.entry.bind("<Return>", process_input)
        self.gui.entry.wait_variable(user_input_var)
        return user_input_var.get()
