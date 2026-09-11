"""
SmartHome — Voice control for Home Assistant devices.
REST API: https://developers.home-assistant.io/docs/api/rest/

Requires:
  - Home Assistant running locally (Raspberry Pi / PC)
  - A Long-Lived Access Token from HA profile page
  - HA_URL and HA_TOKEN set in config.py

Supported commands (natural language → API):
  "turn on the lights"   "dim the lights to 40 percent"
  "turn off the fan"     "set temperature to 22"
  "lock the door"        "what devices are on"
"""

import threading
from config import CFG


class SmartHome:
    def __init__(self, gui, tts):
        self.gui  = gui
        self.tts  = tts
        self._url   = CFG.get("HA_URL", "http://homeassistant.local:8123")
        self._token = CFG.get("HA_TOKEN", "")
        self._headers = {
            "Authorization": f"Bearer {self._token}",
            "Content-Type":  "application/json",
        }
        self._available = bool(self._token)

    def _check(self) -> bool:
        if not self._available:
            self.tts.speak(
                "Smart home is not configured, sir. "
                "Please add HA_URL and HA_TOKEN to config.py."
            )
            return False
        return True

    # ── Public commands ───────────────────────────────────────────────────

    def handle_command(self, command: str):
        """Parse a natural language command and dispatch to HA."""
        threading.Thread(
            target=self._handle_worker, args=(command,), daemon=True
        ).start()

    def _handle_worker(self, command: str):
        if not self._check():
            return

        cmd = command.lower()

        # Lights
        if "light" in cmd or "lamp" in cmd:
            if "off" in cmd:
                self._call_service("light", "turn_off", "light.all_lights")
                self.tts.speak("Lights off, sir.")
            elif "dim" in cmd or "percent" in cmd:
                pct = self._extract_number(cmd) or 50
                self._call_service("light", "turn_on", "light.all_lights",
                                   {"brightness_pct": pct})
                self.tts.speak(f"Dimming lights to {pct} percent, sir.")
            else:
                self._call_service("light", "turn_on", "light.all_lights")
                self.tts.speak("Lights on, sir.")

        # Fan / switch
        elif "fan" in cmd or "switch" in cmd:
            domain  = "switch"
            entity  = "switch.fan"
            action  = "turn_off" if "off" in cmd else "turn_on"
            self._call_service(domain, action, entity)
            state = "off" if "off" in cmd else "on"
            self.tts.speak(f"Fan {state}, sir.")

        # Climate / AC
        elif "temperature" in cmd or "ac" in cmd or "air" in cmd:
            temp = self._extract_number(cmd) or 22
            self._call_service("climate", "set_temperature", "climate.ac",
                               {"temperature": temp})
            self.tts.speak(f"Setting temperature to {temp} degrees, sir.")

        # Door / lock
        elif "lock" in cmd or "door" in cmd:
            action = "lock" if "lock" in cmd else "unlock"
            self._call_service("lock", action, "lock.front_door")
            self.tts.speak(f"Door {action}ed, sir.")

        # Device status
        elif "device" in cmd or "status" in cmd or "what" in cmd:
            self._get_states()

        else:
            self.tts.speak(
                "I didn't recognise that smart home command, sir. "
                "Try: turn on the lights, set temperature to 22, or lock the door."
            )

    def _call_service(self, domain: str, service: str,
                      entity_id: str, extra: dict | None = None):
        try:
            import requests
            payload = {"entity_id": entity_id}
            if extra:
                payload.update(extra)
            url = f"{self._url}/api/services/{domain}/{service}"
            resp = requests.post(url, headers=self._headers, json=payload, timeout=5)
            if resp.status_code not in (200, 201):
                self.gui.write(f"HA error {resp.status_code}: {resp.text}", tag="system")
        except Exception as e:
            self.gui.write(f"Smart home call failed: {e}", tag="system")

    def _get_states(self):
        try:
            import requests
            resp   = requests.get(f"{self._url}/api/states",
                                  headers=self._headers, timeout=5)
            states = resp.json()
            on_devices = [
                s["attributes"].get("friendly_name", s["entity_id"])
                for s in states
                if s["state"] in ("on", "locked", "open")
            ]
            if on_devices:
                names = ", ".join(on_devices[:5])
                self.tts.speak(f"Active devices: {names}.")
                self.gui.write(f"Active: {names}", tag="system")
            else:
                self.tts.speak("All devices appear to be off, sir.")
        except Exception as e:
            self.gui.write(f"HA states error: {e}", tag="system")

    @staticmethod
    def _extract_number(text: str) -> int | None:
        import re
        m = re.search(r"\d+", text)
        return int(m.group()) if m else None
