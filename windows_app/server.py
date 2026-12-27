import logging
import os
import secrets
import socket
import sys
import threading
import tkinter as tk
from tkinter import messagebox, ttk
import webbrowser

from windows_app.common import data_dir, read_json, write_json


def local_addresses():
    try:
        addresses = socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError:
        addresses = []
    return list(dict.fromkeys(address for address in addresses if not address.startswith("127.")))


def stop_server(server):
    server.close()
    server.task_dispatcher.shutdown()


def main():
    directory = data_dir()
    if getattr(sys, "frozen", False):
        sys.stdout = sys.stderr = (directory / "server.log").open("a", encoding="utf-8", buffering=1)
    logging.basicConfig(level=logging.INFO)
    config_path = directory / "server.json"
    db_path = directory / "db.sqlite3"
    root = tk.Tk()
    root.title("FamilyPrintHub – Server")
    root.resizable(False, False)
    try:
        config = read_json(config_path)
    except (OSError, ValueError) as exc:
        messagebox.showerror("Server", f"Die Einstellungen konnten nicht gelesen werden: {exc}", parent=root)
        root.destroy()
        return
    first = config is None or not db_path.exists()
    if config is None:
        config = {"secret": secrets.token_hex(32), "family_code": secrets.token_hex(6).upper(), "port": 8000, "lan": True}
    port = tk.StringVar(value=str(config.get("port", 8000)))
    lan = tk.BooleanVar(value=config.get("lan", True))
    username = tk.StringVar(value="admin")
    password = tk.StringVar()
    confirmation = tk.StringVar()
    status = tk.StringVar(value="Bitte die Einrichtung abschließen." if first else "Server wird gestartet …")
    server = None
    frame = ttk.Frame(root, padding=22)
    frame.grid(sticky="nsew")
    ttk.Label(frame, text="FamilyPrintHub Server", font=("Segoe UI", 17, "bold")).grid(row=0, column=0, columnspan=2, sticky="w")
    ttk.Label(frame, text="Dieses Fenster während des Betriebs geöffnet lassen.").grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 14))
    ttk.Label(frame, text="Port").grid(row=2, column=0, sticky="w")
    port_entry = ttk.Entry(frame, textvariable=port, width=12)
    port_entry.grid(row=2, column=1, sticky="w")
    lan_box = ttk.Checkbutton(frame, text="Im lokalen Netzwerk erreichbar", variable=lan)
    lan_box.grid(row=3, column=0, columnspan=2, sticky="w", pady=6)
    fields = []
    if first:
        for row, label, variable, mask in [
            (4, "Administrator", username, False), (5, "Passwort", password, True),
            (6, "Passwort wiederholen", confirmation, True),
        ]:
            ttk.Label(frame, text=label).grid(row=row, column=0, sticky="w", pady=3)
            field = ttk.Entry(frame, textvariable=variable, show="*" if mask else "", width=28)
            field.grid(row=row, column=1, sticky="ew", pady=3)
            fields.append(field)
    ttk.Label(frame, textvariable=status, wraplength=430, justify="left").grid(row=7, column=0, columnspan=2, sticky="w", pady=12)
    actions = ttk.Frame(frame)
    actions.grid(row=8, column=0, columnspan=2, sticky="e")
    open_button = ttk.Button(actions, text="App öffnen", state="disabled")
    open_button.pack(side="left", padx=4)
    copy_button = ttk.Button(actions, text="Familiencode kopieren", state="disabled")
    copy_button.pack(side="left", padx=4)

    def start():
        nonlocal server
        try:
            number = int(port.get())
            if not 1024 <= number <= 65535:
                raise ValueError("Bitte einen Port zwischen 1024 und 65535 wählen.")
            if first and (not username.get().strip() or not password.get() or password.get() != confirmation.get()):
                raise ValueError("Bitte einen Namen und zwei übereinstimmende Passwörter eingeben.")
            status.set("Datenbank wird vorbereitet …")
            root.update_idletasks()
            hosts = ["localhost", "127.0.0.1", "[::1]", socket.gethostname(), *local_addresses()]
            os.environ["DJANGO_SETTINGS_MODULE"] = "familyprint.settings"
            os.environ["DATABASE_PATH"] = str(db_path)
            os.environ["DJANGO_SECRET_KEY"] = config["secret"]
            os.environ["FAMILY_CODE"] = config["family_code"]
            os.environ["DJANGO_ALLOWED_HOSTS"] = ",".join(hosts)
            import django
            django.setup()
            from django.core.management import call_command
            from django.contrib.auth import get_user_model
            from django.contrib.auth.password_validation import validate_password
            from django.core.exceptions import ValidationError
            call_command("migrate", interactive=False, verbosity=0)
            if not get_user_model().objects.filter(is_superuser=True, is_active=True).exists():
                user = get_user_model()(username=username.get().strip())
                try:
                    validate_password(password.get(), user)
                except ValidationError as exc:
                    raise ValueError(" ".join(exc.messages)) from exc
                if not user.username or not password.get() or password.get() != confirmation.get():
                    raise ValueError("Bitte ein Administratorkonto mit übereinstimmenden Passwörtern anlegen.")
                user.set_password(password.get())
                user.is_staff = user.is_superuser = True
                user.save()
            from familyprint.wsgi import application
            from waitress import create_server
            server = create_server(application, host="0.0.0.0" if lan.get() else "127.0.0.1", port=number, threads=4)
            config.update(port=number, lan=lan.get())
            write_json(config_path, config)
            threading.Thread(target=server.run, daemon=True).start()
            address = f"http://127.0.0.1:{number}/"
            network = "\n".join(f"http://{ip}:{number}/" for ip in local_addresses()) if lan.get() else ""
            status.set(f"Server läuft.\nLokal: {address}" + (f"\nNetzwerk:\n{network}" if network else "") + f"\nFamiliencode: {config['family_code']}")
            open_button.configure(state="normal", command=lambda: webbrowser.open(address))

            def copy_code():
                root.clipboard_clear()
                root.clipboard_append(config["family_code"])

            copy_button.configure(state="normal", command=copy_code)
            for widget in [port_entry, lan_box, start_button, *fields]:
                widget.configure(state="disabled")
        except Exception as exc:
            logging.exception("Serverstart fehlgeschlagen")
            if server is not None:
                stop_server(server)
                server = None
            status.set("Server konnte nicht gestartet werden.")
            messagebox.showerror("Server", str(exc), parent=root)

    start_button = ttk.Button(actions, text="Server starten", command=start)
    start_button.pack(side="left", padx=4)

    def close():
        if server is not None:
            stop_server(server)
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", close)
    if not first:
        root.after(150, start)
    root.mainloop()


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--self-test":
        from windows_app.selftest import run
        sys.exit(run(sys.argv[2]))
    main()
