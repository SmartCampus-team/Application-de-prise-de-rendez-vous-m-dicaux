#!/bin/sh
# Démarrage de l'API dans son conteneur (T13) : schéma à jour, données fictives au premier lancement, puis uvicorn.
set -e

alembic upgrade head

if [ "${CHARGER_DONNEES_FICTIVES:-oui}" = "oui" ]; then
  python -m scripts.donnees_fictives  # ne fait rien si la base contient déjà des données
fi

# Derrière Caddy : l'API est publiée sous /api (documentation : https://<domaine>/api/docs),
# et les en-têtes X-Forwarded-* de Caddy donnent le vrai schéma (https) et l'adresse du visiteur.
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --root-path /api \
  --proxy-headers --forwarded-allow-ips "${IPS_DU_PROXY:-*}"
