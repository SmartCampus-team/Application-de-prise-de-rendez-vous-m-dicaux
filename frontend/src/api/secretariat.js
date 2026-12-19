import { api } from './client.js'

/** GET /secretariat/journal : dernières créations, modifications et annulations (T11). */
export function listerDernieresActions(limite = 20, options) {
  return api.get(`/secretariat/journal?limite=${limite}`, options)
}

/** GET /secretariat/rendez-vous/{id} : détail d'un rendez-vous et historique de ses actions (T11). */
export function lireRendezVousSecretariat(id, options) {
  return api.get(`/secretariat/rendez-vous/${id}`, options)
}
