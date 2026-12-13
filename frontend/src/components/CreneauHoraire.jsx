import { heure } from '../outils/dates.js'
import styles from './CreneauHoraire.module.css'

// Composant Figma « Créneau horaire » : états Disponible et Sélectionné.
export default function CreneauHoraire({ creneau, selectionne, onChoisir }) {
  return (
    <button
      type="button"
      className={`${styles.creneau} ${selectionne ? styles.selectionne : ''}`}
      aria-pressed={selectionne}
      onClick={() => onChoisir(creneau)}
    >
      {heure(creneau.debut)}
    </button>
  )
}
