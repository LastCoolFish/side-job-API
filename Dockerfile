FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --uid 10001 --create-home api && mkdir logs && chown api logs
COPY app app
COPY alembic alembic
COPY alembic.ini .
COPY pytest.ini .
COPY tests tests
USER api
EXPOSE 8000
CMD ["python", "-m", "app.main"]
