# Image de l'API Atlas Santé pour la démonstration (T13).
# Construite par docker-compose.yml ; voir docs/deploiement.md.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Dépendances d'abord : cette couche reste en cache tant que requirements.txt ne change pas
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY alembic.ini .
COPY alembic ./alembic
COPY app ./app
COPY scripts ./scripts
COPY demarrer.sh /usr/local/bin/demarrer

# L'API ne tourne pas en root
RUN chmod 755 /usr/local/bin/demarrer && useradd --create-home --uid 10001 atlas
USER atlas

EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=30s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/sante', timeout=2)"]
CMD ["demarrer"]
