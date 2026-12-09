import { useId, useState } from 'react'

import styles from './ChampSaisie.module.css'

/**
 * Champ de saisie du composant Figma « Champ de saisie » (états Défaut, Rempli, Focus) + état Erreur.
 * Pour un mot de passe, un bouton permet d'afficher ou de masquer la saisie.
 */
export default function ChampSaisie({ libelle, erreur, aide, type = 'text', id, className = '', ...attributs }) {
  const idAuto = useId()
  const idChamp = id ?? idAuto
  const [visible, setVisible] = useState(false)
  const estMotDePasse = type === 'password'
  const description = [erreur && `${idChamp}-erreur`, aide && `${idChamp}-aide`].filter(Boolean).join(' ')

  return (
    <div className={`${styles.champ} ${className}`}>
      <label htmlFor={idChamp} className={`texte-petit ${styles.libelle}`}>
        {libelle}
      </label>
      <div className={`${styles.cadre} ${erreur ? styles.cadreErreur : ''}`}>
        <input
          id={idChamp}
          type={estMotDePasse && visible ? 'text' : type}
          className={styles.saisie}
          aria-invalid={erreur ? true : undefined}
          aria-describedby={description || undefined}
          {...attributs}
        />
        {estMotDePasse && (
          <button
            type="button"
            className={`texte-petit ${styles.bascule}`}
            onClick={() => setVisible((v) => !v)}
            aria-pressed={visible}
          >
            {visible ? 'Masquer' : 'Afficher'}
          </button>
        )}
      </div>
      {aide && !erreur && (
        <p id={`${idChamp}-aide`} className="texte-legende texte-secondaire">
          {aide}
        </p>
      )}
      {erreur && (
        <p id={`${idChamp}-erreur`} className={`texte-legende ${styles.erreur}`}>
          {erreur}
        </p>
      )}
    </div>
  )
}
