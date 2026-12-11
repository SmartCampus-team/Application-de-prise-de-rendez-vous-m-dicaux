import { useEffect, useRef } from 'react'

import { jourCourt } from '../outils/dates.js'
import styles from './SelecteurJour.module.css'

/**
 * Composant Figma « Sélecteur de jour » : bande de jours qui défile horizontalement.
 * jours : ['2026-12-07', …] ; estOuvert(jour) : faux pour un jour sans consultation (état Indisponible).
 */
export default function SelecteurJour({ jours, selection, estOuvert, onChoisir }) {
  const bande = useRef(null)

  // Le jour choisi reste visible, même s'il a été choisi autrement (raccourci « prochain jour »)
  useEffect(() => {
    bande.current
      ?.querySelector('[aria-pressed="true"]')
      ?.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' })
  }, [selection])

  const defiler = (sens) =>
    bande.current?.scrollBy({ left: sens * bande.current.clientWidth * 0.8, behavior: 'smooth' })

  return (
    <div className={styles.selecteur}>
      <button type="button" className={styles.fleche} onClick={() => defiler(-1)} aria-label="Jours précédents">
        ‹
      </button>
      <div className={styles.bande} ref={bande} role="group" aria-label="Choisir un jour">
        {jours.map((jour) => {
          const { jour: nomJour, numero, mois } = jourCourt(jour)
          const ouvert = estOuvert(jour)
          return (
            <button
              key={jour}
              type="button"
              className={`${styles.jour} ${jour === selection ? styles.choisi : ''}`}
              aria-pressed={jour === selection}
              disabled={!ouvert}
              onClick={() => onChoisir(jour)}
              title={ouvert ? undefined : 'Pas de consultation ce jour-là'}
            >
              <span className="texte-legende">{nomJour}</span>
              <span className={styles.numero}>{numero}</span>
              <span className="texte-legende">{mois}</span>
            </button>
          )
        })}
      </div>
      <button type="button" className={styles.fleche} onClick={() => defiler(1)} aria-label="Jours suivants">
        ›
      </button>
    </div>
  )
}
