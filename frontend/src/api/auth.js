import { api } from './client.js'

/** POST /auth/login : renvoie { access_token, expire_le, utilisateur } */
export function seConnecter(email, motDePasse) {
  return api.post('/auth/login', { email, mot_de_passe: motDePasse })
}
