import ast
import operator
import tkinter as tk
from tkinter import ttk


# Only these arithmetic operations are allowed in calculator expressions.
_ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def calculate_expression(expression):
    """Safely evaluate a basic arithmetic expression without using eval()."""
    try:
        tree = ast.parse(expression, mode="eval")
    except (SyntaxError, ValueError):
        raise ValueError("Enter a valid calculation.")

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPERATORS:
            left = evaluate(node.left)
            right = evaluate(node.right)
            if isinstance(node.op, ast.Div) and right == 0:
                raise ZeroDivisionError("Cannot divide by zero.")
            return _ALLOWED_OPERATORS[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPERATORS:
            return _ALLOWED_OPERATORS[type(node.op)](evaluate(node.operand))

        raise ValueError("Only basic arithmetic is supported.")

    result = evaluate(tree)
    if isinstance(result, float):
        if not (float("-inf") < result < float("inf")):
            raise ValueError("The result is too large.")
        if result.is_integer():
            return str(int(result))
        return f"{result:.10g}"
    return str(result)


class CalculatorApp:
    BG = "#F3F5FB"
    PANEL = "#FFFFFF"
    DISPLAY = "#182235"
    TEXT = "#243047"
    MUTED = "#7B879B"
    ACCENT = "#5865D9"
    ACCENT_HOVER = "#4652C4"
    OPERATOR = "#E9ECFF"
    DANGER = "#FFE8EA"
    BORDER = "#E5E9F2"

    def __init__(self, root):
        self.root = root
        self.root.title("Calculator")
        self.root.geometry("390x590")
        self.root.minsize(330, 510)
        self.root.configure(bg=self.BG)

        self.expression = tk.StringVar()
        self.status = tk.StringVar(value="Ready")
        self.just_calculated = False

        self._configure_styles()
        self._build_interface()
        self._bind_keyboard()

    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "App.TFrame",
            background=self.BG
        )

    def _build_interface(self):
        outer = tk.Frame(self.root, bg=self.BG, padx=20, pady=20)
        outer.pack(fill="both", expand=True)

        header = tk.Frame(outer, bg=self.BG)
        header.pack(fill="x", pady=(0, 16))

        tk.Label(
            header, text="CALCULATOR", bg=self.BG, fg=self.TEXT,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w")

        tk.Label(
            header, text="Simple • Fast • Accurate", bg=self.BG,
            fg=self.MUTED, font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(3, 0))

        display_card = tk.Frame(
            outer, bg=self.PANEL, highlightthickness=1,
            highlightbackground=self.BORDER, padx=16, pady=16
        )
        display_card.pack(fill="x", pady=(0, 16))

        tk.Label(
            display_card, text="YOUR CALCULATION", bg=self.PANEL,
            fg=self.MUTED, font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")

        self.display = tk.Entry(
            display_card, textvariable=self.expression,
            font=("Segoe UI", 27, "bold"), justify="right",
            bg=self.PANEL, fg=self.DISPLAY, relief="flat",
            bd=0, insertbackground=self.ACCENT
        )
        self.display.pack(fill="x", ipady=12, pady=(8, 4))
        self.display.focus_set()

        self.status_label = tk.Label(
            display_card, textvariable=self.status, bg=self.PANEL,
            fg=self.MUTED, font=("Segoe UI", 9), anchor="e"
        )
        self.status_label.pack(fill="x")

        keypad = tk.Frame(outer, bg=self.BG)
        keypad.pack(fill="both", expand=True)

        for column in range(4):
            keypad.columnconfigure(column, weight=1, uniform="column")
        for row in range(5):
            keypad.rowconfigure(row, weight=1, uniform="row")

        buttons = [
            ("AC", 0, 0, "danger"), ("⌫", 0, 1, "utility"),
            ("÷", 0, 2, "operator"), ("×", 0, 3, "operator"),
            ("7", 1, 0, "number"), ("8", 1, 1, "number"),
            ("9", 1, 2, "number"), ("−", 1, 3, "operator"),
            ("4", 2, 0, "number"), ("5", 2, 1, "number"),
            ("6", 2, 2, "number"), ("+", 2, 3, "operator"),
            ("1", 3, 0, "number"), ("2", 3, 1, "number"),
            ("3", 3, 2, "number"), ("=", 3, 3, "equals"),
            (".", 4, 1, "number"),
        ]

        for label, row, column, kind in buttons:
            if label == "=":
                self._make_button(
                    keypad, label, kind,
                    lambda: self._calculate(), row, column,
                    rowspan=2
                )
            else:
                self._make_button(
                    keypad, label, kind,
                    lambda value=label: self._button_action(value),
                    row, column
                )

        # Zero spans two columns for a balanced keypad.
        self._make_button(
            keypad, "0", "number",
            lambda: self._button_action("0"), 4, 0,
            columnspan=1
        )

        footer = tk.Label(
            outer, text="Keyboard supported  •  Enter = Calculate  •  Esc = Clear",
            bg=self.BG, fg=self.MUTED, font=("Segoe UI", 8)
        )
        footer.pack(pady=(12, 0))

    def _make_button(self, parent, label, kind, command, row, column,
                     rowspan=1, columnspan=1):
        colours = {
            "number": (self.PANEL, self.TEXT, self.BORDER),
            "operator": (self.OPERATOR, self.ACCENT, self.OPERATOR),
            "utility": ("#EEF1F7", self.TEXT, "#EEF1F7"),
            "danger": (self.DANGER, "#D94B5B", self.DANGER),
            "equals": (self.ACCENT, "#FFFFFF", self.ACCENT),
        }
        background, foreground, border = colours[kind]
        button = tk.Button(
            parent, text=label, command=command,
            bg=background, fg=foreground, activebackground=(
                self.ACCENT_HOVER if kind == "equals" else background
            ),
            activeforeground=foreground, relief="flat",
            bd=0, highlightthickness=1, highlightbackground=border,
            font=("Segoe UI", 16, "bold" if kind != "number" else "normal"),
            cursor="hand2"
        )
        button.grid(
            row=row, column=column, rowspan=rowspan, columnspan=columnspan,
            sticky="nsew", padx=5, pady=5, ipadx=3, ipady=8
        )

    def _button_action(self, value):

        
        if value == "AC":
            self._clear()
            return

        if value == "⌫":
            self._backspace()
            return
        
        current = self.expression.get()


        if value in ("÷", "×", "−", "+"):
            value = {
                "÷": "/",
                "×": "*",
                "−": "-",
                "+": "+"
            }[value]

        if value.isdigit():
            if self.just_calculated:
                current = ""
            self.just_calculated = False
            self.status.set("Ready")
            self.expression.set(current + value)
            return

        if value == ".":
            if self.just_calculated:
                current = ""
            self.just_calculated = False
            # Do not allow more than one decimal point in the current number.
            current_number = current.replace("+", " ").replace("-", " ")
            current_number = current_number.replace("*", " ").replace("/", " ")
            if "." in current_number.split()[-1] if current_number.split() else False:
                return
            self.status.set("Ready")
            self.expression.set(current + value)
            return

        if value in ("+", "-", "*", "/"):
            self.just_calculated = False
            self.status.set("Ready")
            if not current and value != "-":
                return
            if current and current[-1] in "+-*/":
                current = current[:-1]
            self.expression.set(current + value)

    def _calculate(self):
        expression = self.expression.get().strip()
        if not expression:
            self.status.set("Please enter a calculation.")
            return
        if expression[-1] in "+-*/.":
            self.status.set("Complete the calculation first.")
            return

        try:
            result = calculate_expression(expression)
            self.expression.set(result)
            self.status.set("Calculation successful")
            self.just_calculated = True
        except ZeroDivisionError:
            self.status.set("Cannot divide by zero.")
            self.just_calculated = False
        except (ValueError, OverflowError):
            self.status.set("Invalid calculation. Please try again.")
            self.just_calculated = False

    def _clear(self):
        self.expression.set("")
        self.status.set("Ready")
        self.just_calculated = False

    def _backspace(self):
        current = self.expression.get()
        self.expression.set(current[:-1])
        self.status.set("Ready")
        self.just_calculated = False

    def _bind_keyboard(self):
        self.root.bind("<Return>", lambda event: self._calculate())
        self.root.bind("<KP_Enter>", lambda event: self._calculate())
        self.root.bind("<Escape>", lambda event: self._clear())
        self.root.bind("<BackSpace>", lambda event: self._backspace())

        def handle_key(event):
            char = event.char
            if char in "0123456789.+-*/":
                self._button_action(char)
                return "break"
            return None

        self.display.bind("<KeyPress>", handle_key)


if __name__ == "__main__":
    root = tk.Tk()
    app = CalculatorApp(root)
    root.mainloop()
