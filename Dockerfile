FROM python:3.13-slim AS app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATABASE_PATH=/data/db.sqlite3
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python manage.py collectstatic --noinput
EXPOSE 8000
CMD ["sh", "-c", "python -c 'import os; from pathlib import Path; Path(os.environ[\"DATABASE_PATH\"]).parent.mkdir(parents=True, exist_ok=True)' && python manage.py migrate --noinput && gunicorn familyprint.wsgi:application --bind 0.0.0.0:8000 --workers 2"]

FROM app AS all-in-one
RUN apt-get update && apt-get install -y --no-install-recommends nginx && rm -rf /var/lib/apt/lists/*
COPY nginx/standalone.conf /etc/nginx/sites-available/default
EXPOSE 80
CMD ["python", "container_start.py"]

FROM app AS web
