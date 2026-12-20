/**
 * { date: '2026-12-16', medecin: '' } → '?date=2026-12-16' ; les valeurs vides sont ignorées.
 * Écrit sans URLSearchParams.size, absent de Safari 16 et de Firefox avant la version 112 (T12).
 */
export function chaineDeRequete(valeurs) {
  const remplies = Object.entries(valeurs).filter(
    ([, valeur]) => valeur !== undefined && valeur !== null && valeur !== '',
  )
  const texte = new URLSearchParams(remplies).toString()
  return texte ? `?${texte}` : ''
}
