import { api } from './client.js'

/** POST /rendez-vous : réserve le créneau `debut` (AAAA-MM-JJTHH:MM:SS) chez le médecin, avec un motif (US10). */
export function reserver({ medecinId, debut, motif }, options) {
  return api.post('/rendez-vous', { medecin_id: Number(medecinId), debut, motif }, options)
}

/** GET /moi/rendez-vous/{id} : un rendez-vous du patient connecté (404 s'il est à un autre patient). */
export function lireMonRendezVous(id, options) {
  return api.get(`/moi/rendez-vous/${id}`, options)
}

/** GET /moi/rendez-vous?periode=a_venir : rendez-vous du patient connecté (US13). `limite` : 1 pour l'accueil. */
export function listerMesRendezVous(periode, { limite, ...options } = {}) {
  const parametres = new URLSearchParams({ periode, ...(limite && { limite: String(limite) }) })
  return api.get(`/moi/rendez-vous?${parametres}`, options)
}

/** PATCH /rendez-vous/{id}/annulation : annule un rendez-vous du patient (US15, RG08). */
export function annulerRendezVous(id, options) {
  return api.patch(`/rendez-vous/${id}/annulation`, undefined, options)
}

/** PATCH /rendez-vous/{id}/creneau : déplace un rendez-vous sur un autre créneau du même médecin (US16). */
export function deplacerRendezVous(id, debut, options) {
  return api.patch(`/rendez-vous/${id}/creneau`, { debut }, options)
}
