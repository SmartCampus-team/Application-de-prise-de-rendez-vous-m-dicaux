import { createBrowserRouter, RouterProvider } from 'react-router'

import MainLayout from './layouts/MainLayout.jsx'
import AccueilPage from './pages/AccueilPage.jsx'
import PageEnConstruction from './pages/PageEnConstruction.jsx'
import PageErreur from './pages/PageErreur.jsx'
import PageIntrouvable from './pages/PageIntrouvable.jsx'

// Les pages « en construction » indiquent le ticket qui les livrera.
const router = createBrowserRouter([
  {
    path: '/',
    Component: MainLayout,
    ErrorBoundary: PageErreur,
    children: [
      { index: true, Component: AccueilPage },
      {
        path: 'medecins',
        element: (
          <PageEnConstruction titre="Trouver un médecin" livraison="Recherche par spécialité et par nom, Sprint 1" />
        ),
      },
      {
        path: 'mes-rendez-vous',
        element: <PageEnConstruction titre="Mes rendez-vous" livraison="Rendez-vous à venir et historique, Sprint 2" />,
      },
      {
        path: 'connexion',
        element: <PageEnConstruction titre="Connexion" livraison="Connexion et création de compte, Sprint 1" />,
      },
      {
        path: 'donnees-personnelles',
        element: <PageEnConstruction titre="Données personnelles" livraison="Information loi 09-08, Sprint 1" />,
      },
      { path: '*', Component: PageIntrouvable },
    ],
  },
])

export default function App() {
  return <RouterProvider router={router} />
}
