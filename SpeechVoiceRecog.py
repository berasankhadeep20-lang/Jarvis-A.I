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
        self.engine.setProperty("rate", 175)

    def speak(self, audio: str):
        self.engine.say(audio)
        self.gui.write("JARVIS: " + str(audio), tag="jarvis")
        self.engine.runAndWait()

    def takevoicecommand(self) -> str:
        """
        Capture a voice command.
        Falls back to typed input on any failure.
        IMPORTANT: adjust_for_ambient_noise() is intentionally removed —
        it blocks the thread for its full duration before listening starts,
        causing the 'an error occurred' symptom on slow systems/mics.
        A fixed energy_threshold is used instead.
        """
        r = srcog.Recognizer()
        r.pause_threshold = 1
        r.energy_threshold = 300  # sensible default; tweak if mic is very quiet/loud

        try:
            with srcog.Microphone() as source:
                self.gui.write("Listening...", tag="system")
                audio = r.listen(source, timeout=5, phrase_time_limit=8)

            self.gui.write("Processing...", tag="system")
            query = r.recognize_google(audio, language="en-in")
            self.gui.write("User: " + str(query), tag="user")
            self.gui.write("")
            return query.lower().strip()

        except srcog.WaitTimeoutError:
            self.gui.write("No speech detected — type your command below.", tag="system")
        except srcog.UnknownValueError:
            self.gui.write("Couldn't understand — type your command below.", tag="system")
        except srcog.RequestError as e:
            self.gui.write(f"Speech service error ({e}) — type below.", tag="system")
        except OSError:
            self.gui.write("No microphone detected — type your command below.", tag="system")
        except Exception as e:
            self.gui.write(f"Voice error: {e} — type below.", tag="system")

        return self.taketextcommand()

    def taketextcommand(self) -> str:
        """Block until the user submits text via the GUI entry box."""
        user_input_var = tk.StringVar()

        def process_input(_event=None):
            text = self.gui.entry.get().strip()
            if text:
                user_input_var.set(text)
                self.gui.write("User: " + text, tag="user")
                self.gui.write("")
                self.gui.entry.delete(0, self.gui.end)

        self.gui.entry.bind("<Return>", process_input)
        self.gui.entry.wait_variable(user_input_var)
        return user_input_var.get().lower().strip()
