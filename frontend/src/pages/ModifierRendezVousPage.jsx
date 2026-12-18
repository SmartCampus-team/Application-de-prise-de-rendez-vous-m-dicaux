import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'

import { lireMedecin } from '../api/disponibilites.js'
import { deplacerRendezVous, lireMonRendezVous } from '../api/rendezVous.js'
import ChoixCreneau from '../components/ChoixCreneau.jsx'
import FenetreConfirmation from '../components/FenetreConfirmation.jsx'
import { useChargement } from '../hooks/useChargement.js'
import { dateLongue, heure } from '../outils/dates.js'
import styles from './ModifierRendezVousPage.module.css'

// Parcours « Modifier un rendez-vous » (US16, maquette docs/maquettes/US16-modifier-rendez-vous.md) :
// la page des disponibilités du même médecin, réutilisée, puis une confirmation (RG13).
export default function ModifierRendezVousPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const rendezVous = useChargement((signal) => lireMonRendezVous(id, { signal }), [id])
  const rdv = rendezVous.donnees
  const fiche = useChargement(
    (signal) => (rdv ? lireMedecin(rdv.medecin_id, { signal }) : Promise.resolve(null)),
    [rdv?.medecin_id ?? 0],
  )
  const [nouveau, setNouveau] = useState(null)
  const [envoi, setEnvoi] = useState(false)
  const [erreur, setErreur] = useState('')
  const [rechargement, setRechargement] = useState(0)

  async function confirmer() {
    setEnvoi(true)
    try {
      await deplacerRendezVous(rdv.id, nouveau.debut)
      navigate(`/mes-rendez-vous/${rdv.id}/confirmation?action=modification&ancien=${rdv.debut}`, { replace: true })
    } catch (probleme) {
      // Créneau pris entre-temps, autre rendez-vous (RG06), délai (RG07, RG08) : rien n'a changé.
      setErreur(probleme.message)
      setNouveau(null)
      setRechargement((n) => n + 1) // créneaux relus
      rendezVous.recharger()
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <div className="conteneur">
      <section className={styles.page} aria-labelledby="titre-modifier">
        <Link to="/mes-rendez-vous" className={`texte-petit ${styles.retour}`}>
          ← Mes rendez-vous
        </Link>
        <h1 id="titre-modifier" className="titre-h1">
          Modifier mon rendez-vous
        </h1>

        {rendezVous.erreur && <p className="alerte alerte--erreur">{rendezVous.erreur.message}</p>}
        {!rdv && !rendezVous.erreur && (
          <p className="texte-secondaire" role="status">
            Chargement…
          </p>
        )}

        {rdv && (
          <div className={`carte ${styles.actuel}`}>
            <p className="texte-legende texte-secondaire">Rendez-vous actuel</p>
            <p className={`titre-h3 ${styles.quand}`}>
              {dateLongue(rdv.debut)} à {heure(rdv.debut)}
            </p>
            <p className="texte-petit">
              {rdv.medecin} · {rdv.specialites.join(', ')} · Motif : {rdv.motif} (conservé)
            </p>
          </div>
        )}

        {erreur && (
          <p className="alerte alerte--erreur" role="alert">
            {erreur}
          </p>
        )}

        {rdv && !rdv.modifiable && (
          <p className="alerte alerte--info">
            Ce rendez-vous ne peut plus être modifié en ligne (moins de 3 heures avant, ou déjà passé ou annulé).
            Appelez le secrétariat de la clinique.
          </p>
        )}

        {rdv?.modifiable && fiche.donnees && (
          <section className={`carte ${styles.choix}`} aria-labelledby="titre-nouveau">
            <h2 id="titre-nouveau" className="titre-h2">
              Choisir un nouveau créneau
            </h2>
            <p className="texte-secondaire">Seuls les créneaux libres de {rdv.medecin} sont proposés.</p>
            <ChoixCreneau
              key={rechargement}
              medecin={fiche.donnees}
              jourInitial={rdv.debut.slice(0, 10)}
              libelleBouton="Déplacer mon rendez-vous ici"
              onValider={(creneau) => {
                setErreur('')
                setNouveau(creneau)
              }}
            />
          </section>
        )}
      </section>

      {nouveau && (
        <FenetreConfirmation
          titre="Déplacer votre rendez-vous ?"
          libelleConfirmer="Confirmer le nouveau créneau"
          onConfirmer={confirmer}
          onFermer={() => setNouveau(null)}
          enCours={envoi}
          danger={false}
        >
          <p>
            <strong>{rdv.medecin}</strong>
          </p>
          <p>
            Du {dateLongue(rdv.debut)} à {heure(rdv.debut)}
            <br />
            au <strong>{dateLongue(nouveau.debut)}</strong> à <strong>{heure(nouveau.debut)}</strong>
          </p>
          <p className="texte-secondaire">L’ancien créneau sera libéré.</p>
        </FenetreConfirmation>
      )}
    </div>
  )
}
