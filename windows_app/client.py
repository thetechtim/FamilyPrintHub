import sys
import tkinter as tk
from tkinter import messagebox, ttk
from urllib.parse import urlsplit
import webbrowser

from windows_app.common import data_dir, read_json, write_json


def server_url(value):
    value = value.strip()
    if "://" not in value:
        value = "http://" + value
    parsed = urlsplit(value)
    if parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Bitte eine gültige Serveradresse eingeben.")
    if parsed.path not in ("", "/") or parsed.query or parsed.fragment:
        raise ValueError("Bitte nur die Adresse und gegebenenfalls den Port eingeben.")
    _ = parsed.port
    return f"{parsed.scheme}://{parsed.netloc}/"


def main():
    root = tk.Tk()
    root.title("FamilyPrintHub")
    root.resizable(False, False)
    config_path = data_dir() / "client.json"
    try:
        config = read_json(config_path, {}) or {}
    except (OSError, ValueError):
        config = {}
    address = tk.StringVar(value=config.get("server", "http://127.0.0.1:8000"))
    frame = ttk.Frame(root, padding=22)
    frame.grid()
    ttk.Label(frame, text="FamilyPrintHub", font=("Segoe UI", 18, "bold")).grid(sticky="w")
    ttk.Label(frame, text="Adresse des FamilyPrintHub-Servers eingeben.").grid(sticky="w", pady=(8, 12))
    entry = ttk.Entry(frame, textvariable=address, width=48)
    entry.grid(sticky="ew")
    ttk.Label(frame, text="Beispiel: http://192.168.1.20:8000").grid(sticky="w", pady=(4, 12))

    def open_app():
        try:
            url = server_url(address.get())
            write_json(config_path, {"server": url})
            if not webbrowser.open(url):
                raise OSError("Der Browser konnte nicht geöffnet werden.")
        except (ValueError, OSError) as exc:
            messagebox.showerror("Verbindung", str(exc), parent=root)

    ttk.Button(frame, text="App im Browser öffnen", command=open_app).grid(sticky="e")
    root.bind("<Return>", lambda event: open_app())
    entry.focus_set()
    root.mainloop()


if __name__ == "__main__":
    main()
