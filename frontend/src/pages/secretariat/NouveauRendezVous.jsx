import { useEffect, useId, useRef, useState } from 'react'

import { erreursParChamp } from '../../api/erreurs.js'
import { creerFichePatient, rechercherPatients, reserverPourUnPatient } from '../../api/secretariat.js'
import { dateLongue, heure } from '../../outils/dates.js'
import styles from './NouveauRendezVous.module.css'

const MOTIF_MAX = 200
const FICHE_VIDE = { prenom: '', nom: '', telephone: '', email: '', consentement: false }

function Champ({ libelle, erreur, children }) {
  return (
    <label className={styles.champ}>
      <span className="texte-petit">{libelle}</span>
      {children}
      {erreur && <span className={styles.erreurChamp}>{erreur}</span>}
    </label>
  )
}

/** Recherche d'un patient existant (US24), dans la fenêtre. */
function ChoixDuPatient({ onChoisir, onNouveau }) {
  const [saisie, setSaisie] = useState('')
  const [trouves, setTrouves] = useState(null)
  const [erreur, setErreur] = useState('')

  useEffect(() => {
    const q = saisie.trim()
    if (q.length < 2) return undefined
    const controleur = new AbortController()
    const minuteur = setTimeout(() => {
      rechercherPatients(q, { signal: controleur.signal })
        .then((resultats) => {
          setTrouves(resultats)
          setErreur('')
        })
        .catch((e) => e.name !== 'AbortError' && setErreur(e.message))
    }, 300)
    return () => {
      clearTimeout(minuteur)
      controleur.abort()
    }
  }, [saisie])

  const assezLong = saisie.trim().length >= 2
  return (
    <>
      <Champ libelle="Patient : nom, téléphone ou e-mail">
        <input type="search" value={saisie} onChange={(e) => setSaisie(e.target.value)} autoFocus />
      </Champ>
      {erreur && <p className="alerte alerte--erreur">{erreur}</p>}
      {assezLong && trouves?.length === 0 && <p className="texte-secondaire">Aucun patient ne correspond.</p>}
      {assezLong && trouves?.length > 0 && (
        <ul className={styles.trouves} aria-label="Patients trouvés">
          {trouves.map((p) => (
            <li key={p.id}>
              <button type="button" className={styles.trouve} onClick={() => onChoisir(p)}>
                <strong>
                  {p.prenom} {p.nom}
                </strong>
                <br />
                <span className="texte-petit texte-secondaire">
                  {p.telephone ?? 'Pas de téléphone'} · {p.email}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}
      <p className="texte-petit">
        Nouveau patient ?{' '}
        <button type="button" className={styles.lien} onClick={onNouveau}>
          Créer sa fiche
        </button>
      </p>
    </>
  )
}

/** Fiche d'un nouveau patient, sans mot de passe : il l'activera en créant son compte en ligne (US22). */
function NouvelleFiche({ onCreee, onRetour }) {
  const [fiche, setFiche] = useState(FICHE_VIDE)
  const [erreurs, setErreurs] = useState({})
  const [erreur, setErreur] = useState('')
  const [envoi, setEnvoi] = useState(false)
  const modifier = (champ) => (e) =>
    setFiche((f) => ({ ...f, [champ]: e.target.type === 'checkbox' ? e.target.checked : e.target.value }))

  async function creer() {
    setEnvoi(true)
    setErreur('')
    setErreurs({})
    try {
      onCreee(await creerFichePatient(fiche))
    } catch (e) {
      const parChamp = erreursParChamp(e)
      setErreurs(parChamp)
      if (Object.keys(parChamp).length === 0) setErreur(e.message)
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <>
      <div className={styles.grille}>
        <Champ libelle="Prénom" erreur={erreurs.prenom}>
          <input value={fiche.prenom} onChange={modifier('prenom')} autoFocus />
        </Champ>
        <Champ libelle="Nom" erreur={erreurs.nom}>
          <input value={fiche.nom} onChange={modifier('nom')} />
        </Champ>
        <Champ libelle="Téléphone" erreur={erreurs.telephone}>
          <input type="tel" value={fiche.telephone} onChange={modifier('telephone')} placeholder="06 00 00 00 00" />
        </Champ>
        <Champ libelle="Adresse e-mail" erreur={erreurs.email}>
          <input type="email" value={fiche.email} onChange={modifier('email')} />
        </Champ>
      </div>
      <label className={styles.case}>
        <input type="checkbox" checked={fiche.consentement} onChange={modifier('consentement')} />
        <span className="texte-petit">
          Le patient accepte le traitement de ses données personnelles (loi 09-08), lu au téléphone.
          {erreurs.consentement && <span className={styles.erreurChamp}> {erreurs.consentement}</span>}
        </span>
      </label>
      <p className="texte-petit texte-secondaire">
        La fiche n’a pas de mot de passe. Le patient pourra créer son compte en ligne avec la même adresse et le même
        numéro : il y retrouvera ses rendez-vous.
      </p>
      {erreur && (
        <p className="alerte alerte--erreur" role="alert">
          {erreur}
        </p>
      )}
      <div className={styles.boutons}>
        <button type="button" className="bouton bouton--contour" onClick={onRetour} disabled={envoi}>
          Rechercher plutôt
        </button>
        <button type="button" className="bouton bouton--secondaire" onClick={creer} disabled={envoi}>
          {envoi ? 'Création…' : 'Créer la fiche'}
        </button>
      </div>
    </>
  )
}

/**
 * Fenêtre « Nouveau rendez-vous » du planning (US22) : patient existant ou nouvelle fiche, motif, confirmation.
 * creneau : { medecin_id, medecin, debut, fin } ; onReserve(rendezVous) après l'enregistrement.
 */
export default function NouveauRendezVous({ creneau, onFermer, onReserve }) {
  const fenetre = useRef(null)
  const idTitre = useId()
  const [patient, setPatient] = useState(null)
  const [nouvelleFiche, setNouvelleFiche] = useState(false)
  const [motif, setMotif] = useState('')
  const [erreurMotif, setErreurMotif] = useState('')
  const [erreur, setErreur] = useState('')
  const [envoi, setEnvoi] = useState(false)

  useEffect(() => {
    const dialogue = fenetre.current
    dialogue?.showModal()
    return () => dialogue?.close()
  }, [])

  async function confirmer() {
    if (!motif.trim()) {
      setErreurMotif('Indiquez le motif de la consultation.')
      return
    }
    setEnvoi(true)
    setErreur('')
    setErreurMotif('')
    try {
      const demande = { patient_id: patient.id, medecin_id: creneau.medecin_id, debut: creneau.debut, motif }
      onReserve(await reserverPourUnPatient(demande))
    } catch (e) {
      const parChamp = erreursParChamp(e)
      if (parChamp.motif) setErreurMotif(parChamp.motif)
      else setErreur(e.message)
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <dialog
      ref={fenetre}
      className={styles.fenetre}
      aria-labelledby={idTitre}
      onCancel={(evenement) => {
        evenement.preventDefault() // Échap : c'est le parent qui ferme
        if (!envoi) onFermer()
      }}
    >
      <div className={styles.contenu}>
        <h2 id={idTitre} className="titre-h2">
          Nouveau rendez-vous
        </h2>
        <p className={styles.creneau}>
          {creneau.medecin} · {dateLongue(creneau.debut)} · {heure(creneau.debut)} – {heure(creneau.fin)}
        </p>

        {!patient && !nouvelleFiche && (
          <ChoixDuPatient onChoisir={setPatient} onNouveau={() => setNouvelleFiche(true)} />
        )}
        {!patient && nouvelleFiche && (
          <NouvelleFiche
            onCreee={(fiche) => {
              setPatient(fiche)
              setNouvelleFiche(false)
            }}
            onRetour={() => setNouvelleFiche(false)}
          />
        )}
        {patient && (
          <>
            <div className={styles.choisi}>
              <span>
                <strong>
                  {patient.prenom} {patient.nom}
                </strong>
                <br />
                <span className="texte-petit texte-secondaire">
                  {patient.telephone ?? 'Pas de téléphone'} · {patient.email}
                  {!patient.compte_en_ligne && ' · fiche sans compte en ligne'}
                </span>
              </span>
              <button type="button" className={styles.lien} onClick={() => setPatient(null)} disabled={envoi}>
                Changer
              </button>
            </div>
            <Champ libelle="Motif de la consultation" erreur={erreurMotif}>
              <textarea
                rows={3}
                maxLength={MOTIF_MAX}
                value={motif}
                onChange={(e) => {
                  setMotif(e.target.value)
                  setErreurMotif('')
                }}
                autoFocus
              />
              <span className="texte-legende texte-secondaire">
                {motif.length} / {MOTIF_MAX} caractères
              </span>
            </Champ>
          </>
        )}

        {erreur && (
          <p className="alerte alerte--erreur" role="alert">
            {erreur}
          </p>
        )}
        <div className={styles.boutons}>
          <button type="button" className="bouton bouton--contour" onClick={onFermer} disabled={envoi}>
            Annuler
          </button>
          <button type="button" className="bouton bouton--primaire" onClick={confirmer} disabled={!patient || envoi}>
            {envoi ? 'Enregistrement…' : 'Confirmer le rendez-vous'}
          </button>
        </div>
      </div>
    </dialog>
  )
}
