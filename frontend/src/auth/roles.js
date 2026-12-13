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

/**
 * Page où aller après la connexion ou l'inscription : la page demandée avant (?retour=/…), par exemple le
 * récapitulatif du créneau choisi (US10), sinon la page d'accueil du rôle. Une adresse externe est ignorée.
 */
export function pageApresConnexion(retour, role) {
  if (retour && retour.startsWith('/') && !retour.startsWith('//')) return retour
  return ACCUEIL_PAR_ROLE[role] ?? '/'
}

/** Ajoute ?retour=… à un lien entre la connexion et l'inscription, pour ne pas perdre la page demandée. */
export function avecRetour(chemin, retour) {
  return retour ? `${chemin}?retour=${encodeURIComponent(retour)}` : chemin
}
