import { api } from './client.js'

/** POST /auth/register : crée le compte patient et renvoie la même réponse que la connexion. */
export function creerComptePatient(donnees) {
  return api.post('/auth/register', donnees)
}
