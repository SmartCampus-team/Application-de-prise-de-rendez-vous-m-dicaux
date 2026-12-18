import { api } from './client.js'

/** GET /medecins/moi/agenda : agenda du médecin connecté, du `debut` au `fin` inclus (AAAA-MM-JJ) (US18). */
export function lireMonAgenda({ debut, fin } = {}, options) {
  const parametres = new URLSearchParams({ ...(debut && { debut }), ...(fin && { fin }) })
  return api.get(`/medecins/moi/agenda${parametres.size ? `?${parametres}` : ''}`, options)
}
