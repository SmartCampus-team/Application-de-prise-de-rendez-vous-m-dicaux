import { useState } from 'react'

import {
  ajouterSpecialite,
  listerSpecialitesAdmin,
  modifierSpecialite,
  supprimerSpecialite,
} from '../../api/adminSpecialites.js'
import { useChargement } from '../../hooks/useChargement.js'
import styles from './Admin.module.css'

function messageApi(erreur) {
  const detail = erreur?.details?.detail
  if (Array.isArray(detail) && detail[0]?.msg) return 'Le nom doit compter entre 2 et 100 caractères.'
  return erreur?.message ?? 'Erreur inattendue.'
}

function LigneSpecialite({ specialite, onChange, onMessage }) {
  const [edition, setEdition] = useState(false)
  const [nom, setNom] = useState(specialite.nom)
  const [confirmation, setConfirmation] = useState(false)
  const [envoi, setEnvoi] = useState(false)

  async function agir(action, succes) {
    setEnvoi(true)
    try {
      await action()
      onMessage({ type: 'succes', texte: succes })
      setEdition(false)
      setConfirmation(false)
      onChange()
    } catch (erreur) {
      onMessage({ type: 'erreur', texte: messageApi(erreur) })
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <tr>
      <td data-libelle="Nom">
        {edition ? (
          <form
            className={styles.edition}
            onSubmit={(e) => {
              e.preventDefault()
              agir(() => modifierSpecialite(specialite.id, { nom }), `« ${nom.trim()} » enregistrée.`)
            }}
          >
            <input value={nom} onChange={(e) => setNom(e.target.value)} aria-label="Nouveau nom" autoFocus />
            <button type="submit" className="bouton bouton--primaire" disabled={envoi}>
              Enregistrer
            </button>
            <button type="button" className="bouton bouton--contour" onClick={() => setEdition(false)}>
              Annuler
            </button>
          </form>
        ) : (
          <strong>{specialite.nom}</strong>
        )}
      </td>
      <td data-libelle="Médecins">{specialite.nb_medecins}</td>
      <td data-libelle="État">
        <span className={`${styles.etat} ${specialite.active ? styles.active : ''}`}>
          {specialite.active ? 'Active' : 'Désactivée'}
        </span>
      </td>
      <td data-libelle="Actions">
        {confirmation ? (
          <span className={styles.actions}>
            <span className="texte-petit">Supprimer définitivement ?</span>
            <button
              type="button"
              className="bouton bouton--danger"
              disabled={envoi}
              onClick={() => agir(() => supprimerSpecialite(specialite.id), `« ${specialite.nom} » supprimée.`)}
            >
              Oui, supprimer
            </button>
            <button type="button" className="bouton bouton--contour" onClick={() => setConfirmation(false)}>
              Non
            </button>
          </span>
        ) : (
          !edition && (
            <span className={styles.actions}>
              <button type="button" className={styles.action} onClick={() => setEdition(true)}>
                Renommer
              </button>
              <button
                type="button"
                className={styles.action}
                disabled={envoi}
                onClick={() =>
                  agir(
                    () => modifierSpecialite(specialite.id, { active: !specialite.active }),
                    specialite.active
                      ? `« ${specialite.nom} » désactivée : elle n’apparaît plus côté patient.`
                      : `« ${specialite.nom} » réactivée.`,
                  )
                }
              >
                {specialite.active ? 'Désactiver' : 'Réactiver'}
              </button>
              {specialite.nb_medecins === 0 && (
                <button
                  type="button"
                  className={`${styles.action} ${styles.danger}`}
                  onClick={() => setConfirmation(true)}
                >
                  Supprimer
                </button>
              )}
            </span>
          )
        )}
      </td>
    </tr>
  )
}

// Page « Spécialités » de l'espace administrateur (US25, BF23).
export default function SpecialitesPage() {
  const liste = useChargement((signal) => listerSpecialitesAdmin({ signal }), [])
  const [nouveauNom, setNouveauNom] = useState('')
  const [message, setMessage] = useState(null)
  const [envoi, setEnvoi] = useState(false)

  async function ajouter(evenement) {
    evenement.preventDefault()
    setEnvoi(true)
    setMessage(null)
    try {
      const creee = await ajouterSpecialite(nouveauNom)
      setMessage({ type: 'succes', texte: `« ${creee.nom} » ajoutée.` })
      setNouveauNom('')
      liste.recharger()
    } catch (erreur) {
      setMessage({ type: 'erreur', texte: messageApi(erreur) })
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <section className={styles.page} aria-labelledby="titre-specialites">
      <header>
        <h1 id="titre-specialites" className="titre-h1">
          Spécialités
        </h1>
        <p className="texte-secondaire">
          Les spécialités actives apparaissent en tuiles et dans les filtres de recherche des patients.
        </p>
      </header>

      <form className={`carte ${styles.ajout}`} onSubmit={ajouter}>
        <label htmlFor="nouvelle-specialite" className="texte-petit">
          Nouvelle spécialité
        </label>
        <div className={styles.ligneAjout}>
          <input
            id="nouvelle-specialite"
            value={nouveauNom}
            onChange={(e) => setNouveauNom(e.target.value)}
            placeholder="Par exemple : Rhumatologie"
          />
          <button type="submit" className="bouton bouton--primaire" disabled={envoi || nouveauNom.trim().length < 2}>
            Ajouter
          </button>
        </div>
      </form>

      {message && (
        <p className={`alerte alerte--${message.type}`} role={message.type === 'erreur' ? 'alert' : 'status'}>
          {message.texte}
        </p>
      )}
      {liste.erreur && <p className="alerte alerte--erreur">{liste.erreur.message}</p>}

      <div className={`carte ${styles.tableau}`}>
        <table>
          <thead>
            <tr>
              <th scope="col">Nom</th>
              <th scope="col">Médecins</th>
              <th scope="col">État</th>
              <th scope="col">Actions</th>
            </tr>
          </thead>
          <tbody>
            {(liste.donnees ?? []).map((specialite) => (
              <LigneSpecialite
                key={`${specialite.id}-${specialite.nom}`}
                specialite={specialite}
                onChange={liste.recharger}
                onMessage={setMessage}
              />
            ))}
          </tbody>
        </table>
        {liste.chargement && !liste.donnees && <p className={styles.chargement}>Chargement…</p>}
      </div>
    </section>
  )
}
