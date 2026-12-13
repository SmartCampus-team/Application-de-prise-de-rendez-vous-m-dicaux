import { Link } from 'react-router'

import { ACCUEIL_PAR_ROLE } from '../auth/roles.js'
import { useAuth } from '../auth/useAuth.js'
import styles from './PageSimple.module.css'

export default function PageAccesRefuse() {
  const { utilisateur } = useAuth()

  return (
    <div className="conteneur">
      <section className={`carte ${styles.carte}`}>
        <p className={`texte-legende ${styles.etiquette}`}>Erreur 403</p>
        <h1 className="titre-h1">Accès refusé</h1>
        <p className="texte-secondaire">Cette page n’est pas accessible avec votre compte.</p>
        <Link to={ACCUEIL_PAR_ROLE[utilisateur?.role] ?? '/'} className="bouton bouton--primaire">
          Retour à mon espace
        </Link>
      </section>
    </div>
  )
}
