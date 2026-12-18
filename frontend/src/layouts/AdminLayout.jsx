import { NavLink, Outlet } from 'react-router'

import styles from './AdminLayout.module.css'

// Gabarit de l'espace administrateur (maquette US25) : menu latéral et contenu.
const RUBRIQUES = [
  { vers: '/admin/specialites', libelle: 'Spécialités' },
  { vers: '/admin/medecins', libelle: 'Médecins' },
  { vers: '/admin/comptes', libelle: 'Comptes' },
]

export default function AdminLayout() {
  return (
    <div className={`conteneur ${styles.gabarit}`}>
      <nav className={styles.menu} aria-label="Administration">
        <p className={`texte-legende ${styles.titreMenu}`}>Administration</p>
        <ul>
          {RUBRIQUES.map(({ vers, libelle }) => (
            <li key={vers}>
              <NavLink to={vers} className={({ isActive }) => `${styles.lien} ${isActive ? styles.actif : ''}`}>
                {libelle}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
      <div className={styles.contenu}>
        <Outlet />
      </div>
    </div>
  )
}
