import { useState } from 'react'

import { lireCreneaux } from '../api/disponibilites.js'
import { useChargement } from '../hooks/useChargement.js'
import { dateLongue, heure, jourDeLaSemaine, joursEntre } from '../outils/dates.js'
import CreneauHoraire from './CreneauHoraire.jsx'
import SelecteurJour from './SelecteurJour.jsx'
import styles from './ChoixCreneau.module.css'

/**
 * Choix d'un créneau libre chez un médecin : sélecteur de jour, créneaux du jour, bouton de validation.
 * Utilisé par la fiche du médecin (réservation, US09 et US10) et par la modification d'un rendez-vous (US16).
 *
 *   <ChoixCreneau medecin={fiche} jourInitial="2026-12-10" libelleBouton="Continuer" onValider={(creneau) => …} />
 *
 * `medecin` : réponse de GET /medecins/{id} ; `children` : textes d'aide affichés sous le bouton.
 * `chargerCreneaux(medecinId, jour, options)` : par défaut les créneaux publics ; le secrétariat passe les siens,
 * sans délai de 4 heures (US23).
 * Pour recharger les créneaux (après « Ce créneau vient d'être réservé »), changer la `key` du composant.
 */
export default function ChoixCreneau({
  medecin,
  jourInitial = null,
  libelleBouton,
  onValider,
  desactive,
  chargerCreneaux = lireCreneaux,
  children,
}) {
  const [jourChoisi, setJourChoisi] = useState(jourInitial) // null : aujourd'hui, décidé par l'API
  const [creneauChoisi, setCreneauChoisi] = useState(null)
  const dispo = useChargement(
    (signal) => chargerCreneaux(medecin.id, jourChoisi, { signal }),
    [medecin.id, jourChoisi, chargerCreneaux],
  )

  const jours = dispo.donnees ? joursEntre(dispo.donnees.aujourdhui, dispo.donnees.dernier_jour_reservable) : []
  const jourAffiche = jourChoisi ?? dispo.donnees?.date
  const creneauDuJour = creneauChoisi?.debut.startsWith(jourAffiche) ? creneauChoisi : null

  function choisirJour(jour) {
    setJourChoisi(jour)
    setCreneauChoisi(null)
  }

  if (medecin.jours_consultation.length === 0) {
    return (
      <p className="alerte alerte--info">
        Ce médecin ne propose pas encore de rendez-vous en ligne. Contactez le secrétariat de la clinique.
      </p>
    )
  }

  return (
    <div className={styles.choixCreneau}>
      {jours.length > 0 && (
        <SelecteurJour
          jours={jours}
          selection={jourAffiche}
          estOuvert={(jour) => medecin.jours_consultation.includes(jourDeLaSemaine(jour))}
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
            Créneau choisi : <strong>{dateLongue(jourAffiche)}</strong> à <strong>{heure(creneauDuJour.debut)}</strong>
          </p>
          <button
            type="button"
            className="bouton bouton--primaire"
            disabled={desactive}
            onClick={() => onValider(creneauDuJour)}
          >
            {libelleBouton}
          </button>
          {children}
        </div>
      )}
    </div>
  )
}
