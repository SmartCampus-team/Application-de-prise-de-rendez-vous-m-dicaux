/*
 * Dates « AAAA-MM-JJ » et heures « AAAA-MM-JJTHH:MM:SS » renvoyées par l'API, toujours exprimées
 * à l'heure de la clinique : on les découpe sans passer par un fuseau horaire.
 */

const FORMAT_JOUR = new Intl.DateTimeFormat('fr-FR', { weekday: 'short' })
const FORMAT_MOIS = new Intl.DateTimeFormat('fr-FR', { month: 'short' })
const FORMAT_LONG = new Intl.DateTimeFormat('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' })

export function versDate(iso) {
  const [annee, mois, jour] = iso.slice(0, 10).split('-').map(Number)
  return new Date(annee, mois - 1, jour)
}

export function versIso(date) {
  const deux = (n) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${deux(date.getMonth() + 1)}-${deux(date.getDate())}`
}

export function ajouterJours(iso, nombre) {
  const date = versDate(iso)
  date.setDate(date.getDate() + nombre)
  return versIso(date)
}

/** Liste des jours de `debut` à `fin` inclus. */
export function joursEntre(debut, fin) {
  const jours = []
  for (let jour = debut; jour <= fin; jour = ajouterJours(jour, 1)) jours.push(jour)
  return jours
}

/** 0 = lundi … 6 = dimanche, comme l'API. */
export function jourDeLaSemaine(iso) {
  return (versDate(iso).getDay() + 6) % 7
}

export function jourCourt(iso) {
  const date = versDate(iso)
  return { jour: FORMAT_JOUR.format(date), numero: date.getDate(), mois: FORMAT_MOIS.format(date) }
}

export function dateLongue(iso) {
  return FORMAT_LONG.format(versDate(iso))
}

/** « 2026-12-08T09:30:00 » → « 09:30 » */
export function heure(isoDateHeure) {
  return isoDateHeure.slice(11, 16)
}

/** « 2026-12-08T09:00:00 » + 30 → « 09:30 » */
export function heureFin(isoDateHeure, minutes) {
  const [heures, mins] = heure(isoDateHeure).split(':').map(Number)
  const total = heures * 60 + mins + minutes
  return `${String(Math.floor(total / 60) % 24).padStart(2, '0')}:${String(total % 60).padStart(2, '0')}`
}
