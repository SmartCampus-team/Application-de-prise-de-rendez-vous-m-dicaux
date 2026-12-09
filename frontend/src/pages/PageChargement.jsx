import styles from './PageSimple.module.css'

// Affichée pendant le tout premier chargement d'une page chargée à la demande.
export default function PageChargement() {
  return (
    <p className={`texte-secondaire ${styles.chargement}`} role="status">
      Chargement…
    </p>
  )
}
