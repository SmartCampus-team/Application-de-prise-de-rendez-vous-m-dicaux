import { useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router'

import { lireCreneaux, lireMedecin } from '../api/disponibilites.js'
import { useAuth } from '../auth/useAuth.js'
import CreneauHoraire from '../components/CreneauHoraire.jsx'
import SelecteurJour from '../components/SelecteurJour.jsx'
import { useChargement } from '../hooks/useChargement.js'
import { dateLongue, heure, jourDeLaSemaine, joursEntre } from '../outils/dates.js'
import styles from './ProfilMedecinPage.module.css'

// Écran 06 « Profil médecin et disponibilités » du prototype, en version site web (US09).
export default function ProfilMedecinPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { utilisateur } = useAuth()
  const peutReserver = !utilisateur || utilisateur.role === 'patient'
  const [parametres] = useSearchParams()
  // ?date=AAAA-MM-JJ : jour à afficher en arrivant, par exemple après « Ce créneau vient d'être réservé » (US11)
  const dateDemandee = /^\d{4}-\d{2}-\d{2}$/.test(parametres.get('date') ?? '') ? parametres.get('date') : null
  const [jourChoisi, setJourChoisi] = useState(dateDemandee) // null : aujourd'hui, décidé par l'API
  const [creneauChoisi, setCreneauChoisi] = useState(null)

  const fiche = useChargement((signal) => lireMedecin(id, { signal }), [id])
  const dispo = useChargement((signal) => lireCreneaux(id, jourChoisi, { signal }), [id, jourChoisi])

  const medecin = fiche.donnees
  const jours = dispo.donnees ? joursEntre(dispo.donnees.aujourdhui, dispo.donnees.dernier_jour_reservable) : []
  const jourAffiche = jourChoisi ?? dispo.donnees?.date
  const creneauDuJour = creneauChoisi?.debut.startsWith(jourAffiche) ? creneauChoisi : null

  function choisirJour(jour) {
    setJourChoisi(jour)
    setCreneauChoisi(null)
  }

  if (fiche.erreur) {
    return (
      <div className="conteneur">
        <div className={`carte ${styles.message}`}>
          <h1 className="titre-h1">{fiche.erreur.statut === 404 ? 'Médecin introuvable' : 'Erreur'}</h1>
          <p className="texte-secondaire">{fiche.erreur.message}</p>
          <Link to="/medecins" className="bouton bouton--primaire">
            Voir tous les médecins
          </Link>
        </div>
      </div>
    )
  }

  return (
    <div className="conteneur">
      <Link to="/medecins" className={`texte-petit ${styles.retour}`}>
        ← Tous les médecins
      </Link>

      <div className={styles.colonnes}>
        <section className={`carte ${styles.profil}`} aria-labelledby="nom-medecin">
          {!medecin ? (
            <p className="texte-secondaire" role="status">
              Chargement…
            </p>
          ) : (
            <>
              <span className={styles.avatar} aria-hidden="true">
                {medecin.initiales}
              </span>
              <h1 id="nom-medecin" className="titre-h1">
                {medecin.nom_affiche}
              </h1>
              <p className={styles.specialites}>{medecin.specialites.map((s) => s.nom).join(' · ')}</p>
              {medecin.presentation && <p className="texte-secondaire">{medecin.presentation}</p>}
              <dl className={styles.infos}>
                <div>
                  <dt className="texte-legende texte-secondaire">Durée d’une consultation</dt>
                  <dd>{medecin.duree_creneau_minutes} minutes</dd>
                </div>
                <div>
                  <dt className="texte-legende texte-secondaire">Lieu</dt>
                  <dd>Clinique Atlas</dd>
                </div>
              </dl>
            </>
          )}
        </section>

        <section className={`carte ${styles.disponibilites}`} aria-labelledby="titre-disponibilites">
          <h2 id="titre-disponibilites" className="titre-h2">
            Choisir un créneau
          </h2>

          {medecin && medecin.jours_consultation.length === 0 ? (
            <p className="alerte alerte--info">
              Ce médecin ne propose pas encore de rendez-vous en ligne. Contactez le secrétariat de la clinique.
            </p>
          ) : (
            <>
              {jours.length > 0 && (
                <SelecteurJour
                  jours={jours}
                  selection={jourAffiche}
                  estOuvert={(jour) => medecin?.jours_consultation.includes(jourDeLaSemaine(jour)) ?? true}
                  onChoisir={choisirJour}
                />
              )}

              {jourAffiche && <p className={`titre-h3 ${styles.jourLong}`}>{dateLongue(jourAffiche)}</p>}

              {dispo.erreur && <p className="alerte alerte--erreur">{dispo.erreur.message}</p>}
              {dispo.chargement && !dispo.donnees && (
                <p className="texte-secondaire" role="status">
                  Recherche des créneaux libres…
                </p>
              )}

              {dispo.donnees && !dispo.chargement && dispo.donnees.creneaux.length === 0 && (
                <div className={styles.aucun}>
                  <p>Aucun créneau libre ce jour-là.</p>
                  {dispo.donnees.prochain_jour_disponible ? (
                    <button
                      type="button"
                      className="bouton bouton--secondaire"
                      onClick={() => choisirJour(dispo.donnees.prochain_jour_disponible)}
                    >
                      Prochain jour disponible : {dateLongue(dispo.donnees.prochain_jour_disponible)}
                    </button>
                  ) : (
                    <p className="texte-secondaire">Aucun créneau disponible dans les 2 prochains mois.</p>
                  )}
                </div>
              )}

              {dispo.donnees && dispo.donnees.creneaux.length > 0 && (
                <div className={styles.grille} aria-busy={dispo.chargement}>
                  {dispo.donnees.creneaux.map((creneau) => (
                    <CreneauHoraire
                      key={creneau.debut}
                      creneau={creneau}
                      selectionne={creneauDuJour?.debut === creneau.debut}
                      onChoisir={setCreneauChoisi}
                    />
                  ))}
                </div>
              )}

              {creneauDuJour && (
                <div className={styles.choix} role="status">
                  <p>
                    Créneau choisi : <strong>{dateLongue(jourAffiche)}</strong> à{' '}
                    <strong>{heure(creneauDuJour.debut)}</strong>
                  </p>
                  <button
                    type="button"
                    className="bouton bouton--primaire"
                    disabled={!peutReserver}
                    onClick={() => navigate(`/reserver?medecin=${id}&debut=${creneauDuJour.debut}`)}
                  >
                    Continuer
                  </button>
                  {!utilisateur && (
                    <p className="texte-legende texte-secondaire">
                      Vous vous connecterez ou créerez votre compte à l’étape suivante.
                    </p>
                  )}
                  {!peutReserver && (
                    <p className="texte-legende texte-secondaire">
                      La réservation en ligne se fait avec un compte patient.
                    </p>
                  )}
                </div>
              )}
            </>
          )}
        </section>
      </div>
    </div>
  )
}
