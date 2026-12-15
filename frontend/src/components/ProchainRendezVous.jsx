import { Link } from 'react-router'

import { listerMesRendezVous } from '../api/rendezVous.js'
import { useChargement } from '../hooks/useChargement.js'
import { dateLongue, heure } from '../outils/dates.js'
import styles from './ProchainRendezVous.module.css'

// Encart « prochain rendez-vous » de l'écran 04, affiché sur l'accueil d'un patient connecté (US13).
export default function ProchainRendezVous() {
  const { donnees } = useChargement((signal) => listerMesRendezVous('a_venir', { limite: 1, signal }), [])
  const prochain = donnees?.[0]
  if (!donnees) return null

  return (
    <section className={`carte ${styles.encart}`} aria-labelledby="titre-prochain">
      <div className={styles.texte}>
        <p id="titre-prochain" className="texte-legende texte-secondaire">
          Votre prochain rendez-vous
        </p>
        {prochain ? (
          <>
            <p className={`titre-h3 ${styles.quand}`}>
              {dateLongue(prochain.debut)} à {heure(prochain.debut)}
            </p>
            <p className="texte-petit">
              {prochain.medecin} · {prochain.specialites.join(', ')}
            </p>
          </>
        ) : (
          <p>Aucun rendez-vous à venir.</p>
        )}
      </div>
      <Link to={prochain ? '/mes-rendez-vous' : '/medecins'} className="bouton bouton--contour">
        {prochain ? 'Voir mes rendez-vous' : 'Prendre rendez-vous'}
      </Link>
    </section>
  )
}
