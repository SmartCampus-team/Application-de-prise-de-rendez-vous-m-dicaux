import { Link } from 'react-router'

import styles from './PageSimple.module.css'

export default function PageIntrouvable() {
  return (
    <div className="conteneur">
      <section className={`carte ${styles.carte}`}>
        <p className={`texte-legende ${styles.etiquette}`}>Erreur 404</p>
        <h1 className="titre-h1">Page introuvable</h1>
        <p className="texte-secondaire">L’adresse saisie ne correspond à aucune page du site.</p>
        <Link to="/" className="bouton bouton--primaire">
          Retour à l’accueil
        </Link>
      </section>
    </div>
  )
}
