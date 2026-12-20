import { Link, useLocation, useNavigate, useParams } from 'react-router'

import { lireFichePatient } from '../../api/secretariat.js'
import { useChargement } from '../../hooks/useChargement.js'
import { dateLongue, heure } from '../../outils/dates.js'
import styles from './Secretariat.module.css'

function ListeRendezVous({ rendezVous, vide }) {
  if (rendezVous.length === 0) return <p className="texte-secondaire">{vide}</p>
  return (
    <ul className={styles.actions}>
      {rendezVous.map((r) => (
        <li key={r.id} className={`${styles.action} ${styles.rendezVousPatient}`}>
          <span className={`texte-petit ${styles.quand} ${styles.date}`}>
            {dateLongue(r.debut)} · {heure(r.debut)}
          </span>
          <span>
            <span className={`${styles.badge} ${styles[r.statut] ?? ''}`}>{r.statut_libelle}</span>
          </span>
          <span>
            <strong>{r.medecin}</strong> · {r.specialites.join(', ')}
            <br />
            <span className="texte-petit texte-secondaire">Motif : {r.motif}</span>
          </span>
          <Link to={`/espace-secretariat/rendez-vous/${r.id}`} className={`texte-petit ${styles.lien}`}>
            Voir le détail
          </Link>
        </li>
      ))}
    </ul>
  )
}

// Fiche patient du secrétariat (US24) : coordonnées, rendez-vous à venir et historique.
export default function FichePatientPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const arriveeDirecte = useLocation().key === 'default' // fiche ouverte depuis un favori : pas de page précédente
  const { donnees: fiche, erreur } = useChargement((signal) => lireFichePatient(id, { signal }), [id])

  return (
    <div className="conteneur">
      <section className={styles.page} aria-labelledby="titre-fiche">
        <Link
          to="/espace-secretariat/patients"
          className={`texte-petit ${styles.retour}`}
          onClick={(evenement) => {
            if (arriveeDirecte) return
            evenement.preventDefault()
            navigate(-1) // retrouve la recherche saisie (?q=…)
          }}
        >
          ← Retour à la recherche
        </Link>
        {erreur && <p className="alerte alerte--erreur">{erreur.message}</p>}
        {!fiche && !erreur && (
          <p className="texte-secondaire" role="status">
            Chargement de la fiche…
          </p>
        )}
        {fiche && (
          <>
            <header>
              <h1 id="titre-fiche" className="titre-h1">
                {fiche.prenom} {fiche.nom}
              </h1>
              {!fiche.actif && <p className="alerte alerte--erreur">Compte désactivé par l’administrateur.</p>}
            </header>
            <section className={`carte ${styles.bloc}`} aria-label="Coordonnées">
              <dl className={styles.fiche}>
                <dt>Téléphone</dt>
                <dd>
                  {fiche.telephone ? <a href={`tel:${fiche.telephone.replace(/\s/g, '')}`}>{fiche.telephone}</a> : '—'}
                </dd>
                <dt>Adresse e-mail</dt>
                <dd>
                  <a href={`mailto:${fiche.email}`}>{fiche.email}</a>
                </dd>
                {fiche.inscrit_le && (
                  <>
                    <dt>Inscrit le</dt>
                    <dd>{dateLongue(fiche.inscrit_le)}</dd>
                  </>
                )}
              </dl>
            </section>
            <section className={`carte ${styles.bloc}`} aria-labelledby="titre-a-venir">
              <h2 id="titre-a-venir" className="titre-h2">
                Rendez-vous à venir ({fiche.a_venir.length})
              </h2>
              <ListeRendezVous rendezVous={fiche.a_venir} vide="Aucun rendez-vous à venir." />
            </section>
            <section className={`carte ${styles.bloc}`} aria-labelledby="titre-historique">
              <h2 id="titre-historique" className="titre-h2">
                Historique ({fiche.historique.length})
              </h2>
              <ListeRendezVous rendezVous={fiche.historique} vide="Aucun rendez-vous passé." />
            </section>
          </>
        )}
      </section>
    </div>
  )
}
