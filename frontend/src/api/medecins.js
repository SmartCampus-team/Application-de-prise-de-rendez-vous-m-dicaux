import { api } from './client.js'

/** GET /medecins : médecins actifs. `filtres` devient la chaîne de requête (?specialite=…&q=…). */
export function listerMedecins(filtres = {}, options) {
  const parametres = new URLSearchParams(Object.entries(filtres).filter(([, valeur]) => valeur))
  const requete = parametres.toString()
  return api.get(`/medecins${requete ? `?${requete}` : ''}`, options)
}

/** GET /specialites : spécialités actives, pour les tuiles et les filtres. */
export function listerSpecialites(options) {
  return api.get('/specialites', options)
}
