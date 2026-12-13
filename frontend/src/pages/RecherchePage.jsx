import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router'

import { listerMedecins, listerSpecialites } from '../api/medecins.js'
import CarteMedecin from '../components/CarteMedecin.jsx'
import { useChargement } from '../hooks/useChargement.js'
import styles from './RecherchePage.module.css'

// Écran 05 « Résultats » du prototype, en version site web (US06).
export default function RecherchePage() {
  const [parametres, setParametres] = useSearchParams()
  const specialite = parametres.get('specialite') ?? ''
  const q = parametres.get('q') ?? ''

  // Barre de recherche par nom (US07) : l'adresse suit la saisie, 300 ms après la dernière frappe.
  const [saisie, setSaisie] = useState(q)
  const [qAffiche, setQAffiche] = useState(q)
  if (q !== qAffiche) {
    // l'adresse a changé autrement que par la saisie (bouton Retour, lien) : on la recopie
    setQAffiche(q)
    if (q !== saisie.trim()) setSaisie(q)
  }

  useEffect(() => {
    const texte = saisie.trim()
    if (texte === q || texte.length === 1) return undefined
    const minuteur = setTimeout(() => {
      setParametres(
        (actuels) => {
          const suivants = new URLSearchParams(actuels)
          if (texte) suivants.set('q', texte)
          else suivants.delete('q')
          return suivants
        },
        { replace: true },
      )
    }, 300)
    return () => clearTimeout(minuteur)
  }, [saisie, q, setParametres])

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
  const resultats = useChargement((signal) => listerMedecins({ specialite, q }, { signal }), [specialite, q])

  const specialiteChoisie = specialites.donnees?.find((s) => s.slug === specialite)
  const medecins = resultats.donnees ?? []

  return (
    <div className="conteneur">
      <header className={styles.entete}>
        <h1 className="titre-h1">
          {q ? `Résultats pour « ${q} »` : specialiteChoisie ? specialiteChoisie.nom : 'Trouver un médecin'}
        </h1>
        {!resultats.chargement && !resultats.erreur && (
          <p className="texte-secondaire" role="status">
            {medecins.length} {medecins.length > 1 ? 'médecins trouvés' : 'médecin trouvé'}
          </p>
        )}
      </header>

      <div className={styles.filtres}>
        <div className={`${styles.filtre} ${styles.recherche}`}>
          <label htmlFor="recherche-nom" className="texte-petit">
            Nom du médecin
          </label>
          <div className={styles.barreRecherche}>
            <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
              <circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" strokeWidth="2" />
              <path d="M20 20l-4-4" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
            </svg>
            <input
              id="recherche-nom"
              type="search"
              placeholder="Rechercher un médecin, par exemple Benali"
              value={saisie}
              onChange={(e) => setSaisie(e.target.value)}
              autoComplete="off"
              aria-describedby={saisie.trim().length === 1 ? 'recherche-aide' : undefined}
            />
          </div>
          {saisie.trim().length === 1 && (
            <p id="recherche-aide" className="texte-legende texte-secondaire">
              Saisissez au moins 2 caractères.
            </p>
          )}
        </div>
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
          <p className="texte-secondaire">
            Vérifiez l’orthographe, essayez une autre spécialité ou affichez tous les médecins.
          </p>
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
