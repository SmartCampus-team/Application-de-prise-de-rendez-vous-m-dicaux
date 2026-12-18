import { api } from './client.js'

/** GET /secretariat/journal : dernières créations, modifications et annulations (T11). */
export function listerDernieresActions(limite = 20, options) {
  return api.get(`/secretariat/journal?limite=${limite}`, options)
}

/** GET /secretariat/rendez-vous/{id} : détail d'un rendez-vous et historique de ses actions (T11). */
export function lireRendezVousSecretariat(id, options) {
  return api.get(`/secretariat/rendez-vous/${id}`, options)
}

/** GET /secretariat/planning : un jour (AAAA-MM-JJ, aujourd'hui par défaut), une colonne par médecin (US21). */
export function lirePlanning({ date, specialite, medecin } = {}, options) {
  const parametres = new URLSearchParams({
    ...(date && { date }),
    ...(specialite && { specialite }),
    ...(medecin && { medecin }),
  })
  return api.get(`/secretariat/planning${parametres.size ? `?${parametres}` : ''}`, options)
}
