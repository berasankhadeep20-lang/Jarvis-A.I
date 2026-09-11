"""
MusicControl — Spotify playback via natural language.
Requires SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_REDIRECT_URI in config.py.

Commands:
  "play <artist/song>"   "pause music"   "resume"
  "next song"            "previous song" "what's playing"
  "play something energetic / relaxing / for studying"
"""

import threading
from config import CFG

_MOOD_QUERIES = {
    "energetic":  "high energy workout",
    "relaxing":   "chill lo-fi",
    "studying":   "deep focus study",
    "sad":        "sad indie",
    "happy":      "happy pop hits",
    "focus":      "deep work instrumental",
    "sleeping":   "sleep ambient",
    "workout":    "gym motivation",
}


class MusicControl:
    def __init__(self, gui, tts):
        self.gui  = gui
        self.tts  = tts
        self._sp  = None
        self._init()

    def _init(self):
        cid    = CFG.get("SPOTIFY_CLIENT_ID", "")
        secret = CFG.get("SPOTIFY_CLIENT_SECRET", "")
        if not cid or not secret:
            self.gui.write(
                "Music: Spotify keys not configured. "
                "Add SPOTIFY_CLIENT_ID / SECRET to config.py.",
                tag="system"
            )
            return
        try:
            import spotipy
            from spotipy.oauth2 import SpotifyOAuth
            scope = (
                "user-read-playback-state user-modify-playback-state "
                "user-read-currently-playing"
            )
            auth = SpotifyOAuth(
                client_id=cid,
                client_secret=secret,
                redirect_uri=CFG.get("SPOTIFY_REDIRECT_URI", "http://localhost:8888/callback"),
                scope=scope,
                open_browser=True,
                cache_path=".spotify_cache",
            )
            self._sp = spotipy.Spotify(auth_manager=auth)
            self.gui.write("Music: Spotify online.", tag="system")
        except ImportError:
            self.gui.write(
                "Music: spotipy not installed. Run: pip install spotipy",
                tag="system"
            )
        except Exception as e:
            self.gui.write(f"Music: Spotify init error — {e}", tag="system")

    # ── Public ────────────────────────────────────────────────────────────

    def handle_command(self, command: str):
        threading.Thread(
            target=self._worker, args=(command,), daemon=True
        ).start()

    def _worker(self, command: str):
        if not self._sp:
            self.tts.speak("Spotify is not configured, sir.")
            return

        cmd = command.lower()

        if "pause" in cmd or "stop music" in cmd:
            self._pause()
        elif "resume" in cmd or "play music" in cmd and "play" == cmd[:4]:
            self._resume()
        elif "next" in cmd or "skip" in cmd:
            self._next()
        elif "previous" in cmd or "back" in cmd:
            self._previous()
        elif "what" in cmd and "playing" in cmd:
            self._now_playing()
        elif "play" in cmd:
            query = cmd.replace("play", "").strip()
            # Check mood keywords
            for mood, search in _MOOD_QUERIES.items():
                if mood in query:
                    self._play_search(search, playlist=True)
                    return
            self._play_search(query)
        else:
            self.tts.speak("Music command not recognised, sir.")

    # ── Spotify actions ───────────────────────────────────────────────────

    def _pause(self):
        try:
            self._sp.pause_playback()
            self.tts.speak("Music paused, sir.")
        except Exception as e:
            self.gui.write(f"Spotify pause error: {e}", tag="system")

    def _resume(self):
        try:
            self._sp.start_playback()
            self.tts.speak("Resuming playback, sir.")
        except Exception as e:
            self.gui.write(f"Spotify resume error: {e}", tag="system")

    def _next(self):
        try:
            self._sp.next_track()
            self.tts.speak("Next track, sir.")
        except Exception as e:
            self.gui.write(f"Spotify next error: {e}", tag="system")

    def _previous(self):
        try:
            self._sp.previous_track()
            self.tts.speak("Previous track, sir.")
        except Exception as e:
            self.gui.write(f"Spotify previous error: {e}", tag="system")

    def _now_playing(self):
        try:
            current = self._sp.current_playback()
            if current and current.get("item"):
                track  = current["item"]["name"]
                artist = current["item"]["artists"][0]["name"]
                self.tts.speak(f"Currently playing {track} by {artist}, sir.")
                self.gui.write(f"Now playing: {track} — {artist}", tag="system")
            else:
                self.tts.speak("Nothing is currently playing, sir.")
        except Exception as e:
            self.gui.write(f"Spotify now_playing error: {e}", tag="system")

    def _play_search(self, query: str, playlist: bool = False):
        try:
            if not query:
                self.tts.speak("What would you like me to play, sir?")
                return
            if playlist:
                results = self._sp.search(q=query, type="playlist", limit=1)
                items   = results.get("playlists", {}).get("items", [])
                if items:
                    uri = items[0]["uri"]
                    self._sp.start_playback(context_uri=uri)
                    name = items[0]["name"]
                    self.tts.speak(f"Playing playlist: {name}, sir.")
                    return
            # Fall through to track search
            results = self._sp.search(q=query, type="track", limit=1)
            items   = results.get("tracks", {}).get("items", [])
            if items:
                uri    = items[0]["uri"]
                track  = items[0]["name"]
                artist = items[0]["artists"][0]["name"]
                self._sp.start_playback(uris=[uri])
                self.tts.speak(f"Playing {track} by {artist}, sir.")
                self.gui.write(f"Playing: {track} — {artist}", tag="system")
            else:
                self.tts.speak(f"No results found for {query}, sir.")
        except Exception as e:
            self.gui.write(f"Spotify search error: {e}", tag="system")
            self.tts.speak("Spotify search failed, sir.")
