import { api } from './client.js'

/** Médecins dont la personne connectée gère les horaires (elle-même, ou tous pour le secrétariat). */
export function listerMedecinsGeres(options) {
  return api.get('/horaires/medecins', options)
}

export function lireHoraires(medecinId, options) {
  return api.get(`/medecins/${medecinId}/horaires`, options)
}

/** Remplace tous les horaires : { duree_creneau_minutes, plages: [{ jour_semaine, heure_debut, heure_fin }] } */
export function enregistrerHoraires(medecinId, horaires) {
  return api.put(`/medecins/${medecinId}/horaires`, horaires)
}
