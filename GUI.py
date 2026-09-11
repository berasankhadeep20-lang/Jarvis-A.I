"""
JARVIS HUD — Iron Man style Tkinter GUI
Full dark holographic interface with:
  - Animated arc reactor ring (rotating hex segments)
  - Waveform / audio visualiser bar
  - System status panel (CPU / RAM / time)
  - Scanline overlay
  - Colour-coded chat log
  - Mic / Send buttons
"""
import math
import random
import time
import threading
import tkinter as tk
from datetime import datetime


# ── Palette ────────────────────────────────────────────────────────────────
C_BG        = "#000a0f"   # near-black with blue tint
C_PANEL     = "#001520"   # panel background
C_RING      = "#00c8ff"   # arc reactor cyan
C_RING_DIM  = "#004458"   # dimmed ring segment
C_ACCENT    = "#00eaff"   # bright highlight
C_WARN      = "#ff6600"   # orange for alerts
C_TEXT      = "#a0d8ef"   # body text
C_JARVIS    = "#00eaff"   # JARVIS lines
C_USER      = "#39ff14"   # user lines (neon green)
C_SYSTEM    = "#ff8c00"   # system/status lines
C_GRID      = "#001e2e"   # background grid lines
C_SCAN      = "#00aaff"   # scanline tint
FONT_MONO   = ("Courier New", 11)
FONT_TITLE  = ("Courier New", 9, "bold")
FONT_BIG    = ("Courier New", 28, "bold")


class GUI:
    # ── Init ───────────────────────────────────────────────────────────────
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("J.A.R.V.I.S  —  Just A Rather Very Intelligent System")
        self.window.configure(bg=C_BG)
        self.window.resizable(True, True)
        self.window.geometry("1200x750")

        self.end = tk.END
        self._anim_running = True

        # Shared animation state
        self._ring_angle   = 0.0
        self._pulse_phase  = 0.0
        self._wave_vals    = [0.0] * 60
        self._scan_y       = 0
        self._boot_done    = False
        self._status_data  = {"cpu": 0, "ram": 0, "uptime": 0, "packets": 0}
        self._start_time   = time.time()

        self._build_layout()
        self._start_animations()
        self._boot_sequence()

    # ── Layout ─────────────────────────────────────────────────────────────
    def _build_layout(self):
        # ── Top bar ──
        top = tk.Frame(self.window, bg=C_BG, height=36)
        top.pack(fill="x", padx=0, pady=0)
        top.pack_propagate(False)

        self._lbl_title = tk.Label(
            top, text="J.A.R.V.I.S  //  STARK INDUSTRIES AI INTERFACE  //  v3.1.4",
            font=("Courier New", 9, "bold"), bg=C_BG, fg=C_RING, anchor="w"
        )
        self._lbl_title.pack(side="left", padx=12, pady=6)

        self._lbl_clock = tk.Label(
            top, text="", font=("Courier New", 9, "bold"),
            bg=C_BG, fg=C_WARN, anchor="e"
        )
        self._lbl_clock.pack(side="right", padx=12, pady=6)

        # Thin separator line
        sep = tk.Canvas(self.window, height=2, bg=C_BG, highlightthickness=0)
        sep.pack(fill="x")
        sep.create_line(0, 1, 3000, 1, fill=C_RING, width=1)

        # ── Main content row ──
        content = tk.Frame(self.window, bg=C_BG)
        content.pack(fill="both", expand=True, padx=6, pady=4)

        # Left panel — arc reactor + status
        self._left = tk.Frame(content, bg=C_BG, width=220)
        self._left.pack(side="left", fill="y", padx=(0, 4))
        self._left.pack_propagate(False)
        self._build_left_panel()

        # Centre — chat log
        centre = tk.Frame(content, bg=C_BG)
        centre.pack(side="left", fill="both", expand=True)
        self._build_chat_panel(centre)

        # Right panel — waveform + system
        self._right = tk.Frame(content, bg=C_BG, width=220)
        self._right.pack(side="right", fill="y", padx=(4, 0))
        self._right.pack_propagate(False)
        self._build_right_panel()

        # ── Bottom input bar ──
        self._build_input_bar()

    # ── Left panel ─────────────────────────────────────────────────────────
    def _build_left_panel(self):
        tk.Label(self._left, text="[ ARC REACTOR ]", font=FONT_TITLE,
                 bg=C_BG, fg=C_RING).pack(pady=(6, 2))

        self._arc_canvas = tk.Canvas(
            self._left, width=200, height=200,
            bg=C_BG, highlightthickness=0
        )
        self._arc_canvas.pack(pady=4)

        # Separator
        tk.Canvas(self._left, height=2, bg=C_BG,
                  highlightthickness=0).pack(fill="x", pady=2)

        tk.Label(self._left, text="[ SYSTEM STATUS ]", font=FONT_TITLE,
                 bg=C_BG, fg=C_RING).pack(pady=(4, 2))

        self._status_canvas = tk.Canvas(
            self._left, width=200, height=160,
            bg=C_PANEL, highlightthickness=1, highlightbackground=C_RING_DIM
        )
        self._status_canvas.pack(pady=2, padx=6)

        tk.Label(self._left, text="[ THREAT LEVEL ]", font=FONT_TITLE,
                 bg=C_BG, fg=C_RING).pack(pady=(8, 2))

        self._threat_canvas = tk.Canvas(
            self._left, width=200, height=60,
            bg=C_PANEL, highlightthickness=1, highlightbackground=C_RING_DIM
        )
        self._threat_canvas.pack(pady=2, padx=6)

    # ── Right panel ────────────────────────────────────────────────────────
    def _build_right_panel(self):
        tk.Label(self._right, text="[ VOICE SIGNAL ]", font=FONT_TITLE,
                 bg=C_BG, fg=C_RING).pack(pady=(6, 2))

        self._wave_canvas = tk.Canvas(
            self._right, width=200, height=80,
            bg=C_PANEL, highlightthickness=1, highlightbackground=C_RING_DIM
        )
        self._wave_canvas.pack(pady=2, padx=6)

        tk.Label(self._right, text="[ NETWORK ]", font=FONT_TITLE,
                 bg=C_BG, fg=C_RING).pack(pady=(8, 2))

        self._net_canvas = tk.Canvas(
            self._right, width=200, height=80,
            bg=C_PANEL, highlightthickness=1, highlightbackground=C_RING_DIM
        )
        self._net_canvas.pack(pady=2, padx=6)

        tk.Label(self._right, text="[ MODULES ]", font=FONT_TITLE,
                 bg=C_BG, fg=C_RING).pack(pady=(8, 2))

        self._mod_canvas = tk.Canvas(
            self._right, width=200, height=200,
            bg=C_PANEL, highlightthickness=1, highlightbackground=C_RING_DIM
        )
        self._mod_canvas.pack(pady=2, padx=6)

    # ── Chat panel ─────────────────────────────────────────────────────────
    def _build_chat_panel(self, parent):
        tk.Label(parent, text="[ COMMUNICATION LOG ]", font=FONT_TITLE,
                 bg=C_BG, fg=C_RING).pack(anchor="w", padx=4, pady=(4, 2))

        log_frame = tk.Frame(parent, bg=C_PANEL,
                             highlightthickness=1, highlightbackground=C_RING_DIM)
        log_frame.pack(fill="both", expand=True, padx=2)

        self._scrollbar = tk.Scrollbar(log_frame, troughcolor=C_BG,
                                       bg=C_RING_DIM, activebackground=C_RING)
        self._scrollbar.pack(side="right", fill="y")

        self.text_area = tk.Text(
            log_frame,
            font=FONT_MONO,
            bg=C_PANEL,
            fg=C_TEXT,
            insertbackground=C_ACCENT,
            yscrollcommand=self._scrollbar.set,
            state="disabled",
            wrap="word",
            relief="flat",
            padx=10,
            pady=6,
            spacing1=2,
            spacing3=2,
            cursor="arrow",
        )
        self.text_area.pack(fill="both", expand=True)
        self._scrollbar.config(command=self.text_area.yview)

        # Colour tags
        self.text_area.tag_config("jarvis",  foreground=C_JARVIS, font=("Courier New", 11, "bold"))
        self.text_area.tag_config("user",    foreground=C_USER)
        self.text_area.tag_config("system",  foreground=C_SYSTEM)
        self.text_area.tag_config("boot",    foreground=C_RING,   font=("Courier New", 10))
        self.text_area.tag_config("dim",     foreground="#004458")

    # ── Input bar ──────────────────────────────────────────────────────────
    def _build_input_bar(self):
        bar = tk.Frame(self.window, bg=C_BG, height=52)
        bar.pack(fill="x", padx=6, pady=(2, 6))
        bar.pack_propagate(False)

        # Prompt label
        tk.Label(bar, text="INPUT ▶", font=("Courier New", 10, "bold"),
                 bg=C_BG, fg=C_RING).pack(side="left", padx=(4, 6))

        self.entry = tk.Entry(
            bar,
            font=("Courier New", 12),
            bg="#001825",
            fg=C_ACCENT,
            insertbackground=C_ACCENT,
            relief="flat",
            highlightthickness=1,
            highlightbackground=C_RING,
            highlightcolor=C_ACCENT,
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 6))

        self._mic_btn = tk.Button(
            bar, text="🎙", font=("Segoe UI Emoji", 14),
            bg=C_PANEL, fg=C_RING, relief="flat",
            activebackground=C_RING, activeforeground=C_BG,
            width=3, cursor="hand2",
            command=self._trigger_send,
        )
        self._mic_btn.pack(side="left", padx=(0, 4), ipady=4)

        self._send_btn = tk.Button(
            bar, text="TRANSMIT", font=("Courier New", 10, "bold"),
            bg=C_RING, fg=C_BG, relief="flat",
            activebackground=C_ACCENT, activeforeground=C_BG,
            cursor="hand2", padx=12,
            command=self._trigger_send,
        )
        self._send_btn.pack(side="left", ipady=4)

        # Bind hover glow
        for btn in (self._mic_btn, self._send_btn):
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=C_ACCENT))
            btn.bind("<Leave>", lambda e, b=btn, c=(C_PANEL if btn is self._mic_btn else C_RING):
                     b.configure(bg=c))

    # ── Public write ───────────────────────────────────────────────────────
    def write(self, text: str, tag: str = ""):
        """Thread-safe write to chat log."""
        def _do():
            self.text_area.configure(state="normal")
            prefix = ""
            if tag == "jarvis":
                prefix = "◈ JARVIS  ▶  "
            elif tag == "user":
                prefix = "◉ YOU     ▶  "
            elif tag == "system":
                prefix = "⚙ SYSTEM  ▶  "
            full = prefix + text if prefix else text
            self.text_area.insert("end", full + "\n", tag if tag else "")
            self.text_area.see("end")
            self.text_area.configure(state="disabled")
        self.window.after(0, _do)

    def process_command(self) -> str:
        return self.entry.get()

    def _trigger_send(self):
        self.entry.event_generate("<Return>")

    def run(self):
        self.window.mainloop()

    # ── Boot sequence ──────────────────────────────────────────────────────
    def _boot_sequence(self):
        lines = [
            ("boot", "┌─────────────────────────────────────────────┐"),
            ("boot", "│   J.A.R.V.I.S  INITIALISING  …             │"),
            ("boot", "│   Just A Rather Very Intelligent System      │"),
            ("boot", "│   Stark Industries — Malibu Point Core       │"),
            ("boot", "└─────────────────────────────────────────────┘"),
            ("boot", ""),
            ("system", "[ OK ]  Arc reactor power: 3.00 GJ/s"),
            ("system", "[ OK ]  Neural network loaded: 47 B parameters"),
            ("system", "[ OK ]  Voice synthesis engine: ONLINE"),
            ("system", "[ OK ]  Threat detection matrix: ARMED"),
            ("system", "[ OK ]  All systems nominal. Good morning."),
            ("boot", ""),
        ]

        def emit(idx):
            if idx < len(lines):
                tag, txt = lines[idx]
                self.text_area.configure(state="normal")
                self.text_area.insert("end", txt + "\n", tag)
                self.text_area.see("end")
                self.text_area.configure(state="disabled")
                self.window.after(90, lambda: emit(idx + 1))
            else:
                self._boot_done = True

        self.window.after(300, lambda: emit(0))

    # ── Animation loop ─────────────────────────────────────────────────────
    def _start_animations(self):
        self._update_clock()
        self._animate_arc()
        self._animate_wave()
        self._animate_status()
        self._animate_modules()
        self._animate_network()

    def _update_clock(self):
        if not self._anim_running:
            return
        now = datetime.now().strftime("%Y.%m.%d  //  %H:%M:%S")
        self._lbl_clock.configure(text=now)
        self.window.after(1000, self._update_clock)

    # ── Arc reactor ────────────────────────────────────────────────────────
    def _animate_arc(self):
        if not self._anim_running:
            return
        self._ring_angle  = (self._ring_angle + 2.5) % 360
        self._pulse_phase = (self._pulse_phase + 0.08) % (2 * math.pi)
        self._draw_arc()
        self.window.after(33, self._animate_arc)   # ~30 fps

    def _draw_arc(self):
        c = self._arc_canvas
        c.delete("all")
        cx, cy, = 100, 100

        # Background grid
        for i in range(0, 201, 20):
            c.create_line(i, 0, i, 200, fill="#001a28", width=1)
            c.create_line(0, i, 200, i, fill="#001a28", width=1)

        pulse = 0.6 + 0.4 * math.sin(self._pulse_phase)

        # Outer rings — rotating hex segments
        for ring_r, n_seg, width, speed in (
            (88, 12, 3, 1.0),
            (72, 8,  2, -1.5),
            (56, 6,  2, 2.0),
        ):
            for i in range(n_seg):
                ang_start = self._ring_angle * speed + i * (360 / n_seg)
                ang_end   = ang_start + (360 / n_seg) * 0.7
                bright = (i % 3 == 0)
                col = C_RING if bright else C_RING_DIM
                c.create_arc(
                    cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r,
                    start=ang_start, extent=(360 / n_seg) * 0.7,
                    style="arc", outline=col, width=width
                )

        # Inner glow circles
        for r, alpha in ((38, 0.9), (28, 0.7), (18, 1.0)):
            brightness = int(pulse * alpha * 200)
            col = f"#{brightness:02x}{min(brightness+55,255):02x}ff"
            c.create_oval(cx-r, cy-r, cx+r, cy+r, outline=col, width=2)

        # Core
        core_r = int(12 + 3 * pulse)
        c.create_oval(cx-core_r, cy-core_r, cx+core_r, cy+core_r,
                      fill=C_ACCENT, outline=C_ACCENT)
        # Centre dot
        c.create_oval(cx-4, cy-4, cx+4, cy+4, fill="white", outline="")

        # Hex outline at 90px
        hex_pts = []
        for i in range(6):
            a = math.radians(60*i + self._ring_angle * 0.3)
            hex_pts += [cx + 90*math.cos(a), cy + 90*math.sin(a)]
        c.create_polygon(hex_pts, outline=C_RING_DIM, fill="", width=1)

        # Scanline
        scan_y = int(self._ring_angle / 360 * 200)
        c.create_line(0, scan_y, 200, scan_y, fill=C_SCAN, width=1)

    # ── Voice waveform ─────────────────────────────────────────────────────
    def _animate_wave(self):
        if not self._anim_running:
            return
        # Shift left, add new random sample
        self._wave_vals.pop(0)
        self._wave_vals.append(random.uniform(0.05, 0.95))
        self._draw_wave()
        self.window.after(80, self._animate_wave)

    def _draw_wave(self):
        c = self._wave_canvas
        c.delete("all")
        w, h = 200, 80
        mid = h // 2
        n = len(self._wave_vals)
        step = w / n

        pts = []
        for i, v in enumerate(self._wave_vals):
            x = i * step
            amp = v * (h * 0.45)
            pts += [x, mid - amp]
        for i, v in enumerate(reversed(self._wave_vals)):
            x = (n - 1 - i) * step
            amp = v * (h * 0.45)
            pts += [x, mid + amp]

        if len(pts) >= 4:
            c.create_polygon(pts, fill="#003344", outline="")
            # Top edge
            top_pts = pts[:n*2]
            if len(top_pts) >= 4:
                c.create_line(top_pts, fill=C_RING, width=2, smooth=True)
        # Centre baseline
        c.create_line(0, mid, w, mid, fill=C_RING_DIM, width=1)
        # dB label
        c.create_text(4, 4, anchor="nw", text="dB", fill=C_RING_DIM,
                      font=("Courier New", 7))

    # ── Status panel ───────────────────────────────────────────────────────
    def _animate_status(self):
        if not self._anim_running:
            return
        import psutil
        try:
            self._status_data["cpu"] = psutil.cpu_percent(interval=None)
            self._status_data["ram"] = psutil.virtual_memory().percent
        except Exception:
            self._status_data["cpu"] = random.uniform(10, 60)
            self._status_data["ram"] = random.uniform(30, 75)
        self._status_data["uptime"] = int(time.time() - self._start_time)
        self._draw_status()
        self._draw_threat()
        self.window.after(2000, self._animate_status)

    def _draw_bar(self, canvas, x, y, w, h, pct, col):
        canvas.create_rectangle(x, y, x+w, y+h, fill=C_BG, outline=C_RING_DIM)
        filled = int(w * pct / 100)
        if filled > 0:
            canvas.create_rectangle(x, y, x+filled, y+h, fill=col, outline="")

    def _draw_status(self):
        c = self._status_canvas
        c.delete("all")
        cpu  = self._status_data["cpu"]
        ram  = self._status_data["ram"]
        up   = self._status_data["uptime"]
        hh, mm, ss = up//3600, (up%3600)//60, up%60

        rows = [
            ("CPU LOAD",  f"{cpu:5.1f} %",  cpu,  C_RING),
            ("RAM USAGE", f"{ram:5.1f} %",  ram,  C_WARN),
            ("TEMP",      "36.4 °C",        36.4, "#00ff88"),
        ]
        y = 12
        for label, val, pct, col in rows:
            c.create_text(8,  y, anchor="nw", text=label, fill=C_RING_DIM,
                          font=("Courier New", 8, "bold"))
            c.create_text(192, y, anchor="ne", text=val,   fill=col,
                          font=("Courier New", 8, "bold"))
            self._draw_bar(c, 8, y+14, 184, 8, min(pct,100), col)
            y += 38

        c.create_text(8, y+4, anchor="nw",
                      text=f"UPTIME  {hh:02d}:{mm:02d}:{ss:02d}",
                      fill=C_RING_DIM, font=("Courier New", 8))

    def _draw_threat(self):
        c = self._threat_canvas
        c.delete("all")
        level = "MINIMAL"
        col   = "#00ff88"
        pct   = 8
        c.create_text(8, 8, anchor="nw", text=f"THREAT:  {level}",
                      fill=col, font=("Courier New", 9, "bold"))
        self._draw_bar(c, 8, 28, 184, 12, pct, col)
        c.create_text(8, 46, anchor="nw", text="PERIMETER: SECURE",
                      fill=C_RING_DIM, font=("Courier New", 8))

    # ── Module list ────────────────────────────────────────────────────────
    def _animate_modules(self):
        if not self._anim_running:
            return
        self._draw_modules()
        self.window.after(5000, self._animate_modules)

    def _draw_modules(self):
        c = self._mod_canvas
        c.delete("all")
        modules = [
            ("LLM BRAIN",      True),
            ("NEURAL TTS",     True),
            ("WAKE WORD",      True),
            ("FACE RECOG",     True),
            ("EMOTION SCAN",   True),
            ("OBJECT DETECT",  True),
            ("SMART HOME",     True),
            ("MUSIC/SPOTIFY",  True),
            ("SMART CALENDAR", True),
            ("EMAIL MANAGER",  True),
            ("PHYSICS SOLVER", True),
            ("VOICE NOTES",    True),
            ("NEWS BRIEFING",  True),
            ("LONG-TERM MEM",  True),
            ("F1 DASHBOARD",   True),
            ("WEB / FILES",    True),
        ]
        y = 10
        for name, active in modules:
            dot_col = "#00ff88" if active else C_WARN
            status  = "ONLINE" if active else "STANDBY"
            s_col   = "#00ff88" if active else C_WARN
            c.create_oval(8, y+2, 16, y+10, fill=dot_col, outline="")
            c.create_text(22,  y, anchor="nw", text=name,   fill=C_TEXT,
                          font=("Courier New", 8))
            c.create_text(192, y, anchor="ne", text=status, fill=s_col,
                          font=("Courier New", 8, "bold"))
            y += 22

    # ── Network bars ───────────────────────────────────────────────────────
    def _animate_network(self):
        if not self._anim_running:
            return
        self._draw_network()
        self.window.after(1500, self._animate_network)

    def _draw_network(self):
        c = self._net_canvas
        c.delete("all")
        n_bars = 20
        bar_w  = 8
        gap    = 2
        total  = n_bars * (bar_w + gap)
        ox     = (200 - total) // 2
        for i in range(n_bars):
            h = random.randint(6, 68)
            x = ox + i * (bar_w + gap)
            c.create_rectangle(x, 78-h, x+bar_w, 78,
                                fill=C_RING_DIM, outline="")
            # Highlight top 20%
            bright_h = max(2, h//5)
            c.create_rectangle(x, 78-h, x+bar_w, 78-h+bright_h,
                                fill=C_RING, outline="")
        c.create_text(4, 4, anchor="nw", text="NET I/O",
                      fill=C_RING_DIM, font=("Courier New", 7))

    # ── Cleanup ────────────────────────────────────────────────────────────
    def destroy(self):
        self._anim_running = False
        try:
            self.window.destroy()
        except Exception:
            pass
