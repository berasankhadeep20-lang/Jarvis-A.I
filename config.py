"""
config.py — All API keys and settings for JARVIS.
Copy this file, fill in your keys, and DO NOT commit it to GitHub (.gitignore covers it).

HOW TO GET KEYS:
  GEMINI_API_KEY  : https://aistudio.google.com/app/apikey  (free, 1M tokens/month)
  OPENAI_API_KEY  : https://platform.openai.com/api-keys
  ELEVENLABS_KEY  : https://elevenlabs.io  (free 10k chars/month — has JARVIS voice clone)
  SPOTIFY_*       : https://developer.spotify.com/dashboard
  HA_URL / HA_TOKEN: your local Home Assistant instance
  OLLAMA_MODEL    : run `ollama pull llama3` first (fully offline, no key needed)
"""

CFG = {
    # ── LLM Backend (first non-empty key wins) ──────────────────────────
    "GEMINI_API_KEY":   "",          # Recommended: free, fast
    "OPENAI_API_KEY":   "",          # Alternative
    "OLLAMA_MODEL":     "llama3",    # Local fallback — no key needed

    # ── Voice ────────────────────────────────────────────────────────────
    "ELEVENLABS_KEY":   "",          # Neural TTS — free tier available
    "ELEVENLABS_VOICE": "JARVIS",    # Voice name or ID from your ElevenLabs account
    "TTS_BACKEND":      "pyttsx3",   # "elevenlabs" | "coqui" | "pyttsx3"

    # ── Wake Word ────────────────────────────────────────────────────────
    "WAKE_WORD_BACKEND":"openwakeword",  # "openwakeword" (free) | "porcupine" (needs key)
    "PORCUPINE_KEY":    "",              # Only needed if using porcupine
    "WAKE_WORD_MODEL":  "hey_jarvis",    # openwakeword model name

    # ── Spotify ──────────────────────────────────────────────────────────
    "SPOTIFY_CLIENT_ID":     "",
    "SPOTIFY_CLIENT_SECRET": "",
    "SPOTIFY_REDIRECT_URI":  "http://localhost:8888/callback",

    # ── Home Assistant ───────────────────────────────────────────────────
    "HA_URL":   "http://homeassistant.local:8123",
    "HA_TOKEN": "",          # Long-lived access token from HA profile page

    # ── News & Weather ───────────────────────────────────────────────────
    "NEWS_RSS":   "http://feeds.bbci.co.uk/news/rss.xml",
    "WEATHER_LAT": "22.5726",    # Kolkata
    "WEATHER_LON": "88.3639",

    # ── F1 ───────────────────────────────────────────────────────────────
    "F1_CACHE_DIR": "./f1_cache",    # FastF1 local cache path

    # ── Memory (ChromaDB) ────────────────────────────────────────────────
    "MEMORY_DIR": "./jarvis_memory",

    # ── User ─────────────────────────────────────────────────────────────
    "USER_NAME":  "Ronnie",
    "USER_FACES_DIR": "./known_faces",  # Folder of labelled face images
}
