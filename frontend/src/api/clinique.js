import { api } from './client.js'

/** GET /clinique : nom, adresse et téléphone de la clinique (page publique). */
export function lireClinique(options) {
  return api.get('/clinique', options)
}
