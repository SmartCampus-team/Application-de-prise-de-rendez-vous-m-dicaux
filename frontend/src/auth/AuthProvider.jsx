import { useCallback, useEffect, useMemo, useState } from 'react'

import { ContexteAuth } from './contexte.js'
import { EVENEMENT_SESSION_EXPIREE, effacerSession, enregistrerSession, lireSession } from './session.js'

// Rend la session disponible dans toute l'application : const { utilisateur, connecter, deconnecter } = useAuth()
export default function AuthProvider({ children }) {
  const [session, setSession] = useState(lireSession)

  useEffect(() => {
    const surExpiration = () => setSession(null)
    window.addEventListener(EVENEMENT_SESSION_EXPIREE, surExpiration)
    return () => window.removeEventListener(EVENEMENT_SESSION_EXPIREE, surExpiration)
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
