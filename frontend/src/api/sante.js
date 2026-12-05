import { api } from './client.js'

/** État de l'API et de sa base de données : GET /sante */
export function lireEtatApi(options) {
  return api.get('/sante', options)
}
