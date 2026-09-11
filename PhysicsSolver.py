"""
PhysicsSolver — Symbolic physics/math solver with LaTeX rendering.
Uses SymPy for computation, matplotlib for equation rendering in the HUD.

Commands:
  "solve <equation>"       "differentiate <expr>"
  "integrate <expr>"       "simplify <expr>"
  "calculate <expr>"       "what is <physics question>"
"""

import threading
import io
import re
from config import CFG


class PhysicsSolver:
    def __init__(self, gui, tts, brain=None):
        self.gui   = gui
        self.tts   = tts
        self.brain = brain

    def handle_command(self, command: str):
        threading.Thread(target=self._worker, args=(command,), daemon=True).start()

    def _worker(self, command: str):
        cmd = command.lower().strip()

        # Route to sympy for mathematical expressions
        if any(kw in cmd for kw in
               ("solve", "differentiate", "integrate", "simplify",
                "derivative", "integral", "factor", "expand")):
            self._sympy_solve(cmd)
        elif any(kw in cmd for kw in
                 ("calculate", "compute", "evaluate", "what is",
                  "convert", "wavelength", "frequency", "energy")):
            self._physics_compute(cmd)
        else:
            # Fall back to LLM for conceptual questions
            if self.brain:
                reply = self.brain.chat(command)
                self.tts.speak(reply)
            else:
                self.tts.speak("Physics solver: I need more context, sir.")

    # ── SymPy symbolic solver ─────────────────────────────────────────────

    def _sympy_solve(self, cmd: str):
        try:
            import sympy as sp
            from sympy.parsing.sympy_parser import (
                parse_expr, standard_transformations,
                implicit_multiplication_application
            )

            transforms = (standard_transformations +
                          (implicit_multiplication_application,))

            # Strip command keywords to get the expression
            expr_str = cmd
            for kw in ("solve", "differentiate", "integrate", "simplify",
                       "derivative of", "integral of", "factor", "expand",
                       "please", "sir", "jarvis"):
                expr_str = expr_str.replace(kw, "").strip()

            # Common substitutions for spoken math
            expr_str = (expr_str
                        .replace("^", "**")
                        .replace("squared", "**2")
                        .replace("cubed",   "**3")
                        .replace("sqrt",    "sqrt")
                        .replace("pi",      "pi")
                        .replace("x squared", "x**2"))

            x, y, z, t = sp.symbols("x y z t")
            local_dict  = {"x": x, "y": y, "z": z, "t": t,
                           "pi": sp.pi, "e": sp.E,
                           "sqrt": sp.sqrt, "sin": sp.sin,
                           "cos": sp.cos, "tan": sp.tan,
                           "exp": sp.exp, "log": sp.log}

            expr = parse_expr(expr_str, local_dict=local_dict,
                              transformations=transforms)

            if "differentiate" in cmd or "derivative" in cmd:
                result = sp.diff(expr, x)
                label  = "Derivative"
            elif "integrate" in cmd or "integral" in cmd:
                result = sp.integrate(expr, x)
                label  = "Integral"
            elif "simplify" in cmd:
                result = sp.simplify(expr)
                label  = "Simplified"
            elif "factor" in cmd:
                result = sp.factor(expr)
                label  = "Factored"
            elif "expand" in cmd:
                result = sp.expand(expr)
                label  = "Expanded"
            elif "solve" in cmd:
                result = sp.solve(expr, x)
                label  = "Solution"
            else:
                result = sp.simplify(expr)
                label  = "Result"

            result_str  = str(result)
            latex_str   = sp.latex(result)

            self.gui.write(f"{label}: {result_str}", tag="jarvis")
            self.tts.speak(f"The {label.lower()} is: {result_str}")
            self._render_latex(latex_str, label)

        except ImportError:
            self.tts.speak("SymPy not installed. Run: pip install sympy")
        except Exception as e:
            self.gui.write(f"Solver error: {e}", tag="system")
            if self.brain:
                reply = self.brain.chat(cmd)
                self.tts.speak(reply)
            else:
                self.tts.speak(f"Could not solve that expression, sir. {e}")

    # ── Physics constants & unit calculations ─────────────────────────────

    def _physics_compute(self, cmd: str):
        CONSTANTS = {
            "speed of light":    ("c", 3e8,      "m/s"),
            "planck":            ("h", 6.626e-34, "J·s"),
            "boltzmann":         ("k", 1.38e-23,  "J/K"),
            "avogadro":          ("Nₐ", 6.022e23, "mol⁻¹"),
            "gravitational":     ("G", 6.674e-11, "N·m²/kg²"),
            "electron charge":   ("e", 1.6e-19,   "C"),
            "electron mass":     ("mₑ", 9.109e-31,"kg"),
            "proton mass":       ("mₚ", 1.673e-27,"kg"),
        }

        for name, (sym, val, unit) in CONSTANTS.items():
            if name in cmd:
                self.tts.speak(
                    f"The {name} constant, {sym}, is {val:.3e} {unit}, sir."
                )
                self.gui.write(f"{sym} = {val:.3e} {unit}", tag="jarvis")
                return

        # Wavelength ↔ frequency ↔ energy conversions
        nums = re.findall(r"[\d.]+(?:e[+-]?\d+)?", cmd)
        if nums:
            val = float(nums[0])
            if "wavelength" in cmd or "nm" in cmd:
                wl_m  = val * 1e-9 if val > 1 else val
                freq  = 3e8 / wl_m
                energy= 6.626e-34 * freq
                self.tts.speak(
                    f"For wavelength {val} nm: frequency = {freq:.3e} Hz, "
                    f"photon energy = {energy:.3e} joules, sir."
                )
                self.gui.write(
                    f"λ={val}nm → f={freq:.3e}Hz, E={energy:.3e}J", tag="jarvis"
                )
                return
            if "frequency" in cmd or "hz" in cmd:
                freq  = val
                wl    = 3e8 / freq
                energy= 6.626e-34 * freq
                self.tts.speak(
                    f"For frequency {val:.2e} Hz: wavelength = {wl:.3e} m, "
                    f"photon energy = {energy:.3e} joules, sir."
                )
                return

        # Generic numeric expression evaluation
        try:
            expr_str = re.sub(r"[a-zA-Z,?]+", "", cmd).strip()
            if expr_str:
                result = eval(expr_str, {"__builtins__": {}},
                              {"pi": 3.14159, "e": 2.71828})
                self.tts.speak(f"The result is {result}, sir.")
                self.gui.write(f"= {result}", tag="jarvis")
                return
        except Exception:
            pass

        # Fall back to LLM
        if self.brain:
            reply = self.brain.chat(cmd)
            self.tts.speak(reply)

    # ── LaTeX renderer ────────────────────────────────────────────────────

    def _render_latex(self, latex_str: str, label: str):
        """Render LaTeX equation and display it in the GUI as a popup."""
        try:
            import matplotlib.pyplot as plt
            import matplotlib
            matplotlib.use("Agg")

            fig, ax = plt.subplots(figsize=(5, 1.5))
            fig.patch.set_facecolor("#000a0f")
            ax.set_facecolor("#000a0f")
            ax.axis("off")
            ax.text(
                0.5, 0.5,
                f"${latex_str}$",
                ha="center", va="center",
                fontsize=18, color="#00eaff",
                transform=ax.transAxes,
            )
            ax.set_title(label, color="#00c8ff", fontsize=10, pad=4)

            buf = io.BytesIO()
            plt.savefig(buf, format="png", bbox_inches="tight",
                        facecolor=fig.get_facecolor())
            plt.close(fig)
            buf.seek(0)

            # Show in a Tkinter popup window
            import tkinter as tk
            from PIL import Image, ImageTk

            def _show():
                win = tk.Toplevel()
                win.title("JARVIS — Equation")
                win.configure(bg="#000a0f")
                img   = Image.open(buf)
                photo = ImageTk.PhotoImage(img)
                lbl   = tk.Label(win, image=photo, bg="#000a0f")
                lbl.image = photo
                lbl.pack(padx=20, pady=20)

            self.gui.window.after(0, _show)

        except ImportError:
            pass   # matplotlib or Pillow not installed — silent skip
        except Exception as e:
            self.gui.write(f"LaTeX render error: {e}", tag="system")
