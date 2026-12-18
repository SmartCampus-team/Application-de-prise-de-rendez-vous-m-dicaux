import { Link, useNavigate, useParams, useSearchParams } from 'react-router'

import { lireMedecin } from '../api/disponibilites.js'
import { useAuth } from '../auth/useAuth.js'
import ChoixCreneau from '../components/ChoixCreneau.jsx'
import { useChargement } from '../hooks/useChargement.js'
import styles from './ProfilMedecinPage.module.css'

// Écran 06 « Profil médecin et disponibilités » du prototype, en version site web (US09).
// Le choix du créneau est le composant ChoixCreneau, réutilisé pour modifier un rendez-vous (US16).
export default function ProfilMedecinPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { utilisateur } = useAuth()
  const peutReserver = !utilisateur || utilisateur.role === 'patient'
  const [parametres] = useSearchParams()
  // ?date=AAAA-MM-JJ : jour à afficher en arrivant, par exemple après « Ce créneau vient d'être réservé » (US11)
  const dateDemandee = /^\d{4}-\d{2}-\d{2}$/.test(parametres.get('date') ?? '') ? parametres.get('date') : null

  const fiche = useChargement((signal) => lireMedecin(id, { signal }), [id])
  const medecin = fiche.donnees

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

          {medecin && (
            <ChoixCreneau
              medecin={medecin}
              jourInitial={dateDemandee}
              libelleBouton="Continuer"
              desactive={!peutReserver}
              onValider={(creneau) => navigate(`/reserver?medecin=${id}&debut=${creneau.debut}`)}
            >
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
            </ChoixCreneau>
          )}
        </section>
      </div>
    </div>
  )
}
