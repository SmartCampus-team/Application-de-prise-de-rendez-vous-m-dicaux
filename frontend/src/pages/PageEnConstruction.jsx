import { Link } from 'react-router'

import styles from './PageSimple.module.css'

// Page provisoire : la route existe déjà dans la navigation, le contenu arrive avec son ticket.
export default function PageEnConstruction({ titre, livraison }) {
  return (
    <div className="conteneur">
      <section className={`carte ${styles.carte}`}>
        <h1 className="titre-h1">{titre}</h1>
        <p className="texte-secondaire">Cette page est en cours de construction.</p>
        {livraison && <p className={`texte-legende ${styles.etiquette}`}>{livraison}</p>}
        <Link to="/" className="bouton bouton--contour">
          Retour à l’accueil
        </Link>
      </section>
    </div>
  )
}
