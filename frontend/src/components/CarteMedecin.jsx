import { Link } from 'react-router'

import styles from './CarteMedecin.module.css'

// Composant Figma « Carte médecin » : un clic ouvre la fiche et les disponibilités.
export default function CarteMedecin({ medecin }) {
  const specialites = medecin.specialites.map((s) => s.nom).join(' · ')

  return (
    <Link to={`/medecins/${medecin.id}`} className={`carte ${styles.carte}`}>
      {medecin.photo_url ? (
        <img src={medecin.photo_url} alt="" className={styles.avatar} />
      ) : (
        <span className={styles.avatar} aria-hidden="true">
          {medecin.initiales}
        </span>
      )}
      <span className={styles.texte}>
        <span className="titre-h3">{medecin.nom_affiche}</span>
        {specialites && <span className={`texte-petit ${styles.specialites}`}>{specialites}</span>}
        {medecin.presentation && (
          <span className={`texte-petit texte-secondaire ${styles.presentation}`}>{medecin.presentation}</span>
        )}
        {!medecin.reservable && (
          <span className={`texte-legende ${styles.indisponible}`}>Pas de créneau en ligne pour le moment</span>
        )}
      </span>
      <svg className={styles.chevron} viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
        <path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
      </svg>
    </Link>
  )
}
