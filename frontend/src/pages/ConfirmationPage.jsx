import { Link, useParams, useSearchParams } from 'react-router'

import { lireClinique } from '../api/clinique.js'
import { lireMonRendezVous } from '../api/rendezVous.js'
import Confirmation from '../components/Confirmation.jsx'
import { useChargement } from '../hooks/useChargement.js'
import styles from './PageSimple.module.css'

const ACTIONS = ['reservation', 'modification', 'annulation']

// Écran 08 « Réservation confirmée » (US12) : /mes-rendez-vous/12/confirmation?action=reservation
// Les données sont relues dans l'API : la page s'affiche aussi après un rechargement.
export default function ConfirmationPage() {
  const { id } = useParams()
  const [parametres] = useSearchParams()
  const action = ACTIONS.includes(parametres.get('action')) ? parametres.get('action') : 'reservation'
  const rendezVous = useChargement((signal) => lireMonRendezVous(id, { signal }), [id])
  const clinique = useChargement((signal) => lireClinique({ signal }), [])

  if (rendezVous.erreur) {
    return (
      <div className="conteneur">
        <section className={`carte ${styles.carte}`}>
          <h1 className="titre-h1">Rendez-vous introuvable</h1>
          <p className="texte-secondaire">{rendezVous.erreur.message}</p>
          <Link to="/mes-rendez-vous" className="bouton bouton--primaire">
            Voir mes rendez-vous
          </Link>
        </section>
      </div>
    )
  }

  return (
    <div className="conteneur">
      {rendezVous.donnees ? (
        <Confirmation
          action={action}
          rendezVous={rendezVous.donnees}
          clinique={clinique.donnees}
          ancienDebut={parametres.get('ancien')}
        />
      ) : (
        <p className="texte-secondaire" role="status">
          Chargement…
        </p>
      )}
    </div>
  )
}
