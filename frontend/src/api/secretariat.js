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

/** GET /secretariat/patients?q= : patients par nom, téléphone ou e-mail, 2 caractères au moins (US24). */
export function rechercherPatients(q, options) {
  return api.get(`/secretariat/patients?${new URLSearchParams({ q })}`, options)
}

/** GET /secretariat/patients/{id} : fiche du patient, rendez-vous à venir et historique (US24). */
export function lireFichePatient(id, options) {
  return api.get(`/secretariat/patients/${id}`, options)
}

/** POST /secretariat/patients : fiche d'un patient qui appelle, sans mot de passe (US22). */
export function creerFichePatient(fiche) {
  return api.post('/secretariat/patients', fiche)
}

/** POST /secretariat/rendez-vous : { patient_id, medecin_id, debut, motif }, jusqu'au début du créneau (US22). */
export function reserverPourUnPatient(demande) {
  return api.post('/secretariat/rendez-vous', demande)
}

/** GET /secretariat/medecins/{id}/creneaux : créneaux libres jusqu'au début du créneau, sans délai de 4 h (US23). */
export function lireCreneauxSecretariat(medecinId, date, options) {
  return api.get(`/secretariat/medecins/${medecinId}/creneaux${date ? `?date=${date}` : ''}`, options)
}

/** PATCH /secretariat/rendez-vous/{id}/annulation : renvoie le détail à jour, avec son journal (US23). */
export function annulerParLeSecretariat(id) {
  return api.patch(`/secretariat/rendez-vous/${id}/annulation`)
}

/** PATCH /secretariat/rendez-vous/{id}/creneau : même médecin, nouveau début (US23). */
export function deplacerParLeSecretariat(id, debut) {
  return api.patch(`/secretariat/rendez-vous/${id}/creneau`, { debut })
}
