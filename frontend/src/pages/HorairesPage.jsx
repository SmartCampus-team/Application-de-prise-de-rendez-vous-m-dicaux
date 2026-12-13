import { useState } from 'react'

import { enregistrerHoraires, lireHoraires, listerMedecinsGeres } from '../api/horaires.js'
import { ROLES } from '../auth/roles.js'
import { useAuth } from '../auth/useAuth.js'
import { useChargement } from '../hooks/useChargement.js'
import styles from './HorairesPage.module.css'

const JOURS = ['Lundi', 'Mardi', 'Mercredi', 'Jeudi', 'Vendredi', 'Samedi', 'Dimanche']
const DUREES = [10, 15, 20, 30, 45, 60]

// « 09:00:00 » (API) → « 09:00 » (champ heure)
const versChamp = (horaire) => ({
  ...horaire,
  heure_debut: horaire.heure_debut.slice(0, 5),
  heure_fin: horaire.heure_fin.slice(0, 5),
})

// Mêmes règles que l'API : début avant fin, pas de chevauchement dans une journée.
function erreursParJour(plages) {
  const erreurs = {}
  for (let jour = 0; jour < 7; jour += 1) {
    const duJour = plages
      .filter((p) => p.jour_semaine === jour)
      .sort((a, b) => a.heure_debut.localeCompare(b.heure_debut))
    if (duJour.some((p) => !p.heure_debut || !p.heure_fin || p.heure_debut >= p.heure_fin)) {
      erreurs[jour] = 'La fin de chaque plage doit être après son début.'
    } else if (duJour.some((p, i) => i > 0 && p.heure_debut < duJour[i - 1].heure_fin)) {
      erreurs[jour] = 'Deux plages se chevauchent.'
    }
  }
  return erreurs
}

function messageApi(erreur) {
  const detail = erreur?.details?.detail
  if (Array.isArray(detail) && detail[0]?.msg) return String(detail[0].msg).replace(/^Value error, /, '')
  return erreur?.message ?? 'Erreur inattendue.'
}

// Formulaire d'un médecin ; recréé (key) quand la secrétaire change de médecin.
function FormulaireHoraires({ horaires }) {
  const [duree, setDuree] = useState(horaires.duree_creneau_minutes)
  const [plages, setPlages] = useState(() => horaires.plages.map((p, i) => ({ ...versChamp(p), cle: i })))
  const [envoi, setEnvoi] = useState(false)
  const [message, setMessage] = useState(null)
  const erreurs = erreursParJour(plages)

  const modifier = (cle, champ, valeur) => {
    setMessage(null)
    setPlages((liste) => liste.map((p) => (p.cle === cle ? { ...p, [champ]: valeur } : p)))
  }
  const supprimer = (cle) => {
    setMessage(null)
    setPlages((liste) => liste.filter((p) => p.cle !== cle))
  }
  const ajouter = (jour) => {
    setMessage(null)
    const derniere = plages
      .filter((p) => p.jour_semaine === jour)
      .sort((a, b) => b.heure_fin.localeCompare(a.heure_fin))[0]
    const [debut, fin] = derniere
      ? [derniere.heure_fin < '14:00' ? '14:00' : derniere.heure_fin, '17:00']
      : ['09:00', '12:00']
    setPlages((liste) => [
      ...liste,
      { jour_semaine: jour, heure_debut: debut, heure_fin: fin > debut ? fin : '23:59', cle: Date.now() },
    ])
  }

  async function enregistrer(evenement) {
    evenement.preventDefault()
    if (Object.keys(erreurs).length > 0) return
    setEnvoi(true)
    setMessage(null)
    try {
      const corps = { duree_creneau_minutes: Number(duree), plages: plages.map(({ cle: _cle, ...plage }) => plage) }
      await enregistrerHoraires(horaires.medecin_id, corps)
      setMessage({ type: 'succes', texte: 'Horaires enregistrés. Les nouveaux créneaux sont visibles des patients.' })
    } catch (erreur) {
      setMessage({ type: 'erreur', texte: messageApi(erreur) })
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <form className={`carte ${styles.formulaire}`} onSubmit={enregistrer} noValidate>
      <label className={styles.duree}>
        <span className="texte-petit">Durée d’un créneau</span>
        <select value={duree} onChange={(e) => setDuree(e.target.value)}>
          {DUREES.map((minutes) => (
            <option key={minutes} value={minutes}>
              {minutes} minutes
            </option>
          ))}
        </select>
      </label>

      <ul className={styles.semaine}>
        {JOURS.map((nomJour, jour) => {
          const duJour = plages.filter((p) => p.jour_semaine === jour)
          return (
            <li key={nomJour} className={styles.jour}>
              <span className={`titre-h3 ${styles.nomJour}`}>{nomJour}</span>
              <div className={styles.plages}>
                {duJour.length === 0 && <span className="texte-secondaire">Fermé</span>}
                {duJour.map((plage) => (
                  <span key={plage.cle} className={styles.plage}>
                    <input
                      type="time"
                      step="900"
                      aria-label={`${nomJour}, début`}
                      value={plage.heure_debut}
                      onChange={(e) => modifier(plage.cle, 'heure_debut', e.target.value)}
                    />
                    <span aria-hidden="true">–</span>
                    <input
                      type="time"
                      step="900"
                      aria-label={`${nomJour}, fin`}
                      value={plage.heure_fin}
                      onChange={(e) => modifier(plage.cle, 'heure_fin', e.target.value)}
                    />
                    <button
                      type="button"
                      className={styles.supprimer}
                      onClick={() => supprimer(plage.cle)}
                      aria-label={`Supprimer la plage ${plage.heure_debut}–${plage.heure_fin} du ${nomJour.toLowerCase()}`}
                    >
                      ✕
                    </button>
                  </span>
                ))}
                {erreurs[jour] && <span className={`texte-legende ${styles.erreur}`}>{erreurs[jour]}</span>}
              </div>
              <button type="button" className={`texte-petit ${styles.ajouter}`} onClick={() => ajouter(jour)}>
                + Ajouter
              </button>
            </li>
          )
        })}
      </ul>

      <p className="alerte alerte--info">Modifier les horaires ne supprime aucun rendez-vous déjà pris.</p>
      {message && (
        <p className={`alerte alerte--${message.type}`} role={message.type === 'erreur' ? 'alert' : 'status'}>
          {message.texte}
        </p>
      )}

      <div className={styles.actions}>
        <button type="submit" className="bouton bouton--primaire" disabled={envoi || Object.keys(erreurs).length > 0}>
          {envoi ? 'Enregistrement…' : 'Enregistrer'}
        </button>
      </div>
    </form>
  )
}

// Page « Mes horaires » (US08) : le médecin gère ses horaires, la secrétaire ceux de tous les médecins.
export default function HorairesPage() {
  const { utilisateur } = useAuth()
  const estSecretaire = utilisateur?.role === ROLES.SECRETAIRE
  const medecins = useChargement((signal) => listerMedecinsGeres({ signal }), [])
  const [medecinChoisi, setMedecinChoisi] = useState(null)
  const medecinId = medecinChoisi ?? medecins.donnees?.[0]?.id ?? null
  const horaires = useChargement(
    (signal) => (medecinId ? lireHoraires(medecinId, { signal }) : Promise.resolve(null)),
    [medecinId],
  )

  return (
    <div className="conteneur">
      <header className={styles.entete}>
        <h1 className="titre-h1">{estSecretaire ? 'Horaires des médecins' : 'Mes horaires de consultation'}</h1>
        <p className="texte-secondaire">Les patients ne peuvent réserver que pendant ces plages.</p>
      </header>

      {medecins.erreur && <p className="alerte alerte--erreur">{medecins.erreur.message}</p>}

      {estSecretaire && medecins.donnees?.length > 0 && (
        <label className={styles.choixMedecin}>
          <span className="texte-petit">Médecin</span>
          <select value={medecinId ?? ''} onChange={(e) => setMedecinChoisi(Number(e.target.value))}>
            {medecins.donnees.map((m) => (
              <option key={m.id} value={m.id}>
                {m.nom_affiche}
              </option>
            ))}
          </select>
        </label>
      )}

      {horaires.erreur && <p className="alerte alerte--erreur">{horaires.erreur.message}</p>}
      {horaires.chargement && !horaires.donnees && (
        <p className="texte-secondaire" role="status">
          Chargement des horaires…
        </p>
      )}
      {horaires.donnees && horaires.donnees.medecin_id === medecinId && (
        <FormulaireHoraires key={medecinId} horaires={horaires.donnees} />
      )}
    </div>
  )
}
