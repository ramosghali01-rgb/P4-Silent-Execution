"""Calculatrice Python fonctionnelle qui déclenche la simulation fictive à la demande.

Usage : python calculator.py
"""

import ast
import operator
import os
import tkinter as tk
from tkinter import messagebox, ttk

from journal import ACTION_LABELS, ID_LABELS, export_journal
from profile_sim import load_scenario
from silent_execution import SCENARIO_ERRORS, describe_error, run_simulation

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
SCENARIO_DIR = os.path.join(PROJECT_DIR, "scenarios")

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def _evaluate(node):
    """Évalue uniquement des nombres, + - * / et des parenthèses (pas de eval)."""
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_evaluate(node.left), _evaluate(node.right))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -_evaluate(node.operand)
    raise ValueError("expression non autorisée")


def calculate(expression: str) -> str:
    """Calcule une expression et retourne le résultat sous forme de texte."""
    try:
        tree = ast.parse(expression, mode="eval")
        value = _evaluate(tree.body)
    except ZeroDivisionError:
        return "Erreur : division par zéro"
    except (SyntaxError, ValueError):
        return "Erreur : expression invalide"
    except (OverflowError, RecursionError):
        return "Erreur : calcul trop grand"
    if isinstance(value, float):
        value = round(value, 10)
        if value.is_integer():
            value = int(value)
    return str(value)


# Palette de l'interface
BG = "#eef1f6"
CARD = "#ffffff"
INK = "#172033"
MUTED = "#5d6880"
BODY = "#1f2a44"
KEY = "#33405f"
ACCENT = "#4f5bd5"
DANGER = "#c2384a"
OK = "#1f8a5f"

FONT = "Segoe UI"
MONO = "Consolas"

ROW_COLORS = {"blocage": "#fbe9ec", "restauration": "#e5f5ee"}


class CalculatorApp:
    """Interface Tkinter : calculatrice à gauche, simulation fictive à droite."""

    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Calculatrice | P4 Silent Execution (simulation fictive)")
        root.configure(bg=BG)

        self.display = tk.StringVar(value="")
        self._build_calculator()
        self._build_simulation()
        root.columnconfigure(1, weight=1)
        root.rowconfigure(0, weight=1)

    # ---------- Construction de l'interface ----------

    def _button(self, parent, text, color, command, size=15, fg="white"):
        return tk.Button(parent, text=text, command=command, bg=color, fg=fg,
                         activebackground=ACCENT, activeforeground="white",
                         font=(FONT, size, "bold"), relief="flat", bd=0,
                         cursor="hand2")

    def _build_calculator(self) -> None:
        panel = tk.Frame(self.root, bg=BODY, padx=16, pady=16)
        panel.grid(row=0, column=0, sticky="ns")

        tk.Label(panel, text="Calculatrice", bg=BODY, fg="white",
                 font=(FONT, 16, "bold")).grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 10))

        self.entry = tk.Entry(panel, textvariable=self.display, width=15,
                              justify="right", relief="flat", bg="#dfe8dc",
                              fg=INK, font=(MONO, 24))
        self.entry.grid(row=1, column=0, columnspan=4, sticky="ew",
                        ipady=14, pady=(0, 12))

        rows = [
            ("C", "(", ")", "<"),
            ("7", "8", "9", "/"),
            ("4", "5", "6", "*"),
            ("1", "2", "3", "-"),
            ("0", ".", "=", "+"),
        ]
        # Texte affiché sur la touche ; la valeur envoyée reste inchangée.
        symbols = {"/": "÷", "*": "×", "-": "−", "<": "⌫"}
        colors = {"C": DANGER, "=": ACCENT, "<": "#56648a", "(": "#56648a",
                  ")": "#56648a", "/": "#56648a", "*": "#56648a",
                  "-": "#56648a", "+": "#56648a"}
        for r, row in enumerate(rows, start=2):
            panel.rowconfigure(r, minsize=62)
            for c, label in enumerate(row):
                panel.columnconfigure(c, minsize=66)
                self._button(panel, symbols.get(label, label),
                             colors.get(label, KEY),
                             lambda value=label: self.press(value)
                             ).grid(row=r, column=c, sticky="nsew",
                                    padx=3, pady=3)

    def _build_simulation(self) -> None:
        panel = tk.Frame(self.root, bg=BG, padx=18, pady=16)
        panel.grid(row=0, column=1, sticky="nsew")
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(5, weight=1)

        tk.Label(panel, text="Simulation d'un rançongiciel", bg=BG, fg=INK,
                 font=(FONT, 18, "bold")).grid(row=0, column=0, sticky="w")
        tk.Label(panel, text="Données inventées, traitées uniquement en mémoire. "
                 "Aucun fichier réel n'est chiffré.", bg=BG, fg=MUTED,
                 font=(FONT, 10)).grid(row=1, column=0, sticky="w")

        bar = tk.Frame(panel, bg=BG)
        bar.grid(row=2, column=0, sticky="ew", pady=12)
        scenarios = sorted(f for f in os.listdir(SCENARIO_DIR)
                           if f.endswith(".json")) or [""]
        self.scenario = tk.StringVar(value=scenarios[0])
        tk.Label(bar, text="Scénario", bg=BG, fg=INK,
                 font=(FONT, 11)).pack(side="left", padx=(0, 8))
        ttk.Combobox(bar, textvariable=self.scenario, values=scenarios,
                     state="readonly", width=24,
                     font=(FONT, 11)).pack(side="left")
        self._button(bar, "Lancer la simulation", DANGER,
                     self.launch_simulation, size=11
                     ).pack(side="left", padx=12, ipadx=12, ipady=4)

        cards = tk.Frame(panel, bg=BG)
        cards.grid(row=3, column=0, sticky="ew")
        self.counters = []
        titles = (("Avant l'incident", INK), ("Pendant l'incident", DANGER),
                  ("Après restauration", OK))
        for column, (title, color) in enumerate(titles):
            cards.columnconfigure(column, weight=1, uniform="card")
            card = tk.Frame(cards, bg=CARD, padx=14, pady=8)
            card.grid(row=0, column=column, sticky="nsew",
                      padx=(0 if column == 0 else 8, 0))
            tk.Label(card, text=title, bg=CARD, fg=color,
                     font=(FONT, 11, "bold")).pack(anchor="w")
            value = tk.Label(card, text="–", bg=CARD, fg=INK,
                             font=(FONT, 22, "bold"))
            value.pack(anchor="w")
            detail = tk.Label(card, text="fichiers bloqués", bg=CARD, fg=MUTED,
                              font=(FONT, 10))
            detail.pack(anchor="w")
            self.counters.append((value, detail))

        self.summary = tk.Label(
            panel, bg=BG, fg=INK, font=(FONT, 10), justify="left", anchor="w",
            text="Choisissez un scénario, puis cliquez sur « Lancer la simulation ».")
        self.summary.grid(row=4, column=0, sticky="ew", pady=10)

        table = tk.Frame(panel, bg=CARD)
        table.grid(row=5, column=0, sticky="nsew")
        table.columnconfigure(0, weight=1)
        table.rowconfigure(0, weight=1)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", font=(FONT, 10), rowheight=24,
                        background=CARD, fieldbackground=CARD, foreground=INK)
        style.configure("Treeview.Heading", font=(FONT, 10, "bold"))

        columns = (("time", "Heure", 100), ("action", "Action", 130),
                   ("item", "Élément", 100), ("result", "Résultat", 310))
        self.table = ttk.Treeview(table, show="headings", height=12,
                                  columns=[c[0] for c in columns])
        for key, title, width in columns:
            self.table.heading(key, text=title, anchor="w")
            self.table.column(key, width=width, stretch=key == "result")
        for action, color in ROW_COLORS.items():
            self.table.tag_configure(action, background=color)
        scroll = ttk.Scrollbar(table, command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")

    # ---------- Actions ----------

    def press(self, value: str) -> None:
        current = self.display.get()
        if current.startswith("Erreur"):
            current = ""
        if value == "C":
            self.display.set("")
        elif value == "<":
            self.display.set(current[:-1])
        elif value == "=":
            self.display.set(calculate(current))
        else:
            self.display.set(current + value)
        # Les messages d'erreur sont plus longs : on réduit la police.
        is_error = self.display.get().startswith("Erreur")
        self.entry.configure(font=(MONO, 11 if is_error else 24),
                             fg=DANGER if is_error else INK)

    def launch_simulation(self) -> None:
        name = self.scenario.get()
        path = os.path.join(SCENARIO_DIR, name)
        base_name = os.path.splitext(name)[0]
        export_path = os.path.join(PROJECT_DIR, f"journal_{base_name}.csv")
        try:
            result = run_simulation(load_scenario(path))
            export_journal(result["journal"], export_path)
        except SCENARIO_ERRORS as error:
            messagebox.showerror("Simulation impossible", describe_error(error))
            return
        self.show_result(result, os.path.basename(export_path))

    def show_result(self, result: dict, export_name: str) -> None:
        total = result["total_files"]
        stages = ("before", "after_incident", "after_restore")
        for (value, detail), stage in zip(self.counters, stages):
            blocked = result[stage]
            value.configure(text=f"{blocked} / {total}")
            detail.configure(text=f"bloqués, {total - blocked} disponibles")

        parts = []
        for category, number in result["counts"].items():
            note = " (absente)" if category in result["missing"] else ""
            parts.append(f"{ID_LABELS[category]} : {number}{note}")
        restored = "oui" if result["restored_ok"] else "NON"
        self.summary.configure(text=(
            f"{result['name']}\n"
            f"Entrées lues dans le profil fictif  →  {',   '.join(parts)}\n"
            f"Retour à l'état initial : {restored}.  "
            f"Journal exporté : {export_name}"))

        self.table.delete(*self.table.get_children())
        for event in result["journal"]:
            self.table.insert("", tk.END, tags=(event["action"],), values=(
                event["time"][11:],
                ACTION_LABELS.get(event["action"], event["action"]),
                ID_LABELS.get(event["file_id"], event["file_id"]),
                event["result"]))


def main() -> None:
    root = tk.Tk()
    CalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
