import { api } from './client.js'

/** POST /auth/login : renvoie { access_token, expire_le, utilisateur } */
export function seConnecter(email, motDePasse) {
  return api.post('/auth/login', { email, mot_de_passe: motDePasse })
}

/** GET /auth/moi : la personne connectée telle que la base la connaît (rôle à jour, compte encore actif). */
export function lireMoi(options) {
  return api.get('/auth/moi', options)
}
