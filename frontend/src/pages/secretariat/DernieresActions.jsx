import { Link } from 'react-router'

import { listerDernieresActions } from '../../api/secretariat.js'
import { LIBELLES_ROLES } from '../../auth/roles.js'
import { useChargement } from '../../hooks/useChargement.js'
import { heure, jourCourt } from '../../outils/dates.js'
import styles from './Secretariat.module.css'

/** « 2026-12-07T08:00:00 » → « lun. 7 déc. · 08:00 » */
function quand(isoDateHeure) {
  const { jour, numero, mois } = jourCourt(isoDateHeure)
  return `${jour} ${numero} ${mois} · ${heure(isoDateHeure)}`
}

/** Journal des dernières actions sur les rendez-vous (T11, BNF13), sous le planning du secrétariat. */
export default function DernieresActions() {
  const actions = useChargement((signal) => listerDernieresActions(20, { signal }), [])

  return (
    <section className={`carte ${styles.bloc}`} aria-labelledby="titre-actions">
      <div className={styles.entete}>
        <h2 id="titre-actions" className="titre-h2">
          Dernières actions sur les rendez-vous
        </h2>
        <button type="button" className="bouton bouton--contour" onClick={actions.recharger}>
          Actualiser
        </button>
      </div>
      {actions.erreur && <p className="alerte alerte--erreur">{actions.erreur.message}</p>}
      {actions.chargement && !actions.donnees && (
        <p className="texte-secondaire" role="status">
          Chargement…
        </p>
      )}
      {actions.donnees?.length === 0 && (
        <p className="texte-secondaire">Aucune action pour l’instant : les réservations apparaîtront ici.</p>
      )}
      {actions.donnees?.length > 0 && (
        <ul className={styles.actions}>
          {actions.donnees.map((action) => (
            <li key={action.id} className={styles.action}>
              <span className={`texte-petit ${styles.quand}`}>{quand(action.date_heure)}</span>
              <span>
                <span className={`${styles.badge} ${styles[action.action]}`}>{action.action_libelle}</span>
              </span>
              <span>
                <strong>{action.rendez_vous.patient}</strong> · {action.rendez_vous.medecin}
                <br />
                <span className="texte-petit texte-secondaire">
                  {action.resume} — par {action.auteur} ({LIBELLES_ROLES[action.auteur_role] ?? action.auteur_role})
                </span>
              </span>
              <Link
                to={`/espace-secretariat/rendez-vous/${action.rendez_vous.id}`}
                className={`texte-petit ${styles.lien}`}
              >
                Voir le détail
              </Link>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
