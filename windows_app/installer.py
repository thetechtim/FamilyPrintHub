import os
from pathlib import Path
import shutil
import subprocess
import tkinter as tk
from tkinter import messagebox, ttk

from windows_app.common import payload_dir


def install_dir():
    return Path(os.environ["LOCALAPPDATA"]) / "Programs" / "FamilyPrintHub"


def create_shortcuts(targets):
    menu = Path(os.environ["APPDATA"]) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "FamilyPrintHub"
    menu.mkdir(parents=True, exist_ok=True)
    script = (
        "$shell = New-Object -ComObject WScript.Shell; "
        "$link = $shell.CreateShortcut($env:FP_LINK); "
        "$link.TargetPath = $env:FP_TARGET; "
        "$link.WorkingDirectory = $env:FP_WORKDIR; $link.Save()"
    )
    for label, target in targets:
        env = os.environ.copy()
        env.update(FP_LINK=str(menu / (label + ".lnk")), FP_TARGET=str(target), FP_WORKDIR=str(target.parent))
        subprocess.run(["powershell.exe", "-NoProfile", "-Command", script], env=env,
                       check=True, creationflags=subprocess.CREATE_NO_WINDOW)


def main():
    root = tk.Tk()
    root.title("FamilyPrintHub – Installation")
    root.resizable(False, False)
    server = tk.BooleanVar(value=True)
    launch = tk.BooleanVar(value=True)
    status = tk.StringVar(value="Der Client wird immer installiert.")
    frame = ttk.Frame(root, padding=24)
    frame.grid()
    ttk.Label(frame, text="FamilyPrintHub installieren", font=("Segoe UI", 18, "bold")).grid(sticky="w")
    ttk.Label(frame, text="Wählt aus, ob dieser Rechner auch als Server dienen soll.").grid(sticky="w", pady=(8, 12))
    ttk.Checkbutton(frame, text="Server.exe mitinstallieren", variable=server).grid(sticky="w")
    ttk.Checkbutton(frame, text="Nach der Installation öffnen", variable=launch).grid(sticky="w", pady=6)
    ttk.Label(frame, textvariable=status, wraplength=410).grid(sticky="w", pady=12)

    def install():
        try:
            button.configure(state="disabled")
            status.set("Installation läuft …")
            root.update_idletasks()
            destination = install_dir()
            destination.mkdir(parents=True, exist_ok=True)
            names = ["FamilyPrintHub.exe"] + (["Server.exe"] if server.get() else [])
            targets = []
            for name in names:
                target = destination / name
                temporary = destination / (name + ".new")
                shutil.copy2(payload_dir() / name, temporary)
                temporary.replace(target)
                targets.append(("FamilyPrintHub" if name == "FamilyPrintHub.exe" else "FamilyPrintHub Server", target))
            try:
                create_shortcuts(targets)
            except (OSError, subprocess.SubprocessError) as exc:
                messagebox.showwarning("Startmenü", f"Die Startmenü-Verknüpfungen konnten nicht erstellt werden.\n{exc}", parent=root)
            status.set(f"Fertig. Installiert unter {destination}")
            if launch.get():
                subprocess.Popen([str(destination / ("Server.exe" if server.get() else "FamilyPrintHub.exe"))])
            messagebox.showinfo("FamilyPrintHub", "Die Installation ist abgeschlossen.", parent=root)
            root.destroy()
        except (OSError, subprocess.SubprocessError) as exc:
            status.set("Installation fehlgeschlagen.")
            messagebox.showerror("Installation", f"Bitte laufende FamilyPrintHub-Programme schließen und erneut versuchen.\n{exc}", parent=root)
            button.configure(state="normal")

    button = ttk.Button(frame, text="Installieren", command=install)
    button.grid(sticky="e")
    root.mainloop()


if __name__ == "__main__":
    main()
