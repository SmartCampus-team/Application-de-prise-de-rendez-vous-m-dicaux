import { heure } from '../../outils/dates.js'
import CaseAgenda from './CaseAgenda.jsx'
import styles from './ListeJour.module.css'

/** Vue Jour de l'agenda (US18) : les entrées d'un jour, l'une sous l'autre, lisibles sur téléphone. */
export default function ListeJour({ jour, onEntree }) {
  if (!jour.consultation && jour.entrees.length === 0) {
    return <p className={styles.vide}>Pas de consultation ce jour-là.</p>
  }
  return (
    <ul className={styles.liste}>
      {jour.entrees.map((entree) => (
        <li key={entree.debut} className={styles.ligne}>
          <span className={styles.heure}>
            {heure(entree.debut)} – {heure(entree.fin)}
          </span>
          <CaseAgenda entree={entree} onClic={onEntree} />
        </li>
      ))}
    </ul>
  )
}
