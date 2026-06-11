FROM python:3.12-slim

WORKDIR /code 

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY alembic ./alembic

CMD ["celery", "--app", "app.celery_app:app", "worker", "--loglevel", "INFO"]
