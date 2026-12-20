import { useState } from 'react'
import { Link, useLocation, useParams } from 'react-router'

import { lireMedecin } from '../../api/disponibilites.js'
import {
  annulerParLeSecretariat,
  deplacerParLeSecretariat,
  lireCreneauxSecretariat,
  lireRendezVousSecretariat,
} from '../../api/secretariat.js'
import { LIBELLES_ROLES } from '../../auth/roles.js'
import ChoixCreneau from '../../components/ChoixCreneau.jsx'
import FenetreConfirmation from '../../components/FenetreConfirmation.jsx'
import { useChargement } from '../../hooks/useChargement.js'
import { dateLongue, heure } from '../../outils/dates.js'
import styles from './Secretariat.module.css'

/** « 0600000001 » → « 06 00 00 00 01 » */
function telephone(numero) {
  return numero ? numero.replace(/(\d{2})(?=\d)/g, '$1 ') : '—'
}

/** Déplacer un rendez-vous chez le même médecin, créneaux du secrétariat (US23). */
function Deplacement({ rdv, onDeplace }) {
  const medecin = useChargement((signal) => lireMedecin(rdv.medecin_id, { signal }), [rdv.medecin_id])
  const [nouveau, setNouveau] = useState(null)
  const [erreur, setErreur] = useState('')
  const [envoi, setEnvoi] = useState(false)
  const [rechargement, setRechargement] = useState(0)

  async function confirmer() {
    setEnvoi(true)
    setErreur('')
    try {
      onDeplace(await deplacerParLeSecretariat(rdv.id, nouveau.debut))
    } catch (e) {
      setErreur(e.message)
      if (e.statut === 409) setRechargement((n) => n + 1) // créneau pris entre-temps : créneaux relus
    } finally {
      setEnvoi(false)
    }
  }

  if (medecin.erreur) return <p className="alerte alerte--erreur">{medecin.erreur.message}</p>
  if (!medecin.donnees) return <p className="texte-secondaire">Chargement des créneaux…</p>
  return (
    <>
      <ChoixCreneau
        key={rechargement}
        medecin={medecin.donnees}
        jourInitial={rdv.debut.slice(0, 10)}
        libelleBouton="Déplacer le rendez-vous ici"
        chargerCreneaux={lireCreneauxSecretariat}
        onValider={(creneau) => {
          setErreur('')
          setNouveau(creneau)
        }}
      />
      {nouveau && (
        <FenetreConfirmation
          titre="Déplacer ce rendez-vous ?"
          libelleConfirmer="Confirmer le nouveau créneau"
          onConfirmer={confirmer}
          onFermer={() => setNouveau(null)}
          enCours={envoi}
          erreur={erreur}
          danger={false}
        >
          <p>
            {rdv.patient}, {rdv.medecin} : du {dateLongue(rdv.debut)} à {heure(rdv.debut)} au{' '}
            {dateLongue(nouveau.debut)} à {heure(nouveau.debut)}.
          </p>
          <p className="texte-secondaire">Prévenez le patient du nouvel horaire.</p>
        </FenetreConfirmation>
      )}
    </>
  )
}

// Détail d'un rendez-vous côté secrétariat, avec l'historique de ses actions (T11, BNF13).
// Un rendez-vous à venir peut être déplacé ou annulé à la demande du patient, jusqu'à son début (US23).
export default function DetailRendezVousPage() {
  const { id } = useParams()
  const retour = useLocation().state?.retour ?? '/espace-secretariat' // le planning y met son jour et ses filtres
  const detail = useChargement((signal) => lireRendezVousSecretariat(id, { signal }), [id])
  const [aJour, setAJour] = useState(null) // réponse du déplacement ou de l'annulation
  const rdv = aJour?.id === Number(id) ? aJour : detail.donnees
  const erreur = detail.erreur
  const [changement, setChangement] = useState(null) // 'deplacer' ou 'annuler'
  const [message, setMessage] = useState('')
  const [erreurAnnulation, setErreurAnnulation] = useState('')
  const [envoi, setEnvoi] = useState(false)

  function termine(nouveau, texte) {
    setAJour(nouveau)
    setChangement(null)
    setMessage(texte)
  }

  async function annuler() {
    setEnvoi(true)
    setErreurAnnulation('')
    try {
      termine(await annulerParLeSecretariat(rdv.id), 'Rendez-vous annulé : le créneau est de nouveau libre.')
    } catch (e) {
      setErreurAnnulation(e.message)
    } finally {
      setEnvoi(false)
    }
  }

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

            {message && (
              <p className="alerte alerte--succes" role="status">
                {message}
              </p>
            )}

            {rdv.modifiable && (
              <section className={`carte ${styles.bloc}`} aria-labelledby="titre-changer">
                <div className={styles.entete}>
                  <h2 id="titre-changer" className="titre-h2">
                    Changer ce rendez-vous
                  </h2>
                  <div className={styles.navigation}>
                    <button
                      type="button"
                      className="bouton bouton--contour"
                      aria-expanded={changement === 'deplacer'}
                      onClick={() => {
                        setMessage('')
                        setChangement(changement === 'deplacer' ? null : 'deplacer')
                      }}
                    >
                      Déplacer
                    </button>
                    <button
                      type="button"
                      className="bouton bouton--danger"
                      onClick={() => {
                        setMessage('')
                        setErreurAnnulation('')
                        setChangement('annuler')
                      }}
                    >
                      Annuler le rendez-vous
                    </button>
                  </div>
                </div>
                <p className="texte-secondaire">
                  À la demande du patient, jusqu’au début du rendez-vous. Chaque changement est écrit dans l’historique
                  à votre nom.
                </p>
                {changement === 'deplacer' && (
                  <Deplacement
                    rdv={rdv}
                    onDeplace={(nouveau) =>
                      termine(
                        nouveau,
                        `Rendez-vous déplacé au ${dateLongue(nouveau.debut)} à ${heure(nouveau.debut)}. Prévenez le patient.`,
                      )
                    }
                  />
                )}
              </section>
            )}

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

      {changement === 'annuler' && rdv && (
        <FenetreConfirmation
          titre="Annuler ce rendez-vous ?"
          libelleConfirmer="Oui, annuler"
          onConfirmer={annuler}
          onFermer={() => setChangement(null)}
          enCours={envoi}
          erreur={erreurAnnulation}
        >
          <p>
            {rdv.patient} avec {rdv.medecin}, le {dateLongue(rdv.debut)} à {heure(rdv.debut)}. Le créneau sera libéré.
          </p>
        </FenetreConfirmation>
      )}
    </div>
  )
}
