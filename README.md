# Calculator GUI

A desktop calculator built with Python and Tkinter for the Auspify Technologies internship Task 3.

## Features

- Addition, subtraction, multiplication and division
- Decimal number support
- Clear (AC) and backspace
- Keyboard support (Enter to calculate, Esc to clear, Backspace to delete)
- Input validation and understandable error messages
- Division-by-zero handling
- Safe arithmetic parsing without Python's `eval()`
- Responsive window sizing and a clean, centred interface

## Requirements

- Python 3.9 or newer
- Tkinter (usually included with Python)

No third-party packages are required.

## Run the project

1. Download or clone this repository.
2. Open a terminal inside the project folder.
3. Run:

   ```bash
   python app.py
   ```

If your system uses the Python launcher on Windows, you can also run:

```bash
py app.py
```

## Keyboard shortcuts

| Key | Action |
|---|---|
| `0`–`9` | Enter digits |
| `+`, `-`, `*`, `/` | Arithmetic operators |
| `.` | Decimal point |
| `Enter` | Calculate |
| `Backspace` | Delete last character |
| `Esc` | Clear |

## Project structure

```text
Calculator_GUI/
├── app.py
├── requirements.txt
├── README.md
└── screenshots/
```

## Note

This is a Python desktop GUI application built with Tkinter. It is not a browser-based website, so it does not require Flask, HTML, CSS or JavaScript.
