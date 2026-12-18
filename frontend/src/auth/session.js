/*
 * Session de la personne connectée, gardée dans le navigateur (localStorage) :
 * { jeton, expireLe, utilisateur: { id, email, prenom, nom, role } }
 */

const CLE = 'atlas-sante.session'
export const EVENEMENT_SESSION_EXPIREE = 'atlas-sante:session-expiree'

export function lireSession() {
  try {
    const session = JSON.parse(localStorage.getItem(CLE))
    if (!session?.jeton || new Date(session.expireLe) <= new Date()) {
      localStorage.removeItem(CLE)
      return null
    }
    return session
  } catch {
    return null
  }
}

export function enregistrerSession(reponseConnexion) {
  const session = {
    jeton: reponseConnexion.access_token,
    expireLe: reponseConnexion.expire_le,
    utilisateur: reponseConnexion.utilisateur,
  }
  try {
    localStorage.setItem(CLE, JSON.stringify(session))
  } catch {
    // stockage indisponible (navigation privée stricte) : la session reste en mémoire
  }
  return session
}

/** Remplace la personne gardée dans la session (rôle changé par l'administrateur, US27). */
export function mettreAJourUtilisateur(session, utilisateur) {
  return enregistrerSession({ access_token: session.jeton, expire_le: session.expireLe, utilisateur })
}

export function effacerSession() {
  try {
    localStorage.removeItem(CLE)
  } catch {
    // rien à effacer
  }
}

export function lireJeton() {
  return lireSession()?.jeton ?? null
}

/** Prévient l'application que l'API a refusé le jeton (expiré ou révoqué). */
export function signalerSessionExpiree() {
  effacerSession()
  window.dispatchEvent(new Event(EVENEMENT_SESSION_EXPIREE))
}
