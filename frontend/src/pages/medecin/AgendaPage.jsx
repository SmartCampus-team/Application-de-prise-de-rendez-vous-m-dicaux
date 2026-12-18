import { useState } from 'react'
import { Link, useSearchParams } from 'react-router'

import { lireMonAgenda } from '../../api/agenda.js'
import GrilleAgenda from '../../components/agenda/GrilleAgenda.jsx'
import ListeJour from '../../components/agenda/ListeJour.jsx'
import { useChargement } from '../../hooks/useChargement.js'
import { ajouterJours, dateLongue, jourCourt, jourDeLaSemaine, versDate } from '../../outils/dates.js'
import styles from './AgendaPage.module.css'

const FORME_DATE = /^\d{4}-\d{2}-\d{2}$/
const MOIS_ANNEE = new Intl.DateTimeFormat('fr-FR', { month: 'long', year: 'numeric' })

function lundi(iso) {
  return ajouterJours(iso, -jourDeLaSemaine(iso))
}

function titreSemaine(debut, fin) {
  return `Semaine du ${versDate(debut).getDate()} au ${versDate(fin).getDate()} ${MOIS_ANNEE.format(versDate(fin))}`
}

// Espace médecin : « Mon agenda » (US18, maquette docs/maquettes/US18-agenda-medecin.md).
// Vue Semaine par défaut sur ordinateur, vue Jour sur téléphone ; vue et date gardées dans l'adresse.
export default function AgendaPage() {
  const [parametres, setParametres] = useSearchParams()
  const [vueParDefaut] = useState(() =>
    typeof window !== 'undefined' && window.matchMedia('(max-width: 1023px)').matches ? 'jour' : 'semaine',
  )
  const vue = ['jour', 'semaine'].includes(parametres.get('vue')) ? parametres.get('vue') : vueParDefaut
  const date = FORME_DATE.test(parametres.get('date') ?? '') ? parametres.get('date') : null

  // Sans date, l'API renvoie la semaine en cours et le jour d'aujourd'hui (heure de la clinique).
  const periode = date
    ? vue === 'jour'
      ? { debut: date, fin: date }
      : { debut: lundi(date), fin: ajouterJours(lundi(date), 6) }
    : {}
  const agenda = useChargement((signal) => lireMonAgenda(periode, { signal }), [periode.debut ?? '', periode.fin ?? ''])
  const donnees = agenda.donnees
  const jourAffiche = date ?? donnees?.aujourdhui
  const jour = donnees?.jours.find((j) => j.date === jourAffiche)

  function aller(nouvelleDate, nouvelleVue = vue) {
    const suite = {}
    if (nouvelleDate) suite.date = nouvelleDate
    if (nouvelleVue !== vueParDefaut) suite.vue = nouvelleVue
    setParametres(suite)
  }

  const pas = vue === 'jour' ? 1 : 7
  const [precedent, suivant] =
    vue === 'jour' ? ['Jour précédent', 'Jour suivant'] : ['Semaine précédente', 'Semaine suivante']
  const reference = jourAffiche ?? donnees?.debut
  const entrees = vue === 'jour' ? (jour?.entrees ?? []) : (donnees?.jours.flatMap((j) => j.entrees) ?? [])
  const rendezVous = entrees.filter((e) => e.type === 'rendez_vous').length
  const libres = entrees.filter((e) => e.type === 'libre' && !e.passe).length

  return (
    <div className="conteneur">
      <section className={styles.page} aria-labelledby="titre-agenda">
        <header className={styles.entete}>
          <div>
            <h1 id="titre-agenda" className="titre-h1">
              Mon agenda
            </h1>
            {donnees && <p className={styles.resume}>{donnees.medecin}</p>}
          </div>
          <Link to="/horaires" className="bouton bouton--contour">
            Gérer mes horaires
          </Link>
        </header>

        <div className={styles.barre}>
          <div className={styles.navigation}>
            <button
              type="button"
              className="bouton bouton--contour"
              disabled={!reference}
              aria-label={precedent}
              onClick={() => aller(ajouterJours(reference, -pas))}
            >
              ‹ <span className={styles.long}>{precedent}</span>
            </button>
            <button type="button" className="bouton bouton--secondaire" onClick={() => aller(null)}>
              Aujourd’hui
            </button>
            <button
              type="button"
              className="bouton bouton--contour"
              disabled={!reference}
              aria-label={suivant}
              onClick={() => aller(ajouterJours(reference, pas))}
            >
              <span className={styles.long}>{suivant}</span> ›
            </button>
          </div>
          <div className={styles.vues} role="group" aria-label="Affichage">
            <button
              type="button"
              className="bouton bouton--contour"
              aria-pressed={vue === 'semaine'}
              onClick={() => aller(date, 'semaine')}
            >
              Semaine
            </button>
            <button
              type="button"
              className="bouton bouton--contour"
              aria-pressed={vue === 'jour'}
              onClick={() => aller(jourAffiche, 'jour')}
            >
              Jour
            </button>
          </div>
        </div>

        {donnees && (
          <div>
            <h2 className={`titre-h2 ${styles.titre}`}>
              {vue === 'jour' ? dateLongue(jourAffiche) : titreSemaine(donnees.debut, donnees.fin)}
            </h2>
            <p className={styles.resume} role="status">
              {rendezVous} rendez-vous · {libres} créneaux libres à venir
            </p>
          </div>
        )}

        {agenda.erreur && <p className="alerte alerte--erreur">{agenda.erreur.message}</p>}
        {agenda.chargement && !donnees && (
          <p className="texte-secondaire" role="status">
            Chargement de l’agenda…
          </p>
        )}

        {donnees && vue === 'semaine' && (
          <GrilleAgenda
            colonnes={donnees.jours.map((j) => {
              const { jour: nom, numero, mois } = jourCourt(j.date)
              return {
                cle: j.date,
                titre: `${nom} ${numero} ${mois}`,
                entrees: j.entrees,
                consultation: j.consultation,
                miseEnAvant: j.date === donnees.aujourdhui,
              }
            })}
            onChoisirColonne={(colonne) => aller(colonne.cle, 'jour')}
          />
        )}
        {donnees && vue === 'jour' && jour && <ListeJour jour={jour} />}
      </section>
    </div>
  )
}
