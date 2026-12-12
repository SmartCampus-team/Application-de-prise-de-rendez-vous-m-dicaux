import { useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router'

import { ACCUEIL_PAR_ROLE, LIBELLES_ROLES } from '../auth/roles.js'
import { useAuth } from '../auth/useAuth.js'
import Logo from './Logo.jsx'
import styles from './Header.module.css'

// Navigation de l'en-tête : remplace la barre d'onglets du prototype mobile.
const LIENS = [
  { vers: '/', libelle: 'Accueil', exact: true },
  { vers: '/medecins', libelle: 'Trouver un médecin' },
  { vers: '/mes-rendez-vous', libelle: 'Mes rendez-vous' },
]

export default function Header() {
  const [menuOuvert, setMenuOuvert] = useState(false)
  const fermerMenu = () => setMenuOuvert(false)
  const { utilisateur, deconnecter } = useAuth()
  const navigate = useNavigate()

  // US03 : le jeton est supprimé, puis retour à la connexion sans garder la page dans l'historique
  function seDeconnecter() {
    fermerMenu()
    deconnecter()
    navigate('/connexion', { replace: true })
  }

  return (
    <header className={styles.entete}>
      <div className={`conteneur ${styles.barre}`}>
        <Link to="/" className={styles.lienLogo} onClick={fermerMenu} aria-label="Atlas Santé, accueil">
          <Logo />
        </Link>

        <button
          type="button"
          className={styles.boutonMenu}
          aria-expanded={menuOuvert}
          aria-controls="navigation-principale"
          onClick={() => setMenuOuvert((ouvert) => !ouvert)}
        >
          <span className="visuellement-cache">{menuOuvert ? 'Fermer le menu' : 'Ouvrir le menu'}</span>
          <svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true">
            {menuOuvert ? (
              <path d="M6 6l12 12M18 6L6 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
            ) : (
              <path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
            )}
          </svg>
        </button>

        <nav
          id="navigation-principale"
          className={`${styles.navigation} ${menuOuvert ? styles.navigationOuverte : ''}`}
          aria-label="Navigation principale"
        >
          <ul className={styles.liens}>
            {LIENS.map(({ vers, libelle, exact }) => (
              <li key={vers}>
                <NavLink
                  to={vers}
                  end={exact}
                  onClick={fermerMenu}
                  className={({ isActive }) => `${styles.lien} ${isActive ? styles.lienActif : ''}`}
                >
                  {libelle}
                </NavLink>
              </li>
            ))}
          </ul>
          {utilisateur ? (
            <div className={styles.compte}>
              <Link
                to={ACCUEIL_PAR_ROLE[utilisateur.role] ?? '/'}
                className={styles.monEspace}
                onClick={fermerMenu}
                title={`Mon espace (${LIBELLES_ROLES[utilisateur.role]})`}
              >
                <span className={styles.avatar} aria-hidden="true">
                  {utilisateur.prenom.charAt(0)}
                  {utilisateur.nom.charAt(0)}
                </span>
                <span className={styles.nomCompte}>{utilisateur.prenom}</span>
              </Link>
              <button type="button" className={`bouton bouton--contour ${styles.connexion}`} onClick={seDeconnecter}>
                Déconnexion
              </button>
            </div>
          ) : (
            <Link to="/connexion" className={`bouton bouton--primaire ${styles.connexion}`} onClick={fermerMenu}>
              Se connecter
            </Link>
          )}
        </nav>
      </div>
    </header>
  )
}
