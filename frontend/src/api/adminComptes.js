import { api } from './client.js'
import { chaineDeRequete } from './requete.js'

/** GET /admin/comptes : comptes par rôle puis par nom ; `role` et `q` (2 caractères au moins) facultatifs. */
export function listerComptes({ role, q } = {}, options) {
  return api.get(`/admin/comptes${chaineDeRequete({ role, q })}`, options)
}
/** Crée un compte secrétaire ou administrateur ; la réponse contient le mot de passe provisoire (RG02). */
export const creerCompte = (compte) => api.post('/admin/comptes', compte)
/** Change le rôle (secretaire ↔ admin) ou l'état (`actif`) d'un compte. */
export const modifierCompte = (id, champs) => api.patch(`/admin/comptes/${id}`, champs)
export const nouveauMotDePasse = (id) => api.post(`/admin/comptes/${id}/mot-de-passe-provisoire`)
