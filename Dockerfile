FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATABASE_PATH=/data/db.sqlite3
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python manage.py collectstatic --noinput
EXPOSE 8000
CMD ["sh", "-c", "python -c 'import os; from pathlib import Path; Path(os.environ[\"DATABASE_PATH\"]).parent.mkdir(parents=True, exist_ok=True)' && python manage.py migrate --noinput && gunicorn familyprint.wsgi:application --bind 0.0.0.0:8000 --workers 2"]
