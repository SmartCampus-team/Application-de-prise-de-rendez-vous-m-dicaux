import { dateLongue, heure, jourCourt } from '../outils/dates.js'
import styles from './CarteRendezVous.module.css'

const CLASSE_STATUT = { a_venir: 'a_venir', termine: 'termine', annule: 'annule_statut', absent: 'absent' }

/**
 * Carte d'un rendez-vous (écrans 09 et 10) pour les statuts À venir, Terminé, Annulé et Absent (US13).
 * `actions` : boutons Modifier et Annuler, affichés seulement s'il reste plus de 3 heures (RG08) ;
 * sinon, un message invite à appeler le secrétariat (`telephone`).
 */
export default function CarteRendezVous({ rendezVous, telephone, actions }) {
  const { numero, mois } = jourCourt(rendezVous.debut)
  const aVenir = rendezVous.statut === 'a_venir'
  const etat = rendezVous.statut === 'annule' ? styles.annule : aVenir ? '' : styles.passe

  return (
    <article className={`carte ${styles.carte} ${etat}`} aria-label={`Rendez-vous du ${dateLongue(rendezVous.debut)}`}>
      <div className={styles.date} aria-hidden="true">
        <span className={styles.numero}>{numero}</span>
        <span className="texte-petit">{mois}</span>
      </div>
      <div className={styles.corps}>
        <div className={styles.ligne}>
          <span className="titre-h3">{rendezVous.medecin}</span>
          <span className={`${styles.statut} ${styles[CLASSE_STATUT[rendezVous.statut]]}`}>
            {rendezVous.statut_libelle}
          </span>
        </div>
        <span className="texte-petit texte-secondaire">{rendezVous.specialites.join(', ')}</span>
        <span className={styles.jour}>
          {dateLongue(rendezVous.debut)}, {heure(rendezVous.debut)} – {heure(rendezVous.fin)}
        </span>
        <span className={`texte-petit ${styles.motif}`}>Motif : {rendezVous.motif}</span>
      </div>
      {aVenir && rendezVous.modifiable && actions && <div className={styles.pied}>{actions}</div>}
      {aVenir && !rendezVous.modifiable && (
        <div className={styles.pied}>
          <p className="texte-petit texte-secondaire">
            Moins de 3 heures avant le rendez-vous : pour le modifier ou l’annuler, appelez le secrétariat
            {telephone ? ` au ${telephone}` : ''}.
          </p>
        </div>
      )}
    </article>
  )
}
