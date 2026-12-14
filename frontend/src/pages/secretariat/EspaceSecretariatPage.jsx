import { Link } from 'react-router'

import { listerDernieresActions } from '../../api/secretariat.js'
import { LIBELLES_ROLES } from '../../auth/roles.js'
import { useAuth } from '../../auth/useAuth.js'
import { useChargement } from '../../hooks/useChargement.js'
import { heure, jourCourt } from '../../outils/dates.js'
import styles from './Secretariat.module.css'

/** « 2026-12-07T08:00:00 » → « lun. 7 déc. · 08:00 » */
function quand(isoDateHeure) {
  const { jour, numero, mois } = jourCourt(isoDateHeure)
  return `${jour} ${numero} ${mois} · ${heure(isoDateHeure)}`
}

// Espace secrétariat : journal des actions sur les rendez-vous (T11, BNF13). Le planning arrive au Sprint 3 (US21).
export default function EspaceSecretariatPage() {
  const { utilisateur } = useAuth()
  const actions = useChargement((signal) => listerDernieresActions(20, { signal }), [])

  return (
    <div className="conteneur">
      <section className={styles.page} aria-labelledby="titre-secretariat">
        <header className={styles.entete}>
          <div>
            <h1 id="titre-secretariat" className="titre-h1">
              Espace secrétariat
            </h1>
            <p className="texte-secondaire">
              Bonjour {utilisateur?.prenom}. Suivez les réservations, modifications et annulations des patients.
            </p>
          </div>
          <Link to="/horaires" className="bouton bouton--contour">
            Gérer les horaires des médecins
          </Link>
        </header>
        <p className="alerte alerte--info">Le planning de tous les médecins arrive au Sprint 3 (US21).</p>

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
                  <Link to={`rendez-vous/${action.rendez_vous.id}`} className={`texte-petit ${styles.lien}`}>
                    Voir le détail
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </section>
      </section>
    </div>
  )
}
