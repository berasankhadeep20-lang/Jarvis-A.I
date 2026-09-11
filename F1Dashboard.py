"""
F1Dashboard — Live F1 telemetry, lap analysis, and strategy insights.
Uses FastF1 (official F1 data) + matplotlib for HUD-rendered charts.

Commands:
  "f1 standings"            "last race results"
  "analyse <driver> lap"    "tyre strategy last race"
  "compare <d1> and <d2>"   "f1 schedule"
  "fastest lap last race"
"""

import threading
import os
from config import CFG


class F1Dashboard:
    def __init__(self, gui, tts):
        self.gui  = gui
        self.tts  = tts
        self._ff1 = None
        self._init()

    def _init(self):
        try:
            import fastf1
            cache = CFG.get("F1_CACHE_DIR", "./f1_cache")
            os.makedirs(cache, exist_ok=True)
            fastf1.Cache.enable_cache(cache)
            self._ff1 = fastf1
            self.gui.write("F1: FastF1 telemetry online.", tag="system")
        except ImportError:
            self.gui.write(
                "F1: fastf1 not installed. Run: pip install fastf1",
                tag="system"
            )

    def handle_command(self, command: str):
        threading.Thread(target=self._worker, args=(command,), daemon=True).start()

    def _worker(self, command: str):
        cmd = command.lower()

        if "standing" in cmd or "championship" in cmd:
            self._standings()
        elif "schedule" in cmd or "calendar" in cmd or "next race" in cmd:
            self._schedule()
        elif "last race" in cmd and "result" in cmd:
            self._last_race_results()
        elif "fastest lap" in cmd:
            self._fastest_lap()
        elif "tyre" in cmd or "tire" in cmd or "strategy" in cmd:
            self._tyre_strategy()
        elif "compare" in cmd:
            self._compare_drivers(cmd)
        elif "analyse" in cmd or "analyze" in cmd or "lap" in cmd:
            self._lap_analysis(cmd)
        else:
            self._standings()   # default

    # ── Championship standings (Ergast, always available) ─────────────────

    def _standings(self):
        try:
            import requests

            # Driver standings
            d_url = "https://ergast.com/api/f1/current/driverStandings.json"
            d_res = requests.get(d_url, timeout=8).json()
            d_list = (
                d_res["MRData"]["StandingsTable"]
                     ["StandingsLists"][0]["DriverStandings"]
            )

            # Constructor standings
            c_url = "https://ergast.com/api/f1/current/constructorStandings.json"
            c_res = requests.get(c_url, timeout=8).json()
            c_list = (
                c_res["MRData"]["StandingsTable"]
                     ["StandingsLists"][0]["ConstructorStandings"]
            )

            self.gui.write("── F1 DRIVER STANDINGS ──", tag="jarvis")
            spoken = []
            for s in d_list[:5]:
                drv  = s["Driver"]["code"]
                name = (s["Driver"]["givenName"] + " " +
                        s["Driver"]["familyName"])
                pts  = s["points"]
                wins = s["wins"]
                self.gui.write(
                    f"  {s['position']:>2}. {name:<22} {pts:>6} pts  {wins} wins",
                    tag="jarvis"
                )
                spoken.append(f"{name}, {pts} points")

            self.tts.speak(
                "Driver standings top 5: " +
                " | ".join(spoken)
            )

            self.gui.write("── CONSTRUCTOR STANDINGS ──", tag="jarvis")
            for s in c_list[:3]:
                team = s["Constructor"]["name"]
                pts  = s["points"]
                self.gui.write(
                    f"  {s['position']:>2}. {team:<25} {pts:>6} pts",
                    tag="jarvis"
                )

        except Exception as e:
            self.gui.write(f"F1 standings error: {e}", tag="system")
            self.tts.speak("Could not retrieve standings, sir.")

    # ── Race schedule ─────────────────────────────────────────────────────

    def _schedule(self):
        try:
            import requests
            from datetime import datetime, timezone

            url  = "https://ergast.com/api/f1/current.json"
            data = requests.get(url, timeout=8).json()
            races = data["MRData"]["RaceTable"]["Races"]

            now  = datetime.now(timezone.utc)
            upcoming = [
                r for r in races
                if datetime.fromisoformat(
                    r["date"] + "T" +
                    r.get("time", "12:00:00Z").rstrip("Z")
                ).replace(tzinfo=timezone.utc) > now
            ][:3]

            self.gui.write("── UPCOMING RACES ──", tag="jarvis")
            spoken = []
            for r in upcoming:
                name   = r["raceName"]
                circuit= r["Circuit"]["circuitName"]
                date   = r["date"]
                self.gui.write(f"  {date}  {name}  ({circuit})", tag="jarvis")
                spoken.append(f"{name} on {date}")

            self.tts.speak(
                "Upcoming races: " + ", ".join(spoken)
            )

        except Exception as e:
            self.gui.write(f"F1 schedule error: {e}", tag="system")
            self.tts.speak("Could not retrieve schedule, sir.")

    # ── Last race results ─────────────────────────────────────────────────

    def _last_race_results(self):
        try:
            import requests
            url  = "https://ergast.com/api/f1/current/last/results.json"
            data = requests.get(url, timeout=8).json()
            race = data["MRData"]["RaceTable"]["Races"][0]
            name = race["raceName"]
            results = race["Results"]

            self.gui.write(f"── {name.upper()} RESULTS ──", tag="jarvis")
            spoken  = []
            for r in results[:5]:
                pos    = r["position"]
                driver = (r["Driver"]["givenName"] + " " +
                          r["Driver"]["familyName"])
                team   = r["Constructor"]["name"]
                time_s = r.get("Time", {}).get("time", r.get("status", "DNF"))
                self.gui.write(
                    f"  {pos:>2}. {driver:<22} ({team:<18}) {time_s}",
                    tag="jarvis"
                )
                if int(pos) <= 3:
                    spoken.append(f"P{pos}: {driver}")

            self.tts.speak(
                f"Last race — {name}. Podium: " + ", ".join(spoken) + "."
            )

        except Exception as e:
            self.gui.write(f"F1 results error: {e}", tag="system")
            self.tts.speak("Could not retrieve race results, sir.")

    # ── Fastest lap ───────────────────────────────────────────────────────

    def _fastest_lap(self):
        try:
            import requests
            url  = "https://ergast.com/api/f1/current/last/fastest/1/results.json"
            data = requests.get(url, timeout=8).json()
            race = data["MRData"]["RaceTable"]["Races"][0]
            r    = race["Results"][0]
            driver = (r["Driver"]["givenName"] + " " +
                      r["Driver"]["familyName"])
            lap_t  = r["FastestLap"]["Time"]["time"]
            lap_n  = r["FastestLap"]["lap"]
            speed  = r["FastestLap"]["AverageSpeed"]["speed"]
            unit   = r["FastestLap"]["AverageSpeed"]["units"]

            msg = (f"Fastest lap: {driver}, {lap_t} on lap {lap_n}, "
                   f"average speed {speed} {unit}.")
            self.gui.write(msg, tag="jarvis")
            self.tts.speak(msg)

        except Exception as e:
            self.gui.write(f"F1 fastest lap error: {e}", tag="system")
            self.tts.speak("Could not retrieve fastest lap data, sir.")

    # ── Tyre strategy (FastF1 required) ───────────────────────────────────

    def _tyre_strategy(self):
        if not self._ff1:
            self.tts.speak(
                "FastF1 is not installed, sir. "
                "Run: pip install fastf1  for tyre analysis."
            )
            return

        self.tts.speak(
            "Loading tyre strategy data. This may take a moment, sir."
        )
        try:
            import fastf1
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            import matplotlib.patches as mpatches

            # Load last race, last session
            schedule = fastf1.get_event_schedule(2024)
            last     = schedule[schedule["EventDate"] <
                                __import__("pandas").Timestamp.now()].iloc[-1]
            session  = fastf1.get_session(
                int(last["EventDate"].year), last["EventName"], "R"
            )
            session.load(laps=True, telemetry=False, weather=False)

            laps  = session.laps
            top5  = (laps.groupby("DriverNumber")["LapNumber"]
                        .count()
                        .nlargest(5)
                        .index)

            TYRE_COLORS = {
                "SOFT":  "#ff4444",
                "MEDIUM":"#ffcc00",
                "HARD":  "#ffffff",
                "INTER": "#39ff14",
                "WET":   "#0099ff",
            }

            fig, ax = plt.subplots(figsize=(8, 4))
            fig.patch.set_facecolor("#000a0f")
            ax.set_facecolor("#001520")

            for i, drv_num in enumerate(top5):
                drv_laps = laps[laps["DriverNumber"] == drv_num].sort_values("LapNumber")
                name     = session.get_driver(drv_num)["Abbreviation"]
                for _, lap in drv_laps.iterrows():
                    compound = str(lap.get("Compound", "HARD")).upper()
                    col      = TYRE_COLORS.get(compound, "#888888")
                    ax.barh(
                        name,
                        width=1,
                        left=lap["LapNumber"],
                        color=col,
                        edgecolor="none",
                        height=0.6,
                    )

            patches = [
                mpatches.Patch(color=c, label=t)
                for t, c in TYRE_COLORS.items()
            ]
            ax.legend(handles=patches, loc="lower right",
                      facecolor="#001520", labelcolor="white",
                      fontsize=7)
            ax.set_xlabel("Lap", color="#00c8ff")
            ax.set_title(
                f"{last['EventName']} — Tyre Strategy",
                color="#00eaff", fontsize=10
            )
            ax.tick_params(colors="#00c8ff")
            for spine in ax.spines.values():
                spine.set_edgecolor("#004458")

            import io
            buf = io.BytesIO()
            plt.savefig(buf, format="png", bbox_inches="tight",
                        facecolor=fig.get_facecolor())
            plt.close(fig)
            buf.seek(0)
            self._show_plot(buf, "F1 — Tyre Strategy")
            self.tts.speak(
                f"Tyre strategy chart for {last['EventName']} displayed, sir."
            )

        except Exception as e:
            self.gui.write(f"Tyre strategy error: {e}", tag="system")
            self.tts.speak("Could not load tyre strategy data, sir.")

    # ── Driver comparison (FastF1) ────────────────────────────────────────

    def _compare_drivers(self, cmd: str):
        if not self._ff1:
            self.tts.speak("FastF1 required for driver comparison, sir.")
            return

        import re
        codes = re.findall(r"\b([A-Z]{3}|[A-Za-z]+(?:stappen|eclerc|amilton|ainz|erez|ussell|orquera|iasson|oreno|orman|aini))\b", cmd)
        if len(codes) < 2:
            self.tts.speak(
                "Please name two drivers to compare, sir. "
                "For example: compare Hamilton and Verstappen."
            )
            return

        self.tts.speak(
            f"Loading telemetry comparison. Please wait, sir."
        )
        try:
            import fastf1
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt

            schedule = fastf1.get_event_schedule(2024)
            last     = schedule[schedule["EventDate"] <
                                __import__("pandas").Timestamp.now()].iloc[-1]
            session  = fastf1.get_session(
                int(last["EventDate"].year), last["EventName"], "Q"
            )
            session.load(laps=True, telemetry=True, weather=False)

            d1_code = codes[0].upper()[:3]
            d2_code = codes[1].upper()[:3]

            def best_lap(code):
                laps = session.laps.pick_driver(code).pick_fastest()
                return laps.get_telemetry().add_distance()

            tel1 = best_lap(d1_code)
            tel2 = best_lap(d2_code)

            fig, axes = plt.subplots(3, 1, figsize=(8, 6), sharex=True)
            fig.patch.set_facecolor("#000a0f")

            panels = [
                ("Speed (km/h)",  "Speed",    "#00c8ff", "#ff4444"),
                ("Throttle (%)",  "Throttle", "#39ff14", "#ff8c00"),
                ("Brake",         "Brake",    "#00eaff", "#ff6600"),
            ]
            for ax, (ylabel, col, c1, c2) in zip(axes, panels):
                ax.plot(tel1["Distance"], tel1[col],
                        color=c1, linewidth=1.2, label=d1_code)
                ax.plot(tel2["Distance"], tel2[col],
                        color=c2, linewidth=1.2, label=d2_code)
                ax.set_ylabel(ylabel, color="#00c8ff", fontsize=8)
                ax.set_facecolor("#001520")
                ax.tick_params(colors="#00c8ff", labelsize=7)
                ax.legend(fontsize=7, facecolor="#001520", labelcolor="white")
                for spine in ax.spines.values():
                    spine.set_edgecolor("#004458")

            axes[-1].set_xlabel("Distance (m)", color="#00c8ff", fontsize=8)
            fig.suptitle(
                f"{d1_code} vs {d2_code} — {last['EventName']} Qualifying",
                color="#00eaff", fontsize=10
            )
            plt.tight_layout()

            import io
            buf = io.BytesIO()
            plt.savefig(buf, format="png", bbox_inches="tight",
                        facecolor=fig.get_facecolor())
            plt.close(fig)
            buf.seek(0)
            self._show_plot(buf, f"F1 — {d1_code} vs {d2_code}")
            self.tts.speak(
                f"Telemetry comparison for {d1_code} versus {d2_code} displayed, sir."
            )

        except Exception as e:
            self.gui.write(f"Driver compare error: {e}", tag="system")
            self.tts.speak("Could not load comparison data, sir.")

    # ── Lap analysis ──────────────────────────────────────────────────────

    def _lap_analysis(self, cmd: str):
        if not self._ff1:
            self.tts.speak("FastF1 required for lap analysis, sir.")
            return

        self.tts.speak("Loading lap data. Please wait, sir.")
        try:
            import fastf1
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            import numpy as np

            schedule = fastf1.get_event_schedule(2024)
            last     = schedule[schedule["EventDate"] <
                                __import__("pandas").Timestamp.now()].iloc[-1]
            session  = fastf1.get_session(
                int(last["EventDate"].year), last["EventName"], "R"
            )
            session.load(laps=True, telemetry=False, weather=True)

            laps      = session.laps
            lap_times = laps["LapTime"].dt.total_seconds().dropna()

            fig, ax = plt.subplots(figsize=(8, 4))
            fig.patch.set_facecolor("#000a0f")
            ax.set_facecolor("#001520")
            ax.plot(lap_times.values, color="#00c8ff", linewidth=1.2)
            ax.axhline(
                lap_times.mean(), color="#ff6600",
                linestyle="--", linewidth=1, label=f"Mean {lap_times.mean():.1f}s"
            )
            ax.set_xlabel("Lap", color="#00c8ff")
            ax.set_ylabel("Lap Time (s)", color="#00c8ff")
            ax.set_title(
                f"{last['EventName']} — All Lap Times",
                color="#00eaff", fontsize=10
            )
            ax.legend(facecolor="#001520", labelcolor="white", fontsize=8)
            ax.tick_params(colors="#00c8ff")
            for spine in ax.spines.values():
                spine.set_edgecolor("#004458")

            import io
            buf = io.BytesIO()
            plt.savefig(buf, format="png", bbox_inches="tight",
                        facecolor=fig.get_facecolor())
            plt.close(fig)
            buf.seek(0)
            self._show_plot(buf, "F1 — Lap Analysis")
            self.tts.speak(
                f"Lap time analysis for {last['EventName']} displayed, sir. "
                f"Average lap time was {lap_times.mean():.1f} seconds."
            )

        except Exception as e:
            self.gui.write(f"Lap analysis error: {e}", tag="system")
            self.tts.speak("Could not load lap analysis, sir.")

    # ── Plot popup helper ─────────────────────────────────────────────────

    def _show_plot(self, buf, title: str):
        """Display a matplotlib PNG in a Tkinter popup window."""
        try:
            import tkinter as tk
            from PIL import Image, ImageTk

            def _show():
                win = tk.Toplevel()
                win.title(title)
                win.configure(bg="#000a0f")
                img   = Image.open(buf)
                photo = ImageTk.PhotoImage(img)
                lbl   = tk.Label(win, image=photo, bg="#000a0f")
                lbl.image = photo
                lbl.pack(padx=10, pady=10)

            self.gui.window.after(0, _show)
        except Exception as e:
            self.gui.write(f"Plot display error: {e}", tag="system")
