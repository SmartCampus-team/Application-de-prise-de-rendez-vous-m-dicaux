"""En-têtes de sécurité HTTP ajoutés à toutes les réponses de l'API (T10, BNF03).

- nosniff : le navigateur respecte le type annoncé (application/json) et n'interprète jamais une réponse
  comme du HTML ou du JavaScript ;
- DENY et frame-ancestors : l'API ne peut pas être affichée dans un cadre (clickjacking) ;
- Content-Security-Policy « default-src 'none' » : une réponse de l'API ne charge rien et n'exécute rien.
  La documentation (/docs, /redoc) en est exemptée, car Swagger UI charge ses scripts ;
- Cache-Control « no-store » sur les réponses à une requête connectée : les données personnelles et de
  santé ne restent pas dans le cache du navigateur ;
- HSTS en démonstration seulement, quand l'API est servie en HTTPS (T13).
"""

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

PAGES_DE_DOCUMENTATION = ("/docs", "/redoc", "/openapi.json")

ENTETES_COMMUNS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Cross-Origin-Opener-Policy": "same-origin",
}
POLITIQUE_DE_CONTENU = "default-src 'none'; frame-ancestors 'none'"
HSTS = "max-age=31536000; includeSubDomains"


def entetes_de_securite(chemin: str, connecte: bool, https: bool) -> dict[str, str]:
    entetes = dict(ENTETES_COMMUNS)
    if not chemin.startswith(PAGES_DE_DOCUMENTATION):
        entetes["Content-Security-Policy"] = POLITIQUE_DE_CONTENU
    if connecte:
        entetes["Cache-Control"] = "no-store"
    if https:
        entetes["Strict-Transport-Security"] = HSTS
    return entetes


class EntetesDeSecurite:
    """Middleware ASGI : complète les en-têtes de chaque réponse, y compris les erreurs et le CORS."""

    def __init__(self, app: ASGIApp, https: bool = False) -> None:
        self.app = app
        self.https = https

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        connecte = any(nom == b"authorization" for nom, _ in scope["headers"])
        entetes = entetes_de_securite(scope["path"], connecte, self.https)

        async def envoyer(message: Message) -> None:
            if message["type"] == "http.response.start":
                reponse = MutableHeaders(scope=message)
                for nom, valeur in entetes.items():
                    reponse[nom] = valeur
            await send(message)

        await self.app(scope, receive, envoyer)
