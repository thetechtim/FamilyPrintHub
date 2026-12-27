import json
import os
from pathlib import Path
import sys


def data_dir():
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    path = base / "FamilyPrintHub"
    path.mkdir(parents=True, exist_ok=True)
    return path


def read_json(path, default=None):
    if not path.exists():
        return default
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def write_json(path, value):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2), encoding="utf-8")
    temporary.replace(path)


def payload_dir():
    return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "payload"
