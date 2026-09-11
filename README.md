# J.A.R.V.I.S — Just A Rather Very Intelligent System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![Modules](https://img.shields.io/badge/Modules-16-00c8ff)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

*A full Iron Man–style AI assistant — voice, face, emotion, smart home, F1, physics, and more.*

</div>

---

## Feature Overview

| Module | What it does | Config needed |
|---|---|---|
| 🧠 **LLM Brain** | Full conversation via Gemini / OpenAI / Ollama | `GEMINI_API_KEY` |
| 🎙 **Neural TTS** | JARVIS voice via ElevenLabs or Coqui | `ELEVENLABS_KEY` |
| 👂 **Wake Word** | "Hey JARVIS" always-on hotword | none (openwakeword) |
| 👤 **Face Recognition** | Greet users by name via webcam | face images in `known_faces/` |
| 😐 **Emotion Detection** | Adapts tone based on your expression | webcam |
| 🔍 **Object Detection** | "What is this?" — YOLOv8 + Gemini Vision | none / `GEMINI_API_KEY` |
| 🏠 **Smart Home** | Lights, AC, fan, locks via Home Assistant | `HA_URL`, `HA_TOKEN` |
| 🎵 **Music Control** | Spotify playback by voice + mood | `SPOTIFY_*` keys |
| 📅 **Smart Calendar** | Natural language scheduling + reminders | Google OAuth |
| 📧 **Email Manager** | Read, summarise, draft Gmail replies | Google OAuth |
| ⚛️ **Physics Solver** | SymPy equations + LaTeX popup render | none |
| 🎤 **Voice Notes** | Record → Whisper transcription → LLM summary | none |
| 📰 **News Briefing** | Weather + BBC news + F1 standings on boot | none |
| 🧬 **Memory Engine** | ChromaDB long-term memory across sessions | none |
| 🏎️ **F1 Dashboard** | Standings, tyre strategy, telemetry charts | none |
| 🌐 **Web / Files** | Browse, file management, file reader | none |

---

## Quick Start

```bash
git clone https://github.com/berasankhadeep20-lang/Jarvis-A.I.git
cd Jarvis-A.I
pip install -r requirements.txt
```

Copy `config.py`, fill in your keys (start with just `GEMINI_API_KEY` — free), then:

```bash
python main.py
```

### Minimum viable setup (3 steps)

1. Get a free Gemini key at `aistudio.google.com` → paste into `config.py`
2. `pip install google-generativeai openwakeword psutil feedparser requests`
3. `python main.py`

That gives you: full AI conversation, wake word, weather, news, F1, and the full HUD.

---

## Configuration (`config.py`)

```python
CFG = {
    "GEMINI_API_KEY":   "YOUR_KEY",   # free at aistudio.google.com
    "ELEVENLABS_KEY":   "YOUR_KEY",   # free tier at elevenlabs.io
    "TTS_BACKEND":      "elevenlabs", # or "pyttsx3" (default, no key)
    "WAKE_WORD_BACKEND":"openwakeword",
    "SPOTIFY_CLIENT_ID":     "...",
    "SPOTIFY_CLIENT_SECRET": "...",
    "HA_URL":   "http://homeassistant.local:8123",
    "HA_TOKEN": "...",
    ...
}
```

---

## Voice Commands

```
Any question              → LLM answers (Gemini/GPT/Ollama)
remember that <x>         → Save to long-term memory
forget <x>                → Delete memory

turn on the lights        → Home Assistant
dim lights to 40 percent
set temperature to 22
lock the door

play <song / artist>      → Spotify
play something for studying
pause / resume / next / previous

schedule meeting tomorrow at 3pm
what's on today
remind me about the lab at 5

check email               → Gmail unread
read email 1
reply to email 1

solve x squared plus 3x equals 0
differentiate x cubed
wavelength 450 nm
speed of light

start recording / record lecture
stop recording            → Whisper transcribes
read my notes

morning briefing          → news + weather + F1
news / headlines
weather

f1 standings
last race results
tyre strategy
compare HAM and VER
fastest lap

what is this              → webcam object scan
open website / manage files / read file
help / exit
```

---

## Project Structure

```
Jarvis-A.I/
├── main.py               Entry point — wires all modules
├── config.py             All API keys and settings (not committed)
├── GUI.py                Iron Man HUD — animated Tkinter canvas
├── SpeechVoiceRecog.py   Voice input + NeuralTTS wrapper
├── NeuralTTS.py          ElevenLabs / Coqui / pyttsx3 voice engine
├── LLMBrain.py           Gemini / OpenAI / Ollama conversation brain
├── WakeWord.py           Always-on hotword (openWakeWord / Porcupine)
├── FaceRecognition.py    Webcam face ID with dlib
├── EmotionDetector.py    DeepFace emotion scan → LLM context
├── ObjectDetector.py     YOLOv8 + Gemini Vision object identification
├── SmartHome.py          Home Assistant REST API control
├── MusicControl.py       Spotify playback by natural language
├── SmartCalendar.py      Google Calendar + dateparser + reminders
├── EmailManager.py       Gmail read / summarise / voice-draft reply
├── PhysicsSolver.py      SymPy solver + matplotlib LaTeX renderer
├── VoiceNotes.py         PyAudio recording + Whisper transcription
├── NewsBriefing.py       BBC RSS + Open-Meteo weather + Ergast F1
├── MemoryEngine.py       ChromaDB vector store + sentence embeddings
├── F1Dashboard.py        FastF1 telemetry + strategy + comparison charts
├── WebSurfing.py         Browser control
├── FileManagement.py     File organiser
├── FileReader.py         PDF/DOCX/PPTX/XLSX reader (threaded)
├── DateTime.py           World timezone lookup (195 countries)
├── GoogleCalendar.py     Basic calendar (legacy — SmartCalendar preferred)
├── known_faces/          Put Name.jpg files here for face recognition
├── jarvis_notes/         Auto-created — voice note transcripts
├── jarvis_memory/        Auto-created — ChromaDB vector store
├── f1_cache/             Auto-created — FastF1 data cache
└── requirements.txt      Full dependency list
```

---

## License

MIT © 2025-2026 Sankhadeep Bera

---

## Changelog

### v3.0.0 — 2026-09-10 *(Current)*

**New Modules (16 total)**
- `LLMBrain` — Gemini 1.5 Flash / GPT-4o / Ollama conversation brain with rolling history
- `NeuralTTS` — ElevenLabs / Coqui / pyttsx3 cascading TTS with pygame playback
- `WakeWord` — openWakeWord + Porcupine always-on hotword, daemon thread, 3s cooldown
- `FaceRecognizer` — dlib face encodings, 2s interval scan, personalised greetings
- `EmotionDetector` — DeepFace every 5s, feeds `EmotionState` into LLM system prompt
- `ObjectDetector` — YOLOv8n offline + Gemini Vision API fallback
- `SmartHome` — Home Assistant REST: lights (dim %), AC (temp), fan, locks, device status
- `MusicControl` — Spotify: play/pause/next/prev/search/mood playlists
- `SmartCalendar` — dateparser NLP scheduling, 15-min reminders daemon, daily briefing
- `EmailManager` — Gmail API: read unread, summarise (LLM), voice-draft reply, send
- `PhysicsSolver` — SymPy: solve/diff/integrate/simplify + matplotlib LaTeX popup
- `VoiceNotes` — PyAudio recording + Whisper local transcription + LLM summary
- `NewsBriefing` — BBC RSS, Open-Meteo weather (no key), Ergast F1 standings
- `MemoryEngine` — ChromaDB + sentence-transformers RAG, auto-saves every exchange
- `F1Dashboard` — FastF1: standings, results, fastest lap, tyre strategy chart, telemetry compare
- `config.py` — central settings file for all keys and paths

**Core updates**
- `SpeechVoiceRecog` now delegates TTS to `NeuralTTS`
- `main.py` fully rewritten — 16-module dispatcher + LLM fallback for unknown commands
- `GUI.py` module panel updated to show all 16 live modules
- `requirements.txt` comprehensive with platform install notes

### v2.0.0 — 2026-04-23

Bug fix release — 10 runtime/logic fixes, Iron Man HUD, threaded file search.

### v1.0.0 — 2025-12-01

Initial release.
