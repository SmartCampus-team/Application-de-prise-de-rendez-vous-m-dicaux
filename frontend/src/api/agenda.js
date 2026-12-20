import { api } from './client.js'
import { chaineDeRequete } from './requete.js'

/** GET /medecins/moi/agenda : agenda du médecin connecté, du `debut` au `fin` inclus (AAAA-MM-JJ) (US18). */
export function lireMonAgenda({ debut, fin } = {}, options) {
  return api.get(`/medecins/moi/agenda${chaineDeRequete({ debut, fin })}`, options)
}
