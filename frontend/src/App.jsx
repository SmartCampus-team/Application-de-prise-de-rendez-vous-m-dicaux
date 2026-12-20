import { createBrowserRouter, Navigate, RouterProvider } from 'react-router'

import RouteProtegee from './components/RouteProtegee.jsx'
import MainLayout from './layouts/MainLayout.jsx'
import AccueilPage from './pages/AccueilPage.jsx'
import PageChargement from './pages/PageChargement.jsx'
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
        lazy: page(() => import('./pages/RecherchePage.jsx')),
      },
      {
        path: 'medecins/:id',
        lazy: page(() => import('./pages/ProfilMedecinPage.jsx')),
      },
      {
        path: 'reserver',
        element: <RouteProtegee roles={['patient']} />,
        children: [{ index: true, lazy: page(() => import('./pages/RecapitulatifPage.jsx')) }],
      },
      {
        path: 'mes-rendez-vous',
        element: <RouteProtegee roles={['patient']} />,
        children: [
          { index: true, lazy: page(() => import('./pages/MesRendezVousPage.jsx')) },
          { path: ':id/confirmation', lazy: page(() => import('./pages/ConfirmationPage.jsx')) },
          { path: ':id/modifier', lazy: page(() => import('./pages/ModifierRendezVousPage.jsx')) },
        ],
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
        element: <RouteProtegee roles={['medecin']} />,
        children: [{ index: true, lazy: page(() => import('./pages/medecin/AgendaPage.jsx')) }],
      },
      {
        path: 'espace-secretariat',
        element: <RouteProtegee roles={['secretaire']} />,
        children: [
          { index: true, lazy: page(() => import('./pages/secretariat/EspaceSecretariatPage.jsx')) },
          { path: 'rendez-vous/:id', lazy: page(() => import('./pages/secretariat/DetailRendezVousPage.jsx')) },
          { path: 'patients', lazy: page(() => import('./pages/secretariat/PatientsPage.jsx')) },
          { path: 'patients/:id', lazy: page(() => import('./pages/secretariat/FichePatientPage.jsx')) },
        ],
      },
      {
        path: 'horaires',
        element: <RouteProtegee roles={['medecin', 'secretaire']} />,
        children: [{ index: true, lazy: page(() => import('./pages/HorairesPage.jsx')) }],
      },
      {
        path: 'admin',
        element: <RouteProtegee roles={['admin']} />,
        children: [
          {
            lazy: page(() => import('./layouts/AdminLayout.jsx')),
            children: [
              { index: true, element: <Navigate to="specialites" replace /> },
              { path: 'specialites', lazy: page(() => import('./pages/admin/SpecialitesPage.jsx')) },
              { path: 'medecins', lazy: page(() => import('./pages/admin/MedecinsPage.jsx')) },
              { path: 'comptes', lazy: page(() => import('./pages/admin/ComptesPage.jsx')) },
            ],
          },
        ],
      },
      { path: '*', Component: PageIntrouvable },
    ],
  },
])

export default function App() {
  return <RouterProvider router={router} />
}
