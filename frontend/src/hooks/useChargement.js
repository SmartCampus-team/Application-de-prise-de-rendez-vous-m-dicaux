import { useCallback, useEffect, useState } from 'react'

/**
 * Charge des données depuis l'API et suit l'état de la requête.
 *
 *   const { donnees, erreur, chargement, recharger } = useChargement(
 *     (signal) => listerMedecins({ specialite }, { signal }),
 *     [specialite],
 *   )
 *
 * `dependances` : valeurs simples (textes, nombres) qui relancent la requête quand elles changent.
 * La requête en cours est annulée si le composant disparaît ou si une dépendance change.
 * Pendant un rechargement, les données précédentes restent affichées.
 */
export function useChargement(charger, dependances) {
  const [version, setVersion] = useState(0)
  const cle = JSON.stringify([...dependances, version])
  const [etat, setEtat] = useState({ cle: null, donnees: null, erreur: null })

  useEffect(() => {
    const controleur = new AbortController()
    charger(controleur.signal)
      .then((donnees) => setEtat({ cle, donnees, erreur: null }))
      .catch((erreur) => {
        if (!controleur.signal.aborted) setEtat({ cle, donnees: null, erreur })
      })
    return () => controleur.abort()
    // `charger` est recréée à chaque rendu : seule la clé (dépendances + version) relance la requête
  }, [cle]) // eslint-disable-line react-hooks/exhaustive-deps

  const recharger = useCallback(() => setVersion((v) => v + 1), [])
  const chargement = etat.cle !== cle
  return { donnees: etat.donnees, erreur: chargement ? null : etat.erreur, chargement, recharger }
}
