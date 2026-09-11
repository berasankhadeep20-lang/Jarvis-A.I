"""
LLMBrain — Conversational AI core for JARVIS.

Priority: Gemini (free 1M tokens/month) → OpenAI → Ollama (local, offline).
Whichever key is set in config.py is used. Falls back down the chain.

Usage:
    brain = LLMBrain(gui)
    reply = brain.chat("What is the speed of light?")
"""

import threading
from datetime import datetime
from config import CFG


class LLMBrain:
    SYSTEM_PROMPT = """You are J.A.R.V.I.S (Just A Rather Very Intelligent System), 
Tony Stark's AI assistant — built by Sankhadeep Bera (Ronnie), a Physics student 
at IISER Kolkata. You are highly intelligent, precise, slightly witty, and always 
address the user as 'sir' or 'Ronnie'. You assist with physics problems, F1 analytics, 
coding, scheduling, general knowledge, and smart home control. Keep responses concise 
and spoken-friendly (no markdown, no bullet symbols) unless the user asks for detail. 
Current time: {time}. User location: Kolkata, India."""

    def __init__(self, gui):
        self.gui = gui
        self._history = []          # rolling conversation history
        self._lock = threading.Lock()
        self._client = None
        self._backend = None
        self._init_backend()

    # ── Backend init ──────────────────────────────────────────────────────

    def _init_backend(self):
        if CFG.get("GEMINI_API_KEY"):
            try:
                import google.generativeai as genai
                genai.configure(api_key=CFG["GEMINI_API_KEY"])
                self._gemini_model = genai.GenerativeModel(
                    model_name="gemini-1.5-flash",
                    system_instruction=self._system_now(),
                )
                self._backend = "gemini"
                self.gui.write("LLM: Gemini 1.5 Flash online.", tag="system")
                return
            except Exception as e:
                self.gui.write(f"LLM: Gemini failed ({e}), trying next.", tag="system")

        if CFG.get("OPENAI_API_KEY"):
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=CFG["OPENAI_API_KEY"])
                self._backend = "openai"
                self.gui.write("LLM: OpenAI GPT-4o online.", tag="system")
                return
            except Exception as e:
                self.gui.write(f"LLM: OpenAI failed ({e}), trying Ollama.", tag="system")

        try:
            import ollama
            ollama.list()                    # ping — raises if daemon not running
            self._ollama_model = CFG.get("OLLAMA_MODEL", "llama3")
            self._backend = "ollama"
            self.gui.write(f"LLM: Ollama ({self._ollama_model}) online.", tag="system")
            return
        except Exception:
            pass

        self._backend = "none"
        self.gui.write("LLM: No backend configured. Add key to config.py.", tag="system")

    def _system_now(self) -> str:
        return self.SYSTEM_PROMPT.format(time=datetime.now().strftime("%A %d %B %Y, %H:%M"))

    # ── Public API ────────────────────────────────────────────────────────

    def chat(self, user_text: str) -> str:
        """Send a message and return JARVIS's reply (blocking)."""
        if self._backend == "none":
            return "LLM backend not configured, sir. Please add an API key to config.py."

        with self._lock:
            self._history.append({"role": "user", "content": user_text})
            # Keep rolling window of last 20 turns to stay within context limits
            if len(self._history) > 20:
                self._history = self._history[-20:]

            try:
                reply = self._call_backend()
            except Exception as e:
                reply = f"I encountered an error, sir: {e}"

            self._history.append({"role": "assistant", "content": reply})
            return reply

    def clear_history(self):
        with self._lock:
            self._history.clear()

    # ── Backend calls ─────────────────────────────────────────────────────

    def _call_backend(self) -> str:
        if self._backend == "gemini":
            return self._call_gemini()
        if self._backend == "openai":
            return self._call_openai()
        if self._backend == "ollama":
            return self._call_ollama()
        return "No backend available."

    def _call_gemini(self) -> str:
        import google.generativeai as genai
        # Rebuild chat with current history
        chat = self._gemini_model.start_chat(
            history=[
                {"role": m["role"] if m["role"] != "assistant" else "model",
                 "parts": [m["content"]]}
                for m in self._history[:-1]   # exclude the last user msg (sent below)
            ]
        )
        resp = chat.send_message(self._history[-1]["content"])
        return resp.text.strip()

    def _call_openai(self) -> str:
        msgs = [{"role": "system", "content": self._system_now()}] + self._history
        resp = self._client.chat.completions.create(
            model="gpt-4o-mini",
            messages=msgs,
            max_tokens=512,
            temperature=0.7,
        )
        return resp.choices[0].message.content.strip()

    def _call_ollama(self) -> str:
        import ollama
        msgs = [{"role": "system", "content": self._system_now()}] + self._history
        resp = ollama.chat(model=self._ollama_model, messages=msgs)
        return resp["message"]["content"].strip()
