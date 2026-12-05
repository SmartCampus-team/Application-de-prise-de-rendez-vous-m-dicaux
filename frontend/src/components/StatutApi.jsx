import { useEffect, useState } from 'react'

import { ErreurApi } from '../api/client.js'
import { lireEtatApi } from '../api/sante.js'
import styles from './StatutApi.module.css'

const LIBELLES = {
  verification: 'Vérification de l’API…',
  ok: 'API connectée',
  degrade: 'API connectée, base de données indisponible',
  'hors-ligne': 'API injoignable',
}

// Indicateur du pied de page : prouve que le site et l'API communiquent (démo du Sprint 0).
export default function StatutApi() {
  const [etat, setEtat] = useState('verification')

  useEffect(() => {
    const controleur = new AbortController()
    lireEtatApi({ signal: controleur.signal })
      .then(() => setEtat('ok'))
      .catch((erreur) => {
        if (controleur.signal.aborted) return
        setEtat(erreur instanceof ErreurApi && erreur.statut === 503 ? 'degrade' : 'hors-ligne')
      })
    return () => controleur.abort()
  }, [])

  return (
    <p className={`texte-legende ${styles.statut} ${styles[etat]}`} role="status">
      <span className={styles.pastille} aria-hidden="true" />
      {LIBELLES[etat]}
    </p>
  )
}
