import { useState } from 'react'
import { Link, useSearchParams } from 'react-router'

import { lireMedecin } from '../api/disponibilites.js'
import { erreursParChamp } from '../api/erreurs.js'
import { reserver } from '../api/rendezVous.js'
import { useChargement } from '../hooks/useChargement.js'
import { dateLongue, heure, heureFin } from '../outils/dates.js'
import styles from './RecapitulatifPage.module.css'

const MOTIF_MAX = 200
const FORME_CRENEAU = /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?$/

// Écran 07 « Récapitulatif » du prototype, en version site web (US10).
// Adresse : /reserver?medecin=3&debut=2026-12-08T09:00:00 (créneau choisi sur la fiche du médecin).
export default function RecapitulatifPage() {
  const [parametres] = useSearchParams()
  const medecinId = parametres.get('medecin') ?? ''
  const debut = parametres.get('debut') ?? ''
  const creneauValide = /^\d+$/.test(medecinId) && FORME_CRENEAU.test(debut)

  const fiche = useChargement(
    (signal) => (creneauValide ? lireMedecin(medecinId, { signal }) : Promise.resolve(null)),
    [medecinId, creneauValide],
  )
  const [motif, setMotif] = useState('')
  const [erreurMotif, setErreurMotif] = useState('')
  const [erreurServeur, setErreurServeur] = useState('')
  const [creneauPerdu, setCreneauPerdu] = useState(false)
  const [envoi, setEnvoi] = useState(false)
  const [reserve, setReserve] = useState(null)

  if (!creneauValide) {
    return (
      <div className="conteneur">
        <div className={`carte ${styles.carte}`}>
          <h1 className="titre-h1">Aucun créneau choisi</h1>
          <p className="texte-secondaire">Choisissez d’abord un médecin, puis un créneau libre.</p>
          <Link to="/medecins" className="bouton bouton--primaire">
            Trouver un médecin
          </Link>
        </div>
      </div>
    )
  }

  const medecin = fiche.donnees
  const jour = debut.slice(0, 10)
  const autresCreneaux = `/medecins/${medecinId}?date=${jour}` // créneaux libres du même jour, rechargés

  async function confirmer(evenement) {
    evenement.preventDefault()
    setErreurServeur('')
    if (!motif.trim()) {
      setErreurMotif('Indiquez le motif de la consultation.')
      return
    }
    setErreurMotif('')
    setEnvoi(true)
    try {
      setReserve(await reserver({ medecinId, debut, motif: motif.trim() }))
    } catch (erreur) {
      const parChamp = erreursParChamp(erreur)
      if (parChamp.motif) {
        setErreurMotif(parChamp.motif)
      } else {
        setErreurServeur(erreur.message)
        // 409 : un autre patient a validé ce créneau juste avant (US11) ou autre rendez-vous (RG06) ;
        // 422 : créneau hors délai (RG07). Dans tous les cas, il faut choisir un autre créneau.
        setCreneauPerdu(erreur.statut === 409 || erreur.statut === 422)
      }
    } finally {
      setEnvoi(false)
    }
  }

  if (reserve) {
    return (
      <div className="conteneur">
        <div className={`carte ${styles.carte}`}>
          <p className="alerte alerte--succes" role="status">
            Votre rendez-vous est réservé : {reserve.medecin}, le {dateLongue(reserve.debut)} à {heure(reserve.debut)}.
          </p>
          <Link to="/" className="bouton bouton--primaire">
            Retour à l’accueil
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="conteneur">
      <Link to={autresCreneaux} className={`texte-petit ${styles.retour}`}>
        ← Changer de créneau
      </Link>
      <section className={`carte ${styles.carte}`} aria-labelledby="titre-recapitulatif">
        <div>
          <p className={`texte-legende ${styles.etape}`}>Dernière étape</p>
          <h1 id="titre-recapitulatif" className="titre-h1">
            Récapitulatif du rendez-vous
          </h1>
        </div>

        {fiche.erreur && <p className="alerte alerte--erreur">{fiche.erreur.message}</p>}
        <dl className={styles.resume}>
          <dt>Médecin</dt>
          <dd>{medecin ? medecin.nom_affiche : '…'}</dd>
          <dt>Spécialité</dt>
          <dd>{medecin ? medecin.specialites.map((s) => s.nom).join(', ') : '…'}</dd>
          <dt>Date</dt>
          <dd className={styles.date}>{dateLongue(jour)}</dd>
          <dt>Heure</dt>
          <dd>
            {heure(debut)}
            {medecin &&
              ` – ${heureFin(debut, medecin.duree_creneau_minutes)} (${medecin.duree_creneau_minutes} minutes)`}
          </dd>
          <dt>Lieu</dt>
          <dd>Clinique Atlas</dd>
        </dl>

        {erreurServeur && (
          <div className={`alerte alerte--erreur ${styles.alerte}`} role="alert">
            <p>{erreurServeur}</p>
            {creneauPerdu && (
              <Link to={autresCreneaux} className="bouton bouton--secondaire">
                Voir les créneaux libres de ce jour
              </Link>
            )}
          </div>
        )}

        <form className="formulaire" onSubmit={confirmer} noValidate>
          <div className={styles.champ}>
            <label htmlFor="motif">Motif de la consultation</label>
            <textarea
              id="motif"
              name="motif"
              className={styles.motif}
              maxLength={MOTIF_MAX}
              placeholder="Par exemple : contrôle annuel, douleurs au genou depuis une semaine…"
              value={motif}
              onChange={(evenement) => {
                setMotif(evenement.target.value)
                setErreurMotif('')
              }}
              aria-invalid={erreurMotif ? true : undefined}
              aria-describedby="motif-aide motif-erreur"
            />
            <span id="motif-aide" className={`texte-legende texte-secondaire ${styles.compteur}`}>
              {motif.length} / {MOTIF_MAX} caractères
            </span>
            {erreurMotif && (
              <span id="motif-erreur" className={`texte-petit ${styles.erreur}`}>
                {erreurMotif}
              </span>
            )}
          </div>
          <div className={styles.actions}>
            <button type="submit" className="bouton bouton--primaire" disabled={envoi || !medecin || creneauPerdu}>
              {envoi ? 'Réservation…' : 'Confirmer le rendez-vous'}
            </button>
            <Link to={autresCreneaux} className="bouton bouton--contour">
              Changer de créneau
            </Link>
          </div>
        </form>
      </section>
    </div>
  )
}
