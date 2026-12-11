import { createBrowserRouter, RouterProvider } from 'react-router'

import RouteProtegee from './components/RouteProtegee.jsx'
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
        path: 'medecins/:id',
        lazy: page(() => import('./pages/ProfilMedecinPage.jsx')),
      },
      {
        path: 'mes-rendez-vous',
        element: (
          <RouteProtegee roles={['patient']}>
            <PageEnConstruction titre="Mes rendez-vous" livraison="Rendez-vous à venir et historique, Sprint 2" />
          </RouteProtegee>
        ),
      },
      {
        path: 'connexion',
        lazy: page(() => import('./pages/ConnexionPage.jsx')),
      },
      {
        path: 'inscription',
        lazy: page(() => import('./pages/InscriptionPage.jsx')),
      },
      {
        path: 'donnees-personnelles',
        lazy: page(() => import('./pages/DonneesPersonnellesPage.jsx')),
      },
      {
        path: 'espace-medecin',
        element: (
          <RouteProtegee roles={['medecin']}>
            <PageEnConstruction
              titre="Espace médecin"
              livraison="Agenda du médecin, Sprint 3"
              action={{ vers: '/horaires', libelle: 'Gérer mes horaires' }}
            />
          </RouteProtegee>
        ),
      },
      {
        path: 'espace-secretariat',
        element: (
          <RouteProtegee roles={['secretaire']}>
            <PageEnConstruction
              titre="Espace secrétariat"
              livraison="Planning de tous les médecins, Sprint 3"
              action={{ vers: '/horaires', libelle: 'Gérer les horaires des médecins' }}
            />
          </RouteProtegee>
        ),
      },
      {
        path: 'horaires',
        element: <RouteProtegee roles={['medecin', 'secretaire']} />,
        children: [{ index: true, lazy: page(() => import('./pages/HorairesPage.jsx')) }],
      },
      {
        path: 'admin',
        element: (
          <RouteProtegee roles={['admin']}>
            <PageEnConstruction titre="Administration" livraison="Spécialités et médecins, Sprint 1" />
          </RouteProtegee>
        ),
      },
      { path: '*', Component: PageIntrouvable },
    ],
  },
])

export default function App() {
  return <RouterProvider router={router} />
}
