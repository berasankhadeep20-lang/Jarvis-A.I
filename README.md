# JARVIS: A Voice-Controlled AI Assistant

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

*A modular, voice-powered desktop AI assistant built with Python and Tkinter.*

</div>

---

## ✨ Features

| Module | What it does |
|---|---|
| 🌐 **Web Surfing** | Opens websites, performs searches on 12+ platforms, composes Gmail / WhatsApp messages |
| 📂 **File Management** | Organises files by type or keyword; handles duplicates and permission errors gracefully |
| 📖 **File Reader** | Extracts text from PDF, DOCX, PPTX, XLSX, and TXT files |
| 🗓️ **Google Calendar** | Schedules events (with custom duration) via OAuth2; handles expired tokens automatically |
| 🌍 **Date & Time** | Fetches current date and time for 195+ countries with fuzzy-match suggestions |
| 🗣️ **Voice & Text** | Accepts commands via microphone or typed text — auto-falls back to text on mic failure |
| 🖥️ **Dark-theme GUI** | Clean Tkinter UI with colour-coded output (JARVIS = cyan, User = green, System = orange) |

---

## 🔧 Setup and Installation

### 1. Prerequisites

- Python **3.10+**
- `pip`
- A working microphone (optional — text input fallback is built in)

### 2. Clone the Repository

```bash
git clone https://github.com/berasankhadeep20-lang/Jarvis-A.I.git
cd Jarvis-A.I
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

> **PyAudio note:**
> - **Windows:** `pip install pipwin && pipwin install pyaudio`
> - **Ubuntu/Debian:** `sudo apt install portaudio19-dev && pip install pyaudio`
> - **macOS:** `brew install portaudio && pip install pyaudio`

### 4. Google Calendar API Setup (Optional)

Only required if you want to use the `google calendar` command.

1. Go to [Google Cloud Console](https://console.cloud.google.com/) and create a project.
2. Enable the **Google Calendar API**.
3. Create credentials: **OAuth client ID → Desktop app**.
4. Download the `credentials.json` file and place it in the project root.
5. On first run, a browser window opens for authorisation. A `token.json` is created automatically.

> `credentials.json` and `token.json` are in `.gitignore` and will **never** be committed.

---

## 🚀 Running JARVIS

```bash
python main.py
```

The GUI opens and JARVIS greets you. Type `help` to see all commands.

---

## 💬 Commands

| Say / Type | What happens |
|---|---|
| `open website` | Web surfing module |
| `manage files` | File organiser |
| `read file` | File reader |
| `date time` | World clock |
| `google calendar` | Calendar scheduler |
| `help` | Lists all commands on screen |
| `exit` | Quits JARVIS |

Voice recognition falls back to typed input automatically if your microphone is unavailable.

---

## 📁 Project Structure

```
Jarvis-A.I/
├── main.py                # Entry point
├── GUI.py                 # Tkinter dark-theme GUI
├── SpeechVoiceRecog.py    # TTS + speech recognition (with text fallback)
├── WebSurfing.py          # Open & search websites
├── FileManagement.py      # Organise files by type or keyword
├── FileReader.py          # Read PDF / DOCX / PPTX / XLSX / TXT
├── GoogleCalendar.py      # Google Calendar API integration
├── DateTime.py            # World timezone lookup (195+ countries)
├── requirements.txt       # Python dependencies
├── .gitignore             # Excludes credentials, cache, venvs
├── credentials.json       # ← YOU add this (Google API, not committed)
└── token.json             # ← Auto-generated on first Calendar use
```

---

## 🤝 Contributing

1. Fork the repository.
2. Create a branch: `git checkout -b feature/YourFeature`
3. Commit your changes: `git commit -m 'Add YourFeature'`
4. Push: `git push origin feature/YourFeature`
5. Open a Pull Request.

---

## 📜 License

This project is licensed under the **MIT License** — see [`LICENSE`](LICENSE) for details.

---

## 📋 Changelog

### v2.0.0 — 2026-04-23 *(Current)*

**Bug Fixes**

- **`FileReader.py`** — Fixed runtime crash when `find_file()` returned `None`; `os.path.splitext()` was called on `None`, raising `TypeError`. Added a guard and a proper "file not found" message.
- **`WebSurfing.py`** — Fixed incorrect Wikipedia URL. Was generating `https://www.en.wikipedia.org/` (invalid); now correctly produces `https://en.wikipedia.org/`.
- **`GoogleCalendar.py`** — Fixed timezone mismatch bug: events were created with `timeZone: America/Los_Angeles` even though start/end times were localised to `Asia/Kolkata`. Both now consistently use IST.
- **`FileManagement.py`** — Fixed logical error in `while/else` pattern. The `else` branch on a `while` loop runs when the condition becomes `False`, not after `break`; restructured to a clean `if/else` dispatch.
- **`FileManagement.py`** — Fixed path construction using string concatenation (`path + "/" + file`) which breaks on Windows. Replaced with `os.path.join()` throughout.
- **`SpeechVoiceRecog.py`** — Fixed infinite recursion: `takevoicecommand()` called itself on `UnknownValueError`, causing a stack overflow in noisy or silent environments. Now falls back to `taketextcommand()` on any recognition failure.
- **`GUI.py`** — Removed broken `bruh` flag and non-functional `lambda: not self.bruh` key binding. Entry `<Return>` binding is now handled properly inside `SpeechVoiceRecognition.taketextcommand()`.
- **`DateTime.py`** — Fixed import statement (`from SpeechVoiceRecog import SpeechVoiceRecognition` was missing in the uploaded `Date_Time` variant). Also fixed `africa/moroni` timezone string (was `africa/comoro`, invalid).
- **`main.py`** — Fixed import name collision: module-level instance was named `datetime`, shadowing the stdlib `datetime` module imported elsewhere. Renamed to `date_time`.
- **`GoogleCalendar.py`** — `get_event_details()` compared a timezone-aware datetime against a naive `datetime.now()`, raising `TypeError`. Past-event check now uses `datetime.now(_IST)`.

**Improvements**

- **GUI** redesigned with a dark theme (`#1a1a2e` / `#16213e`), colour-coded output (JARVIS = cyan, User = green, System = orange), a **Send** button, and a scrollbar.
- **`text_area`** is now read-only (`state="disabled"`) so users cannot accidentally edit history.
- **`SpeechVoiceRecognition`** adds `adjust_for_ambient_noise()` before every listen call for better accuracy; catches `WaitTimeoutError`, `UnknownValueError`, `RequestError`, and `OSError` (no mic) separately with targeted messages.
- **`FileManagement`** handles duplicate destination filenames (appends `_dup`) and reports moved/skipped counts.
- **`FileReader`** supports `.txt` files; skips blank rows in Excel; adds per-format error handling so a corrupt file doesn't crash the assistant.
- **`DateTime`** expanded to **195 countries** (added Syria, Taiwan, UK, UAE, USA aliases, etc.) with fuzzy-match suggestions when a country isn't found.
- **`GoogleCalendar`** now prompts for **event duration** (default 1 hour) and shows the event link in the GUI.
- **`WebSurfing`** prompt messages are clearer; TLD input auto-prepends `.` if user forgets it.
- **`main.py`** refactored to use a dict-based command dispatcher; added `help` command that prints all available commands; `exit` properly destroys the window.
- **`requirements.txt`** now includes minimum version pins and platform-specific PyAudio install instructions.

---

### v1.0.0 — 2025-12-01 *(Initial Release)*

- Initial public release with voice/text I/O, web surfing, file management, file reading, Google Calendar integration, and world time lookup.
- Modular architecture with separate classes per feature.
- Tkinter-based GUI.
