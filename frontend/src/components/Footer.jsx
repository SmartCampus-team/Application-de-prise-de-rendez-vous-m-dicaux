import { Link } from 'react-router'

import StatutApi from './StatutApi.jsx'
import styles from './Footer.module.css'

const ANNEE = new Date().getFullYear()

export default function Footer() {
  return (
    <footer className={styles.pied}>
      <div className={`conteneur ${styles.contenu}`}>
        <p className="texte-petit texte-secondaire">© {ANNEE} Clinique Atlas · Atlas Santé</p>
        <nav aria-label="Liens du pied de page">
          <Link to="/donnees-personnelles" className={`texte-petit ${styles.lien}`}>
            Données personnelles
          </Link>
        </nav>
        <StatutApi />
      </div>
    </footer>
  )
}
