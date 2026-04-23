import tkinter as tk

import pyttsx3
import speech_recognition as srcog


class SpeechVoiceRecognition:
    def __init__(self, gui):
        self.gui = gui

        self.engine = pyttsx3.init()
        self.voices = self.engine.getProperty("voices")
        # Use second voice (female) if available, otherwise keep default
        if len(self.voices) > 1:
            self.engine.setProperty("voice", self.voices[1].id)
        self.engine.setProperty("rate", 175)

    def speak(self, audio: str):
        """Output text via TTS and display in GUI."""
        self.engine.say(audio)
        self.gui.write("JARVIS: " + str(audio), tag="jarvis")
        self.engine.runAndWait()

    def takevoicecommand(self) -> str:
        """
        Try to capture a voice command.
        Falls back to text input on any failure (timeout, no mic, etc.)
        Uses a single retry — avoids infinite recursion on repeated mic errors.
        """
        r = srcog.Recognizer()
        try:
            with srcog.Microphone() as source:
                self.gui.write("Listening...", tag="system")
                r.adjust_for_ambient_noise(source, duration=0.5)
                r.pause_threshold = 1
                audio = r.listen(source, timeout=5, phrase_time_limit=8)

            self.gui.write("Processing...", tag="system")
            query = r.recognize_google(audio, language="en-in")
            self.gui.write("User: " + str(query), tag="user")
            self.gui.write("")
            return query.lower().strip()

        except srcog.WaitTimeoutError:
            self.speak("No speech detected. Please type your command.")
        except srcog.UnknownValueError:
            self.speak("Couldn't understand. Please type your command.")
        except srcog.RequestError:
            self.speak("Speech service unavailable. Please type your command.")
        except OSError:
            # No microphone found
            self.speak("No microphone found. Please type your command.")
        except Exception:
            self.speak("An error occurred. Please type your command.")

        return self.taketextcommand()

    def taketextcommand(self) -> str:
        """Wait for text input from the GUI entry box (blocking via tk.StringVar)."""
        user_input_var = tk.StringVar()

        def process_input(_event=None):
            text = self.gui.entry.get().strip()
            if text:  # Only process non-empty input
                user_input_var.set(text)
                self.gui.write("User: " + text, tag="user")
                self.gui.write("")
                self.gui.entry.delete(0, self.gui.end)

        self.gui.entry.bind("<Return>", process_input)
        self.gui.entry.wait_variable(user_input_var)
        return user_input_var.get().lower().strip()
