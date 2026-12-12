import { useSearchParams } from 'react-router'

import { listerMedecins, listerSpecialites } from '../api/medecins.js'
import CarteMedecin from '../components/CarteMedecin.jsx'
import { useChargement } from '../hooks/useChargement.js'
import styles from './RecherchePage.module.css'

// Écran 05 « Résultats » du prototype, en version site web (US06).
export default function RecherchePage() {
  const [parametres, setParametres] = useSearchParams()
  const specialite = parametres.get('specialite') ?? ''

  // Le filtre est écrit dans l'adresse : le bouton Retour et le partage du lien le conservent.
  function changerFiltre(nom, valeur) {
    setParametres((actuels) => {
      const suivants = new URLSearchParams(actuels)
      if (valeur) suivants.set(nom, valeur)
      else suivants.delete(nom)
      return suivants
    })
  }

  const specialites = useChargement((signal) => listerSpecialites({ signal }), [])
  const resultats = useChargement((signal) => listerMedecins({ specialite }, { signal }), [specialite])

  const specialiteChoisie = specialites.donnees?.find((s) => s.slug === specialite)
  const medecins = resultats.donnees ?? []

  return (
    <div className="conteneur">
      <header className={styles.entete}>
        <h1 className="titre-h1">{specialiteChoisie ? specialiteChoisie.nom : 'Trouver un médecin'}</h1>
        {!resultats.chargement && !resultats.erreur && (
          <p className="texte-secondaire" role="status">
            {medecins.length} {medecins.length > 1 ? 'médecins trouvés' : 'médecin trouvé'}
          </p>
        )}
      </header>

      <div className={styles.filtres}>
        <label className={styles.filtre}>
          <span className="texte-petit">Spécialité</span>
          <select value={specialite} onChange={(e) => changerFiltre('specialite', e.target.value)}>
            <option value="">Toutes les spécialités</option>
            {(specialites.donnees ?? []).map((s) => (
              <option key={s.id} value={s.slug}>
                {s.nom}
              </option>
            ))}
          </select>
        </label>
      </div>

      {resultats.erreur && (
        <p className="alerte alerte--erreur" role="alert">
          {resultats.erreur.message}
        </p>
      )}

      {!resultats.chargement && !resultats.erreur && medecins.length === 0 && (
        <div className={`carte ${styles.vide}`}>
          <p className="titre-h3">Aucun médecin ne correspond à cette recherche.</p>
          <p className="texte-secondaire">Essayez une autre spécialité ou affichez tous les médecins.</p>
          <button type="button" className="bouton bouton--contour" onClick={() => setParametres({})}>
            Voir tous les médecins
          </button>
        </div>
      )}

      <ul className={styles.resultats} aria-busy={resultats.chargement}>
        {medecins.map((medecin) => (
          <li key={medecin.id}>
            <CarteMedecin medecin={medecin} />
          </li>
        ))}
      </ul>
    </div>
  )
}
