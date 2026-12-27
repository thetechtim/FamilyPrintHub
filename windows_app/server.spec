from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

root = Path(SPECPATH).parent
packages = [
    "accounts", "printjobs", "django.contrib.admin", "django.contrib.auth",
    "django.contrib.contenttypes", "django.contrib.sessions", "django.contrib.messages",
    "django.contrib.staticfiles", "django.core.management.commands.migrate",
]
hidden = [module for package in packages for module in collect_submodules(package)]
hidden += [
    "windows_app.selftest",
    "familyprint.settings", "familyprint.urls", "familyprint.wsgi",
    "django.middleware.security", "django.middleware.common", "django.middleware.csrf",
    "django.contrib.sessions.middleware", "django.contrib.auth.middleware",
    "django.contrib.messages.middleware", "django.middleware.clickjacking",
    "django.contrib.sessions.backends.db", "django.contrib.auth.backends",
    "django.template.backends.django", "django.db.backends.sqlite3",
    "django.contrib.messages.storage.fallback", "django.contrib.staticfiles.storage",
    "whitenoise.middleware",
]
data = [(str(root / name), name) for name in ("templates", "static", "staticfiles")]
data += collect_data_files("django") + collect_data_files("tzdata")
a = Analysis([str(root / "windows_app" / "server.py")], pathex=[str(root)],
             binaries=[], datas=data, hiddenimports=hidden, hookspath=[], excludes=[])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="Server", console=False,
          debug=False, strip=False, upx=False)
