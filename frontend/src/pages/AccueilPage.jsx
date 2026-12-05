import { Link } from 'react-router'

import styles from './AccueilPage.module.css'

const ETAPES = [
  {
    numero: 1,
    titre: 'Choisissez un médecin',
    texte: 'Par spécialité ou par nom, parmi les praticiens de la clinique.',
  },
  { numero: 2, titre: 'Choisissez un créneau', texte: 'Seules les disponibilités réelles du médecin sont proposées.' },
  { numero: 3, titre: 'Recevez la confirmation', texte: 'Retrouvez, modifiez ou annulez vos rendez-vous en ligne.' },
]

export default function AccueilPage() {
  return (
    <div className="conteneur">
      <section className={styles.bandeau} aria-labelledby="titre-accueil">
        <div className={styles.texteBandeau}>
          <p className={`texte-legende ${styles.surtitre}`}>Clinique Atlas</p>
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
            <Link to="/connexion" className="bouton bouton--contour">
              Se connecter
            </Link>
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

      <section aria-labelledby="titre-etapes" className={styles.etapes}>
        <h2 id="titre-etapes" className="titre-h2">
          Comment ça marche
        </h2>
        <ol className={styles.grille}>
          {ETAPES.map(({ numero, titre, texte }) => (
            <li key={numero} className={`carte ${styles.etape}`}>
              <span className={styles.numero} aria-hidden="true">
                {numero}
              </span>
              <h3 className="titre-h3">{titre}</h3>
              <p className="texte-petit texte-secondaire">{texte}</p>
            </li>
          ))}
        </ol>
      </section>
    </div>
  )
}
