/*
 * Client HTTP unique vers l'API FastAPI. Toutes les pages passent par lui :
 * adresse de l'API, délai maximal et messages d'erreur sont gérés à un seul endroit.
 *
 *   import { api, ErreurApi } from '../api/client.js'
 *   const etat = await api.get('/sante')
 *   await api.post('/auth/register', { email, mot_de_passe })
 *
 * Si une personne est connectée, son jeton est ajouté à chaque requête (en-tête Authorization).
 */

import { lireJeton, signalerSessionExpiree } from '../auth/session.js'

export const URL_API = (import.meta.env.VITE_API_URL ?? 'http://localhost:8000').replace(/\/+$/, '')

const DELAI_MAXIMAL_MS = 10_000

const MESSAGES_PAR_STATUT = {
  400: 'La demande est invalide.',
  401: 'Votre session a expiré. Reconnectez-vous.',
  403: "Vous n'avez pas accès à cette fonctionnalité.",
  404: "L'élément demandé est introuvable.",
  409: 'Cette action entre en conflit avec une donnée existante.',
  422: 'Certaines informations saisies sont invalides.',
  429: 'Trop de demandes. Patientez quelques instants.',
  500: 'Le serveur a rencontré une erreur. Réessayez plus tard.',
  503: 'Le service est momentanément indisponible.',
}

/** Erreur levée pour toute réponse en échec ; statut vaut 0 si le serveur n'a pas répondu. */
export class ErreurApi extends Error {
  constructor(message, { statut = 0, details = null } = {}) {
    super(message)
    this.name = 'ErreurApi'
    this.statut = statut
    this.details = details
  }

  get horsLigne() {
    return this.statut === 0
  }
}

async function lireCorps(reponse) {
  if (reponse.status === 204) return null
  const texte = await reponse.text()
  if (!texte) return null
  try {
    return JSON.parse(texte)
  } catch {
    return texte
  }
}

// FastAPI renvoie { detail: "message" } ou, pour une validation, { detail: [{ loc, msg }, …] }
function messageErreur(statut, corps) {
  const detail = corps && typeof corps === 'object' ? corps.detail : null
  if (typeof detail === 'string') return detail
  return MESSAGES_PAR_STATUT[statut] ?? `Erreur inattendue (code ${statut}).`
}

export async function requeteApi(chemin, { methode = 'GET', corps, entetes = {}, signal } = {}) {
  const controleur = new AbortController()
  const minuteur = setTimeout(() => controleur.abort(), DELAI_MAXIMAL_MS)
  const annulerSiDemande = () => controleur.abort()
  signal?.addEventListener('abort', annulerSiDemande)

  const jeton = lireJeton()
  let reponse
  try {
    reponse = await fetch(`${URL_API}${chemin}`, {
      method: methode,
      headers: {
        Accept: 'application/json',
        ...(corps !== undefined && { 'Content-Type': 'application/json' }),
        ...(jeton && { Authorization: `Bearer ${jeton}` }),
        ...entetes,
      },
      body: corps !== undefined ? JSON.stringify(corps) : undefined,
      signal: controleur.signal,
    })
  } catch (erreur) {
    if (signal?.aborted) throw erreur // annulation voulue par l'appelant (composant démonté…)
    const message = controleur.signal.aborted
      ? 'Le serveur met trop de temps à répondre. Réessayez.'
      : 'Impossible de joindre le serveur. Vérifiez votre connexion.'
    throw new ErreurApi(message, { statut: 0 })
  } finally {
    clearTimeout(minuteur)
    signal?.removeEventListener('abort', annulerSiDemande)
  }

  const contenu = await lireCorps(reponse)
  if (reponse.status === 401 && jeton) signalerSessionExpiree()
  if (!reponse.ok) {
    throw new ErreurApi(messageErreur(reponse.status, contenu), { statut: reponse.status, details: contenu })
  }
  return contenu
}

export const api = {
  get: (chemin, options) => requeteApi(chemin, { ...options, methode: 'GET' }),
  post: (chemin, corps, options) => requeteApi(chemin, { ...options, methode: 'POST', corps }),
  put: (chemin, corps, options) => requeteApi(chemin, { ...options, methode: 'PUT', corps }),
  patch: (chemin, corps, options) => requeteApi(chemin, { ...options, methode: 'PATCH', corps }),
  delete: (chemin, options) => requeteApi(chemin, { ...options, methode: 'DELETE' }),
}
