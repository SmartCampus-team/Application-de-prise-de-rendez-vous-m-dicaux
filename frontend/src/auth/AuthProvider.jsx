import { useCallback, useEffect, useMemo, useState } from 'react'

import { lireMoi } from '../api/auth.js'
import { ContexteAuth } from './contexte.js'
import {
  EVENEMENT_SESSION_EXPIREE,
  effacerSession,
  enregistrerSession,
  lireSession,
  mettreAJourUtilisateur,
} from './session.js'

// Rend la session disponible dans toute l'application : const { utilisateur, connecter, deconnecter } = useAuth()
export default function AuthProvider({ children }) {
  const [session, setSession] = useState(lireSession)

  useEffect(() => {
    const surExpiration = () => setSession(null)
    // Déconnexion dans un autre onglet : tous les onglets se déconnectent (ordinateur partagé, US03)
    const surChangementAilleurs = () => setSession(lireSession())
    window.addEventListener(EVENEMENT_SESSION_EXPIREE, surExpiration)
    window.addEventListener('storage', surChangementAilleurs)
    return () => {
      window.removeEventListener(EVENEMENT_SESSION_EXPIREE, surExpiration)
      window.removeEventListener('storage', surChangementAilleurs)
    }
  }, [])

  // À l'ouverture du site, la session gardée est relue : un rôle changé ou un compte désactivé par l'administrateur
  // (US27) est pris en compte sans attendre l'expiration du jeton. Un 401 déclenche la déconnexion (client.js).
  const jetonOuvert = session?.jeton
  useEffect(() => {
    if (!jetonOuvert) return undefined
    const controleur = new AbortController()
    lireMoi({ signal: controleur.signal })
      .then((utilisateur) => {
        const actuelle = lireSession()
        if (actuelle?.jeton === jetonOuvert) setSession(mettreAJourUtilisateur(actuelle, utilisateur))
      })
      .catch(() => {}) // hors ligne : on garde la session telle quelle
    return () => controleur.abort()
  }, [jetonOuvert])

  const connecter = useCallback((reponseConnexion) => setSession(enregistrerSession(reponseConnexion)), [])

  const deconnecter = useCallback(() => {
    effacerSession()
    setSession(null)
  }, [])

  const valeur = useMemo(
    () => ({ utilisateur: session?.utilisateur ?? null, estConnecte: Boolean(session), connecter, deconnecter }),
    [session, connecter, deconnecter],
  )

  return <ContexteAuth.Provider value={valeur}>{children}</ContexteAuth.Provider>
}
