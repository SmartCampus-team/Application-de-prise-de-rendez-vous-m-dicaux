import { useCallback, useEffect, useMemo, useState } from 'react'

import { ContexteAuth } from './contexte.js'
import { EVENEMENT_SESSION_EXPIREE, effacerSession, enregistrerSession, lireSession } from './session.js'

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
