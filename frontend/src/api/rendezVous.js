import { api } from './client.js'

/** POST /rendez-vous : réserve le créneau `debut` (AAAA-MM-JJTHH:MM:SS) chez le médecin, avec un motif (US10). */
export function reserver({ medecinId, debut, motif }, options) {
  return api.post('/rendez-vous', { medecin_id: Number(medecinId), debut, motif }, options)
}

/** GET /moi/rendez-vous/{id} : un rendez-vous du patient connecté (404 s'il est à un autre patient). */
export function lireMonRendezVous(id, options) {
  return api.get(`/moi/rendez-vous/${id}`, options)
}
