import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router'

import { listerMedecins, listerSpecialites } from '../../api/medecins.js'
import { lirePlanning } from '../../api/secretariat.js'
import GrilleAgenda from '../../components/agenda/GrilleAgenda.jsx'
import { useAuth } from '../../auth/useAuth.js'
import { useChargement } from '../../hooks/useChargement.js'
import { ajouterJours, dateLongue, heure } from '../../outils/dates.js'
import DernieresActions from './DernieresActions.jsx'
import NouveauRendezVous from './NouveauRendezVous.jsx'
import styles from './Secretariat.module.css'

const FORME_DATE = /^\d{4}-\d{2}-\d{2}$/
const majuscule = (texte) => texte.charAt(0).toUpperCase() + texte.slice(1)

// Espace secrétariat (écran 12) : planning du jour de tous les médecins (US21), puis journal des actions (T11).
// Jour et filtres sont gardés dans l'adresse : ?date=2026-12-16&specialite=cardiologie&medecin=3
export default function EspaceSecretariatPage() {
  const { utilisateur } = useAuth()
  const navigate = useNavigate()
  const [parametres, setParametres] = useSearchParams()
  const date = FORME_DATE.test(parametres.get('date') ?? '') ? parametres.get('date') : ''
  const specialite = parametres.get('specialite') ?? ''
  const medecin = parametres.get('medecin') ?? ''

  const planning = useChargement(
    (signal) => lirePlanning({ date, specialite, medecin }, { signal }),
    [date, specialite, medecin],
  )
  const specialites = useChargement((signal) => listerSpecialites({ signal }), [])
  const medecins = useChargement((signal) => listerMedecins({ specialite }, { signal }), [specialite])
  const donnees = planning.donnees
  const jour = date || donnees?.aujourdhui
  const [creneau, setCreneau] = useState(null) // créneau libre choisi pour un nouveau rendez-vous (US22)
  const [message, setMessage] = useState(null)
  const [versionDuJournal, setVersionDuJournal] = useState(0) // relit le journal après un nouveau rendez-vous

  function ouvrir(entree, colonne) {
    if (entree.type === 'rendez_vous') {
      navigate(`/espace-secretariat/rendez-vous/${entree.rendez_vous.id}`, {
        state: { retour: `/espace-secretariat?${parametres}` },
      })
    } else {
      setMessage(null)
      setCreneau({ medecin_id: colonne.cle, medecin: colonne.titre, debut: entree.debut, fin: entree.fin })
    }
  }

  function reserve(rendezVous) {
    setCreneau(null)
    setMessage(rendezVous)
    planning.recharger()
    setVersionDuJournal((v) => v + 1)
  }

  function changer(champs) {
    const suite = new URLSearchParams(parametres)
    for (const [cle, valeur] of Object.entries(champs)) {
      if (valeur) suite.set(cle, valeur)
      else suite.delete(cle)
    }
    setParametres(suite)
  }

  return (
    <div className="conteneur">
      <section className={styles.page} aria-labelledby="titre-secretariat">
        <header className={styles.entete}>
          <div>
            <h1 id="titre-secretariat" className="titre-h1">
              Espace secrétariat
            </h1>
            <p className="texte-secondaire">
              Bonjour {utilisateur?.prenom}. Cliquez sur un créneau libre pour prendre un rendez-vous.
            </p>
          </div>
          <div className={styles.navigation}>
            <Link to="/espace-secretariat/patients" className="bouton bouton--primaire">
              Rechercher un patient
            </Link>
            <Link to="/horaires" className="bouton bouton--contour">
              Gérer les horaires des médecins
            </Link>
          </div>
        </header>

        <section className={`carte ${styles.bloc}`} aria-labelledby="titre-planning">
          <div className={styles.barre}>
            <div className={styles.navigation}>
              <button
                type="button"
                className="bouton bouton--contour"
                aria-label="Jour précédent"
                disabled={!jour}
                onClick={() => changer({ date: ajouterJours(jour, -1) })}
              >
                ‹
              </button>
              <button type="button" className="bouton bouton--secondaire" onClick={() => changer({ date: '' })}>
                Aujourd’hui
              </button>
              <button
                type="button"
                className="bouton bouton--contour"
                aria-label="Jour suivant"
                disabled={!jour}
                onClick={() => changer({ date: ajouterJours(jour, 1) })}
              >
                ›
              </button>
              <input
                type="date"
                className={styles.choixJour}
                aria-label="Choisir un jour"
                value={jour ?? ''}
                onChange={(e) => FORME_DATE.test(e.target.value) && changer({ date: e.target.value })}
              />
            </div>
            <div className={styles.filtres}>
              <label>
                <span className="texte-petit">Spécialité</span>
                <select value={specialite} onChange={(e) => changer({ specialite: e.target.value, medecin: '' })}>
                  <option value="">Toutes</option>
                  {(specialites.donnees ?? []).map((s) => (
                    <option key={s.slug} value={s.slug}>
                      {s.nom}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                <span className="texte-petit">Médecin</span>
                <select value={medecin} onChange={(e) => changer({ medecin: e.target.value })}>
                  <option value="">Tous</option>
                  {(medecins.donnees ?? []).map((m) => (
                    <option key={m.id} value={m.id}>
                      Dr {m.prenom} {m.nom}
                    </option>
                  ))}
                </select>
              </label>
            </div>
          </div>

          <div className={styles.entete}>
            <div>
              <h2 id="titre-planning" className={`titre-h2 ${styles.titreJour}`}>
                <span>{jour ? majuscule(dateLongue(jour)) : 'Planning'}</span>
                {jour && jour === donnees?.aujourdhui && <span className={styles.pastille}>Aujourd’hui</span>}
              </h2>
              {donnees && (
                <p className="texte-secondaire" role="status">
                  {donnees.compteurs.rendez_vous} rendez-vous · {donnees.compteurs.creneaux_libres} créneaux libres à
                  venir · {donnees.compteurs.annulations} annulation{donnees.compteurs.annulations > 1 ? 's' : ''}
                </p>
              )}
            </div>
            <button type="button" className="bouton bouton--contour" onClick={planning.recharger}>
              Actualiser
            </button>
          </div>

          {message && (
            <p className="alerte alerte--succes" role="status">
              Rendez-vous de {message.patient} avec {message.medecin} enregistré le {dateLongue(message.debut)} à{' '}
              {heure(message.debut)}. <Link to={`/espace-secretariat/rendez-vous/${message.id}`}>Voir le détail</Link>
            </p>
          )}
          {planning.erreur && <p className="alerte alerte--erreur">{planning.erreur.message}</p>}
          {planning.chargement && !donnees && (
            <p className="texte-secondaire" role="status">
              Chargement du planning…
            </p>
          )}
          {donnees?.medecins.length === 0 && (
            <p className="texte-secondaire">Aucun médecin ne correspond à ces filtres.</p>
          )}
          {donnees?.medecins.length > 0 && (
            <GrilleAgenda
              colonnes={donnees.medecins.map((c) => ({
                cle: c.medecin_id,
                titre: c.medecin,
                sousTitre: c.specialites.join(', '),
                entrees: c.entrees,
                consultation: c.consultation,
              }))}
              estCliquable={(entree) => entree.type === 'rendez_vous' || (entree.type === 'libre' && !entree.passe)}
              onEntree={ouvrir}
            />
          )}
        </section>

        <DernieresActions key={versionDuJournal} />
        {creneau && <NouveauRendezVous creneau={creneau} onFermer={() => setCreneau(null)} onReserve={reserve} />}
      </section>
    </div>
  )
}
