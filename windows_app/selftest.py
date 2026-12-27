import json
import os
from pathlib import Path
import secrets
import tempfile
import threading
import traceback
from urllib.request import urlopen


def run(report_path):
    report = {"ok": False}
    try:
        with tempfile.TemporaryDirectory() as directory:
            os.environ["DJANGO_SETTINGS_MODULE"] = "familyprint.settings"
            os.environ["DATABASE_PATH"] = str(Path(directory) / "test.sqlite3")
            os.environ["DJANGO_SECRET_KEY"] = secrets.token_hex(32)
            os.environ["FAMILY_CODE"] = "TEST"
            os.environ["DJANGO_ALLOWED_HOSTS"] = "localhost,127.0.0.1,testserver"
            import django
            django.setup()
            from django.core.management import call_command
            from django.contrib.auth import get_user_model
            from django.db import connections
            from django.test import Client
            from printjobs.models import PrintJob
            call_command("migrate", interactive=False, verbosity=0)
            user = get_user_model().objects.create_user(username="test", password="Testpasswort!42")
            PrintJob.objects.create(title="Windows-Test", requester=user)
            client = Client()
            assert client.get("/anmelden/").status_code == 200
            client.force_login(user)
            response = client.get("/")
            assert response.status_code == 200 and b"Windows-Test" in response.content
            assert client.get("/static/app.css").status_code == 200
            from familyprint.wsgi import application
            from waitress import create_server
            server = create_server(application, host="127.0.0.1", port=0, threads=2)
            thread = threading.Thread(target=server.run, daemon=True)
            thread.start()
            try:
                with urlopen(f"http://127.0.0.1:{server.effective_port}/anmelden/", timeout=10) as response:
                    assert response.status == 200
            finally:
                server.close()
                server.task_dispatcher.shutdown()
                thread.join(timeout=2)
            connections.close_all()
            report["ok"] = True
    except Exception:
        report["error"] = traceback.format_exc()
    Path(report_path).write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0 if report["ok"] else 1
