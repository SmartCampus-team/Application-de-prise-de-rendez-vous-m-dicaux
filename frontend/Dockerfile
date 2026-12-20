# Site Atlas Santé pour la démonstration (T13) : construit par Node, servi par Caddy.
# Caddy obtient le certificat HTTPS et relaie /api vers l'API. Voir docs/deploiement.md.

FROM node:22-alpine AS construction
WORKDIR /site
COPY package.json package-lock.json ./
RUN npm ci --ignore-scripts
COPY . .
# Adresse de l'API vue du navigateur : même domaine, sous /api (pas de CORS à ouvrir)
ARG VITE_API_URL=/api
ENV VITE_API_URL=$VITE_API_URL
RUN npm run build

FROM caddy:2-alpine
COPY Caddyfile /etc/caddy/Caddyfile
COPY --from=construction /site/dist /srv
