import { api } from './client.js'

/** GET /medecins/{id} : fiche du médecin, jours de consultation, durée de créneau. */
export function lireMedecin(id, options) {
  return api.get(`/medecins/${id}`, options)
}

/** GET /medecins/{id}/creneaux?date=AAAA-MM-JJ : créneaux libres du jour (aujourd'hui si date absente). */
export function lireCreneaux(id, date, options) {
  return api.get(`/medecins/${id}/creneaux${date ? `?date=${date}` : ''}`, options)
}
