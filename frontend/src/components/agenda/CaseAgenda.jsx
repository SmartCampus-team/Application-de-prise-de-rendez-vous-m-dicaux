import { heure } from '../../outils/dates.js'
import styles from './CaseAgenda.module.css'

const CLASSE_STATUT = { termine: styles.termine, absent: styles.absent }

/**
 * Une entrée de l'agenda (US18) : rendez-vous (patient, heure, motif), créneau libre ou période bloquée.
 * L'heure de début est donnée par la grille ou la liste ; elle reste lue par les lecteurs d'écran (aria-label).
 * Avec `onClic`, la case devient un bouton (planning du secrétariat : ouvrir un rendez-vous, réserver un créneau).
 */
export default function CaseAgenda({ entree, onClic }) {
  const horaire = `${heure(entree.debut)} – ${heure(entree.fin)}`
  let classe = styles.libre
  let contenu = <span className={styles.ligne}>Libre</span>
  let description = `${horaire}, libre`

  if (entree.type === 'rendez_vous') {
    const { patient, motif, statut, statut_libelle: libelle } = entree.rendez_vous
    classe = `${styles.rendezVous} ${CLASSE_STATUT[statut] ?? ''}`
    contenu = (
      <>
        <strong className={styles.ligne}>{patient}</strong>
        <span className={styles.ligne}>
          {horaire} · {libelle}
        </span>
        <span className={styles.motif}>{motif}</span>
      </>
    )
    description = `${horaire}, ${patient}, ${libelle}, motif : ${motif}`
  } else if (entree.type === 'bloque') {
    classe = styles.bloque
    contenu = <strong className={styles.ligne}>Bloqué · {entree.periode.motif_libelle}</strong>
    description = `${horaire}, bloqué : ${entree.periode.motif_libelle}`
  }

  const classes = `${styles.case} ${classe} ${entree.passe ? styles.passe : ''}`
  if (onClic) {
    return (
      <button type="button" className={classes} onClick={() => onClic(entree)} aria-label={description}>
        {contenu}
      </button>
    )
  }
  return (
    <div className={classes} aria-label={description} role="group">
      {contenu}
    </div>
  )
}
