import { Link, useLocation, useParams } from 'react-router'

import { lireRendezVousSecretariat } from '../../api/secretariat.js'
import { LIBELLES_ROLES } from '../../auth/roles.js'
import { useChargement } from '../../hooks/useChargement.js'
import { dateLongue, heure } from '../../outils/dates.js'
import styles from './Secretariat.module.css'

/** « 0600000001 » → « 06 00 00 00 01 » */
function telephone(numero) {
  return numero ? numero.replace(/(\d{2})(?=\d)/g, '$1 ') : '—'
}

// Détail d'un rendez-vous côté secrétariat, avec l'historique de ses actions (T11, BNF13).
export default function DetailRendezVousPage() {
  const { id } = useParams()
  const retour = useLocation().state?.retour ?? '/espace-secretariat' // le planning y met son jour et ses filtres
  const { donnees: rdv, erreur } = useChargement((signal) => lireRendezVousSecretariat(id, { signal }), [id])

  return (
    <div className="conteneur">
      <section className={styles.page} aria-labelledby="titre-detail">
        <Link to={retour} className={`texte-petit ${styles.retour}`}>
          ← Espace secrétariat
        </Link>
        {erreur && <p className="alerte alerte--erreur">{erreur.message}</p>}
        {!rdv && !erreur && (
          <p className="texte-secondaire" role="status">
            Chargement…
          </p>
        )}
        {rdv && (
          <>
            <section className={`carte ${styles.bloc}`}>
              <div className={styles.entete}>
                <h1 id="titre-detail" className="titre-h1">
                  Rendez-vous n° {rdv.id}
                </h1>
                <span className="alerte alerte--info">{rdv.statut_libelle}</span>
              </div>
              <dl className={styles.fiche}>
                <dt>Patient</dt>
                <dd>{rdv.patient}</dd>
                <dt>Téléphone</dt>
                <dd>{telephone(rdv.patient_telephone)}</dd>
                <dt>E-mail</dt>
                <dd>{rdv.patient_email}</dd>
                <dt>Médecin</dt>
                <dd>
                  {rdv.medecin}
                  {rdv.specialites.length > 0 && ` · ${rdv.specialites.join(', ')}`}
                </dd>
                <dt>Date</dt>
                <dd className={styles.date}>{dateLongue(rdv.debut)}</dd>
                <dt>Heure</dt>
                <dd>
                  {heure(rdv.debut)} – {heure(rdv.fin)} ({rdv.duree_minutes} minutes)
                </dd>
                <dt>Motif</dt>
                <dd>{rdv.motif}</dd>
              </dl>
            </section>

            <section className={`carte ${styles.bloc}`} aria-labelledby="titre-historique">
              <h2 id="titre-historique" className="titre-h2">
                Historique des actions
              </h2>
              <ol className={styles.chronologie}>
                {rdv.journal.map((entree) => (
                  <li key={entree.id}>
                    <span className={`texte-petit ${styles.quand}`}>
                      {dateLongue(entree.date_heure)} à {heure(entree.date_heure)}
                    </span>
                    <span>
                      <span className={`${styles.badge} ${styles[entree.action]}`}>{entree.action_libelle}</span> par{' '}
                      <strong>{entree.auteur}</strong> ({LIBELLES_ROLES[entree.auteur_role] ?? entree.auteur_role})
                    </span>
                    <span className="texte-secondaire">{entree.resume}</span>
                  </li>
                ))}
              </ol>
            </section>
          </>
        )}
      </section>
    </div>
  )
}
