"""A small window to paste the key, because many terminals do not let you paste into a hidden field."""
from __future__ import annotations

import tkinter as tk


def ask(title: str = "Written vs. Done", note: str = "It is used for this run only and is not saved.", on_ready=None) -> str:
    """Returns what was typed or pasted; empty when the window is closed. The key stays in memory only."""
    window, result = tk.Tk(), []
    window.title(title)
    window.resizable(False, False)
    window.attributes("-topmost", True)
    frame = tk.Frame(window, padx=24, pady=20)
    frame.pack()
    font = ("Segoe UI", 11)
    tk.Label(frame, text="Paste your Gemini key", font=("Segoe UI", 14, "bold"), anchor="w").pack(fill="x")
    tk.Label(frame, text=note, font=font, anchor="w").pack(fill="x", pady=(2, 12))
    field = tk.Entry(frame, show="•", width=48, font=font)
    field.pack(fill="x", ipady=6)
    message = tk.Label(frame, text="", font=font, anchor="w", fg="#a3174a")
    message.pack(fill="x", pady=(6, 0))

    def paste() -> None:
        try:
            text = window.clipboard_get()
        except tk.TclError:
            message.config(text="The clipboard is empty. Copy the key first.")
            return
        field.delete(0, tk.END)
        field.insert(0, text.strip())
        message.config(text="")

    def start(_event=None) -> None:
        key = field.get().strip()
        if len(key) < 20 or " " in key:
            message.config(text="This does not look like a key. Copy it again from Google AI Studio.")
            return
        result.append(key)
        window.destroy()

    buttons = tk.Frame(frame)
    buttons.pack(fill="x", pady=(10, 0))
    tk.Button(buttons, text="Paste", font=font, width=12, command=paste).pack(side="left")
    tk.Button(buttons, text="Start", font=font, width=12, command=start).pack(side="right")
    window.bind("<Return>", start)
    window.after(150, lambda: (window.lift(), field.focus_force()))
    if on_ready:
        window.after(400, lambda: on_ready(field, start, message))
    window.mainloop()
    return result[0] if result else ""
