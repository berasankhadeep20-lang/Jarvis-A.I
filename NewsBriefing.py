"""
NewsBriefing — Morning briefing: news + weather + F1 standings.
All free APIs — no keys required.
  - BBC News RSS feed
  - Open-Meteo (free weather, no key)
  - Ergast F1 API (free, no key)
"""

import threading
import time
from datetime import datetime
from config import CFG


class NewsBriefing:
    def __init__(self, gui, tts, brain=None):
        self.gui   = gui
        self.tts   = tts
        self.brain = brain

    # ── Public ────────────────────────────────────────────────────────────

    def morning_briefing(self):
        """Speak a full morning briefing. Runs in background."""
        threading.Thread(target=self._briefing_worker, daemon=True).start()

    def get_weather(self):
        threading.Thread(target=self._weather_worker, daemon=True).start()

    def get_news(self):
        threading.Thread(target=self._news_worker, daemon=True).start()

    def get_f1(self):
        threading.Thread(target=self._f1_worker, daemon=True).start()

    # ── Briefing orchestrator ─────────────────────────────────────────────

    def _briefing_worker(self):
        now     = datetime.now()
        hour    = now.hour
        greeting = (
            "Good morning" if hour < 12 else
            "Good afternoon" if hour < 17 else
            "Good evening"
        )
        name    = CFG.get("USER_NAME", "sir")
        weekday = now.strftime("%A")
        date    = now.strftime("%d %B %Y")

        self.tts.speak(
            f"{greeting}, {name}. Today is {weekday}, {date}."
        )
        time.sleep(0.5)

        # Weather
        weather = self._fetch_weather()
        if weather:
            self.tts.speak(weather)
        time.sleep(0.3)

        # F1
        f1 = self._fetch_f1_standings()
        if f1:
            self.tts.speak(f1)
        time.sleep(0.3)

        # News headlines
        headlines = self._fetch_news(max_items=3)
        if headlines:
            self.tts.speak(
                f"Top {len(headlines)} headlines: " +
                " | ".join(headlines)
            )

        self.tts.speak("That is your briefing, sir. How may I assist you?")

    # ── Weather (Open-Meteo, no key) ──────────────────────────────────────

    def _weather_worker(self):
        result = self._fetch_weather()
        if result:
            self.tts.speak(result)
        else:
            self.tts.speak("Could not fetch weather data, sir.")

    def _fetch_weather(self) -> str:
        try:
            import requests
            lat = CFG.get("WEATHER_LAT", "22.5726")
            lon = CFG.get("WEATHER_LON", "88.3639")
            url = (
                f"https://api.open-meteo.com/v1/forecast"
                f"?latitude={lat}&longitude={lon}"
                f"&current=temperature_2m,weathercode,windspeed_10m"
                f"&daily=temperature_2m_max,temperature_2m_min,precipitation_sum"
                f"&timezone=Asia/Kolkata&forecast_days=1"
            )
            data    = requests.get(url, timeout=6).json()
            current = data.get("current", {})
            daily   = data.get("daily", {})

            temp    = current.get("temperature_2m", "?")
            wind    = current.get("windspeed_10m", "?")
            code    = current.get("weathercode", 0)
            t_max   = daily.get("temperature_2m_max", [temp])[0]
            t_min   = daily.get("temperature_2m_min", [temp])[0]
            rain    = daily.get("precipitation_sum", [0])[0]

            condition = self._wmo_to_text(code)
            summary   = (
                f"Current weather in Kolkata: {condition}, "
                f"{temp}°C, wind at {wind} km/h. "
                f"Today's high {t_max}°C, low {t_min}°C."
            )
            if rain > 0:
                summary += f" Expect {rain} mm of rain."

            self.gui.write(f"Weather: {summary}", tag="system")
            return summary

        except Exception as e:
            self.gui.write(f"Weather error: {e}", tag="system")
            return ""

    @staticmethod
    def _wmo_to_text(code: int) -> str:
        """Convert WMO weather code to plain text."""
        if code == 0:   return "clear sky"
        if code <= 3:   return "partly cloudy"
        if code <= 9:   return "foggy"
        if code <= 19:  return "light drizzle"
        if code <= 29:  return "precipitation"
        if code <= 39:  return "dust storm"
        if code <= 49:  return "foggy"
        if code <= 59:  return "drizzle"
        if code <= 69:  return "rain"
        if code <= 79:  return "snow"
        if code <= 84:  return "rain showers"
        if code <= 94:  return "thunderstorm"
        return "severe thunderstorm"

    # ── News (BBC RSS) ────────────────────────────────────────────────────

    def _news_worker(self):
        headlines = self._fetch_news()
        if headlines:
            self.tts.speak(
                f"Here are the latest headlines: " +
                " | ".join(headlines)
            )
            for i, h in enumerate(headlines, 1):
                self.gui.write(f"  [{i}] {h}", tag="system")
        else:
            self.tts.speak("Could not fetch news at this time, sir.")

    def _fetch_news(self, max_items: int = 5) -> list:
        try:
            import feedparser
            rss  = CFG.get("NEWS_RSS", "http://feeds.bbci.co.uk/news/rss.xml")
            feed = feedparser.parse(rss)
            return [
                entry.title
                for entry in feed.entries[:max_items]
            ]
        except ImportError:
            self.gui.write(
                "News: feedparser not installed. Run: pip install feedparser",
                tag="system"
            )
            return []
        except Exception as e:
            self.gui.write(f"News error: {e}", tag="system")
            return []

    # ── F1 Standings (Ergast, free) ───────────────────────────────────────

    def _f1_worker(self):
        result = self._fetch_f1_standings()
        if result:
            self.tts.speak(result)
        else:
            self.tts.speak("Could not fetch F1 standings, sir.")

    def _fetch_f1_standings(self) -> str:
        try:
            import requests
            url  = "https://ergast.com/api/f1/current/driverStandings/1.json"
            data = requests.get(url, timeout=6).json()
            standings = (
                data["MRData"]["StandingsTable"]
                    ["StandingsLists"][0]
                    ["DriverStandings"]
            )
            top3 = []
            for s in standings[:3]:
                driver = (
                    s["Driver"]["givenName"] + " " +
                    s["Driver"]["familyName"]
                )
                pts = s["points"]
                top3.append(f"{driver} with {pts} points")

            result = (
                "Current F1 championship standings: " +
                ", ".join(f"{i+1}. {t}" for i, t in enumerate(top3)) + "."
            )
            self.gui.write(result, tag="system")
            return result

        except Exception as e:
            self.gui.write(f"F1 standings error: {e}", tag="system")
            return ""
