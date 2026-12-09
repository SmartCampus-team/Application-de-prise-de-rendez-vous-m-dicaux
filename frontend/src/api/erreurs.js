import { ErreurApi } from './client.js'

/**
 * Transforme une réponse 422 de FastAPI en messages par champ :
 * { detail: [{ loc: ['body', 'email'], msg: 'Value error, Adresse e-mail invalide.' }] }
 *   → { email: 'Adresse e-mail invalide.' }
 */
export function erreursParChamp(erreur) {
  if (!(erreur instanceof ErreurApi) || erreur.statut !== 422 || !Array.isArray(erreur.details?.detail)) return {}
  const erreurs = {}
  for (const { loc, msg } of erreur.details.detail) {
    const champ = loc?.[loc.length - 1]
    if (champ && !erreurs[champ]) erreurs[champ] = String(msg).replace(/^Value error, /, '')
  }
  return erreurs
}
