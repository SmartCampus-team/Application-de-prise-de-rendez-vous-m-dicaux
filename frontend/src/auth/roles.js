export const ROLES = {
  PATIENT: 'patient',
  MEDECIN: 'medecin',
  SECRETAIRE: 'secretaire',
  ADMIN: 'admin',
}

export const LIBELLES_ROLES = {
  patient: 'Patient',
  medecin: 'Médecin',
  secretaire: 'Secrétariat',
  admin: 'Administration',
}

// Page d'arrivée après la connexion, selon le rôle (US02)
export const ACCUEIL_PAR_ROLE = {
  patient: '/',
  medecin: '/espace-medecin',
  secretaire: '/espace-secretariat',
  admin: '/admin',
}
