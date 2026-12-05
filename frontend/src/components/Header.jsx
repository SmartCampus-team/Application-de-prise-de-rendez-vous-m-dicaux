import { useState } from 'react'
import { Link, NavLink } from 'react-router'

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
          <Link to="/connexion" className={`bouton bouton--primaire ${styles.connexion}`} onClick={fermerMenu}>
            Se connecter
          </Link>
        </nav>
      </div>
    </header>
  )
}
