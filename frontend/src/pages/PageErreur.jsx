import { isRouteErrorResponse, Link, useRouteError } from 'react-router'

import Logo from '../components/Logo.jsx'
import styles from './PageSimple.module.css'

// Affichée si une page plante : l'utilisateur garde un moyen de revenir à l'accueil.
export default function PageErreur() {
  const erreur = useRouteError()
  const detail = isRouteErrorResponse(erreur) ? `${erreur.status} ${erreur.statusText}` : null

  if (import.meta.env.DEV) console.error(erreur)

  return (
    <div className={`conteneur ${styles.pleinePage}`}>
      <Logo />
      <section className={`carte ${styles.carte}`}>
        <h1 className="titre-h1">Une erreur est survenue</h1>
        <p className="texte-secondaire">La page n’a pas pu s’afficher. Réessayez dans quelques instants.</p>
        {detail && <p className={`texte-legende ${styles.etiquette}`}>{detail}</p>}
        <Link to="/" className="bouton bouton--primaire">
          Retour à l’accueil
        </Link>
      </section>
    </div>
  )
}
