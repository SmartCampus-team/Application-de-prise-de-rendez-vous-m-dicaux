import { Navigate, Outlet, useLocation } from 'react-router'

import { useAuth } from '../auth/useAuth.js'
import PageAccesRefuse from '../pages/PageAccesRefuse.jsx'

/**
 * Protège une page (US04) :
 * - personne connectée → redirection vers la connexion, puis retour sur la page demandée ;
 * - connecté avec un autre rôle → page « Accès refusé ».
 *
 *   element: <RouteProtegee roles={['patient']}><MaPage /></RouteProtegee>
 *   ou, pour un groupe de pages : element: <RouteProtegee roles={['admin']} />, children: [...]
 */
export default function RouteProtegee({ roles, children }) {
  const { utilisateur } = useAuth()
  const { pathname, search } = useLocation()

  if (!utilisateur) {
    return <Navigate to={`/connexion?retour=${encodeURIComponent(pathname + search)}`} replace />
  }
  if (roles && !roles.includes(utilisateur.role)) {
    return <PageAccesRefuse />
  }
  return children ?? <Outlet />
}
