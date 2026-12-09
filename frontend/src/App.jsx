import { createBrowserRouter, RouterProvider } from 'react-router'

import MainLayout from './layouts/MainLayout.jsx'
import AccueilPage from './pages/AccueilPage.jsx'
import PageChargement from './pages/PageChargement.jsx'
import PageEnConstruction from './pages/PageEnConstruction.jsx'
import PageErreur from './pages/PageErreur.jsx'
import PageIntrouvable from './pages/PageIntrouvable.jsx'

// Les pages « en construction » indiquent le sprint qui les livrera.
// Les autres pages sont chargées à la demande : `lazy: page(() => import('./pages/MaPage.jsx'))`.
// Ajouter une page = ajouter une entrée ici, sans import en haut du fichier.
const page = (importer) => async () => ({ Component: (await importer()).default })

const router = createBrowserRouter([
  {
    path: '/',
    Component: MainLayout,
    ErrorBoundary: PageErreur,
    HydrateFallback: PageChargement,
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
        lazy: page(() => import('./pages/ConnexionPage.jsx')),
      },
      {
        path: 'donnees-personnelles',
        element: <PageEnConstruction titre="Données personnelles" livraison="Information loi 09-08, Sprint 1" />,
      },
      {
        path: 'espace-medecin',
        element: <PageEnConstruction titre="Espace médecin" livraison="Agenda du médecin, Sprint 3" />,
      },
      {
        path: 'espace-secretariat',
        element: <PageEnConstruction titre="Espace secrétariat" livraison="Planning de tous les médecins, Sprint 3" />,
      },
      {
        path: 'admin',
        element: <PageEnConstruction titre="Administration" livraison="Spécialités et médecins, Sprint 1" />,
      },
      { path: '*', Component: PageIntrouvable },
    ],
  },
])

export default function App() {
  return <RouterProvider router={router} />
}
