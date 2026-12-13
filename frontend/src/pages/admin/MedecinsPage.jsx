import { useState } from 'react'

import { ajouterMedecin, listerMedecinsAdmin, modifierMedecin } from '../../api/adminMedecins.js'
import { listerSpecialitesAdmin } from '../../api/adminSpecialites.js'
import { useChargement } from '../../hooks/useChargement.js'
import styles from './Admin.module.css'

const DUREES = [10, 15, 20, 30, 45, 60]
const VIDE = {
  prenom: '',
  nom: '',
  email: '',
  telephone: '',
  presentation: '',
  duree_creneau_minutes: 30,
  specialite_ids: [],
}

function messageApi(erreur) {
  const detail = erreur?.details?.detail
  if (Array.isArray(detail) && detail.length > 0) {
    const champ = detail[0].loc?.at(-1)
    const libelles = {
      email: 'Adresse e-mail',
      telephone: 'Téléphone',
      specialite_ids: 'Spécialités',
      prenom: 'Prénom',
      nom: 'Nom',
    }
    return `${libelles[champ] ?? 'Formulaire'} : ${String(detail[0].msg).replace(/^Value error, /, '')}`
  }
  return erreur?.message ?? 'Erreur inattendue.'
}

function FormulaireMedecin({ medecin, specialites, onTermine, onAnnuler }) {
  const [valeurs, setValeurs] = useState(() =>
    medecin
      ? {
          ...VIDE,
          ...medecin,
          telephone: medecin.telephone ?? '',
          presentation: medecin.presentation ?? '',
          specialite_ids: medecin.specialites.map((s) => s.id),
        }
      : VIDE,
  )
  const [erreur, setErreur] = useState('')
  const [envoi, setEnvoi] = useState(false)

  const modifier = (champ) => (e) => setValeurs((v) => ({ ...v, [champ]: e.target.value }))
  const basculerSpecialite = (id) =>
    setValeurs((v) => ({
      ...v,
      specialite_ids: v.specialite_ids.includes(id)
        ? v.specialite_ids.filter((x) => x !== id)
        : [...v.specialite_ids, id],
    }))

  async function envoyer(evenement) {
    evenement.preventDefault()
    if (valeurs.specialite_ids.length === 0) {
      setErreur('Choisissez au moins une spécialité.')
      return
    }
    setEnvoi(true)
    setErreur('')
    const corps = {
      prenom: valeurs.prenom,
      nom: valeurs.nom,
      email: valeurs.email,
      telephone: valeurs.telephone.trim() || null,
      presentation: valeurs.presentation,
      duree_creneau_minutes: Number(valeurs.duree_creneau_minutes),
      specialite_ids: valeurs.specialite_ids,
    }
    try {
      const resultat = medecin ? await modifierMedecin(medecin.id, corps) : await ajouterMedecin(corps)
      onTermine(resultat)
    } catch (e) {
      setErreur(messageApi(e))
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <form className={`carte ${styles.formulaire}`} onSubmit={envoyer} noValidate>
      <h2 className="titre-h2">{medecin ? `Modifier Dr ${medecin.prenom} ${medecin.nom}` : 'Ajouter un médecin'}</h2>
      {erreur && (
        <p className="alerte alerte--erreur" role="alert">
          {erreur}
        </p>
      )}
      <div className={styles.grilleChamps}>
        <label className={styles.champ}>
          <span className="texte-petit">Prénom</span>
          <input value={valeurs.prenom} onChange={modifier('prenom')} required />
        </label>
        <label className={styles.champ}>
          <span className="texte-petit">Nom</span>
          <input value={valeurs.nom} onChange={modifier('nom')} required />
        </label>
        <label className={styles.champ}>
          <span className="texte-petit">Adresse e-mail (identifiant de connexion)</span>
          <input type="email" value={valeurs.email} onChange={modifier('email')} required />
        </label>
        <label className={styles.champ}>
          <span className="texte-petit">Téléphone (facultatif)</span>
          <input type="tel" value={valeurs.telephone} onChange={modifier('telephone')} placeholder="05 22 00 00 00" />
        </label>
        <label className={styles.champ}>
          <span className="texte-petit">Durée d’un créneau</span>
          <select value={valeurs.duree_creneau_minutes} onChange={modifier('duree_creneau_minutes')}>
            {DUREES.map((d) => (
              <option key={d} value={d}>
                {d} minutes
              </option>
            ))}
          </select>
        </label>
      </div>
      <fieldset className={styles.specialites}>
        <legend className="texte-petit">Spécialités (au moins une)</legend>
        {specialites.map((s) => (
          <label key={s.id} className={styles.caseSpecialite}>
            <input
              type="checkbox"
              checked={valeurs.specialite_ids.includes(s.id)}
              onChange={() => basculerSpecialite(s.id)}
            />
            {s.nom}
          </label>
        ))}
      </fieldset>
      <label className={styles.champ}>
        <span className="texte-petit">Présentation (visible des patients)</span>
        <textarea rows={3} value={valeurs.presentation} onChange={modifier('presentation')} maxLength={1000} />
      </label>
      <div className={styles.boutons}>
        <button type="button" className="bouton bouton--contour" onClick={onAnnuler}>
          Annuler
        </button>
        <button type="submit" className="bouton bouton--primaire" disabled={envoi}>
          {envoi ? 'Enregistrement…' : 'Enregistrer'}
        </button>
      </div>
    </form>
  )
}

// Page « Médecins » de l'espace administrateur (US26, BF22).
export default function MedecinsPage() {
  const liste = useChargement((signal) => listerMedecinsAdmin({ signal }), [])
  const specialites = useChargement((signal) => listerSpecialitesAdmin({ signal }), [])
  const [formulaire, setFormulaire] = useState(null) // null, 'nouveau' ou le médecin modifié
  const [message, setMessage] = useState(null)

  const specialitesActives = (specialites.donnees ?? []).filter((s) => s.active)

  function termine(resultat) {
    setFormulaire(null)
    liste.recharger()
    setMessage(
      resultat.mot_de_passe_provisoire
        ? {
            type: 'info',
            texte: `Dr ${resultat.prenom} ${resultat.nom} ajouté(e). Mot de passe provisoire à lui communiquer : `,
            code: resultat.mot_de_passe_provisoire,
          }
        : { type: 'succes', texte: `Dr ${resultat.prenom} ${resultat.nom} enregistré(e).` },
    )
  }

  async function basculerActif(medecin) {
    setMessage(null)
    try {
      await modifierMedecin(medecin.id, { actif: !medecin.actif })
      setMessage({
        type: 'succes',
        texte: medecin.actif
          ? `Dr ${medecin.prenom} ${medecin.nom} désactivé(e) : il n’apparaît plus dans la recherche. Ses rendez-vous restent visibles.`
          : `Dr ${medecin.prenom} ${medecin.nom} réactivé(e).`,
      })
      liste.recharger()
    } catch (erreur) {
      setMessage({ type: 'erreur', texte: messageApi(erreur) })
    }
  }

  return (
    <section className={styles.page} aria-labelledby="titre-medecins">
      <header className={styles.enteteAvecAction}>
        <div>
          <h1 id="titre-medecins" className="titre-h1">
            Médecins
          </h1>
          <p className="texte-secondaire">Un médecin désactivé n’apparaît plus dans la recherche des patients.</p>
        </div>
        {!formulaire && (
          <button type="button" className="bouton bouton--primaire" onClick={() => setFormulaire('nouveau')}>
            + Ajouter un médecin
          </button>
        )}
      </header>

      {message && (
        <p className={`alerte alerte--${message.type}`} role={message.type === 'erreur' ? 'alert' : 'status'}>
          {message.texte}
          {message.code && <code className={styles.code}>{message.code}</code>}
        </p>
      )}

      {formulaire && (
        <FormulaireMedecin
          key={formulaire === 'nouveau' ? 'nouveau' : formulaire.id}
          medecin={formulaire === 'nouveau' ? null : formulaire}
          specialites={specialitesActives}
          onTermine={termine}
          onAnnuler={() => setFormulaire(null)}
        />
      )}

      {liste.erreur && <p className="alerte alerte--erreur">{liste.erreur.message}</p>}

      <div className={`carte ${styles.tableau}`}>
        <table>
          <thead>
            <tr>
              <th scope="col">Médecin</th>
              <th scope="col">Spécialités</th>
              <th scope="col">Créneau</th>
              <th scope="col">État</th>
              <th scope="col">Actions</th>
            </tr>
          </thead>
          <tbody>
            {(liste.donnees ?? []).map((medecin) => (
              <tr key={medecin.id}>
                <td data-libelle="Médecin">
                  <span className={styles.identite}>
                    <strong>
                      Dr {medecin.prenom} {medecin.nom}
                    </strong>
                    <span className="texte-legende texte-secondaire">{medecin.email}</span>
                  </span>
                </td>
                <td data-libelle="Spécialités">{medecin.specialites.map((s) => s.nom).join(', ')}</td>
                <td data-libelle="Créneau">{medecin.duree_creneau_minutes} min</td>
                <td data-libelle="État">
                  <span className={`${styles.etat} ${medecin.actif ? styles.active : ''}`}>
                    {medecin.actif ? 'Actif' : 'Désactivé'}
                  </span>
                </td>
                <td data-libelle="Actions">
                  <span className={styles.actions}>
                    <button type="button" className={styles.action} onClick={() => setFormulaire(medecin)}>
                      Modifier
                    </button>
                    <button
                      type="button"
                      className={`${styles.action} ${medecin.actif ? styles.danger : ''}`}
                      onClick={() => basculerActif(medecin)}
                    >
                      {medecin.actif ? 'Désactiver' : 'Réactiver'}
                    </button>
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {liste.chargement && !liste.donnees && <p className={styles.chargement}>Chargement…</p>}
      </div>
    </section>
  )
}
