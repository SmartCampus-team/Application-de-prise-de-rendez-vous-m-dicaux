import { Link } from 'react-router'

import { listerMedecins, listerSpecialites } from '../api/medecins.js'
import { useAuth } from '../auth/useAuth.js'
import CarteMedecin from '../components/CarteMedecin.jsx'
import IconeSpecialite from '../components/IconeSpecialite.jsx'
import { useChargement } from '../hooks/useChargement.js'
import styles from './AccueilPage.module.css'

// Écran 04 « Accueil patient » du prototype, en version site web (US05).
// L'encart « prochain rendez-vous » de l'écran 04 arrivera avec US13 (Sprint 2).
export default function AccueilPage() {
  const { utilisateur } = useAuth()
  const specialites = useChargement((signal) => listerSpecialites({ signal }), [])
  const medecins = useChargement((signal) => listerMedecins({}, { signal }), [])

  return (
    <div className="conteneur">
      <section className={styles.bandeau} aria-labelledby="titre-accueil">
        <div className={styles.texteBandeau}>
          <p className={`texte-legende ${styles.surtitre}`}>
            {utilisateur ? `Bonjour ${utilisateur.prenom}` : 'Clinique Atlas'}
          </p>
          <h1 id="titre-accueil" className={`texte-display ${styles.titre}`}>
            Prenez rendez-vous avec votre médecin, sans attendre au téléphone
          </h1>
          <p className={`texte-secondaire ${styles.introduction}`}>
            Trouvez un praticien, consultez ses créneaux libres et réservez en quelques clics, sur ordinateur comme sur
            mobile.
          </p>
          <div className={styles.actions}>
            <Link to="/medecins" className="bouton bouton--primaire">
              Trouver un médecin
            </Link>
            {!utilisateur && (
              <Link to="/connexion" className="bouton bouton--contour">
                Se connecter
              </Link>
            )}
          </div>
        </div>

        {/* Illustration reprise de l'écran « Bienvenue » du prototype Figma (décorative) */}
        <div className={styles.illustration} aria-hidden="true">
          <div className={`carte ${styles.carteExemple}`}>
            <span className={styles.icone}>
              <svg viewBox="0 0 24 24" width="22" height="22">
                <rect x="3" y="5" width="18" height="16" rx="3" fill="none" stroke="currentColor" strokeWidth="2" />
                <path
                  d="M3 10h18M8 3v4M16 3v4M9 15l2 2 4-4"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </span>
            <div>
              <p className="titre-h3">Rendez-vous confirmé</p>
              <p className="texte-petit texte-secondaire">Mer. 2 déc. · 10:30</p>
            </div>
            <p className={`texte-petit ${styles.medecinExemple}`}>Dr Salma Benali · Cardiologie</p>
          </div>
        </div>
      </section>

      <section aria-labelledby="titre-specialites" className={styles.section}>
        <h2 id="titre-specialites" className="titre-h2">
          Spécialités
        </h2>
        {specialites.erreur && <p className="alerte alerte--erreur">{specialites.erreur.message}</p>}
        <ul className={styles.tuiles}>
          {(specialites.donnees ?? []).map((specialite) => (
            <li key={specialite.id}>
              <Link to={`/medecins?specialite=${specialite.slug}`} className={`carte ${styles.tuile}`}>
                <span className={styles.pictogramme}>
                  <IconeSpecialite slug={specialite.slug} />
                </span>
                <span className="texte-petit">{specialite.nom}</span>
              </Link>
            </li>
          ))}
        </ul>
      </section>

      <section aria-labelledby="titre-medecins" className={styles.section}>
        <div className={styles.enteteSection}>
          <h2 id="titre-medecins" className="titre-h2">
            Nos médecins
          </h2>
          <Link to="/medecins" className="texte-petit">
            Rechercher un médecin
          </Link>
        </div>
        {medecins.chargement && !medecins.donnees && (
          <p className="texte-secondaire" role="status">
            Chargement des médecins…
          </p>
        )}
        {medecins.erreur && (
          <div className="alerte alerte--erreur" role="alert">
            {medecins.erreur.message}{' '}
            <button type="button" className={styles.reessayer} onClick={medecins.recharger}>
              Réessayer
            </button>
          </div>
        )}
        {medecins.donnees?.length === 0 && <p className="texte-secondaire">Aucun médecin pour le moment.</p>}
        <ul className={styles.grilleMedecins}>
          {(medecins.donnees ?? []).map((medecin) => (
            <li key={medecin.id}>
              <CarteMedecin medecin={medecin} />
            </li>
          ))}
        </ul>
      </section>
    </div>
  )
}
