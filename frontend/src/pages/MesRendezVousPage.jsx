import { Link, useSearchParams } from 'react-router'

import { lireClinique } from '../api/clinique.js'
import { listerMesRendezVous } from '../api/rendezVous.js'
import CarteRendezVous from '../components/CarteRendezVous.jsx'
import { useChargement } from '../hooks/useChargement.js'
import styles from './MesRendezVousPage.module.css'

const ONGLETS = [
  { cle: 'a_venir', libelle: 'À venir', vide: 'Vous n’avez aucun rendez-vous à venir.' },
  { cle: 'historique', libelle: 'Historique', vide: 'Aucun rendez-vous passé ou annulé pour l’instant.' },
]

// Écrans 09 « À venir » (US13) et 10 « Historique » (US14), version site web. L'onglet est gardé dans l'adresse.
export default function MesRendezVousPage() {
  const [parametres, setParametres] = useSearchParams()
  const onglet = ONGLETS.find((o) => o.cle === parametres.get('onglet')) ?? ONGLETS[0]
  const liste = useChargement((signal) => listerMesRendezVous(onglet.cle, { signal }), [onglet.cle])
  const clinique = useChargement((signal) => lireClinique({ signal }), [])

  return (
    <div className="conteneur">
      <section className={styles.page} aria-labelledby="titre-mes-rendez-vous">
        <h1 id="titre-mes-rendez-vous" className="titre-h1">
          Mes rendez-vous
        </h1>
        <div className={styles.onglets} role="tablist" aria-label="Période">
          {ONGLETS.map((o) => (
            <button
              key={o.cle}
              type="button"
              role="tab"
              id={`onglet-${o.cle}`}
              aria-selected={o.cle === onglet.cle}
              aria-controls="liste-rendez-vous"
              className={styles.onglet}
              onClick={() => setParametres(o.cle === ONGLETS[0].cle ? {} : { onglet: o.cle })}
            >
              {o.libelle}
            </button>
          ))}
        </div>

        <div id="liste-rendez-vous" role="tabpanel" aria-labelledby={`onglet-${onglet.cle}`}>
          {liste.erreur && <p className="alerte alerte--erreur">{liste.erreur.message}</p>}
          {liste.chargement && !liste.donnees && (
            <p className="texte-secondaire" role="status">
              Chargement…
            </p>
          )}
          {liste.donnees?.length === 0 && (
            <div className={`carte ${styles.vide}`}>
              <p>{onglet.vide}</p>
              <Link to="/medecins" className="bouton bouton--primaire">
                Prendre rendez-vous
              </Link>
            </div>
          )}
          {liste.donnees?.length > 0 && (
            <ul className={styles.liste}>
              {liste.donnees.map((rendezVous) => (
                <li key={rendezVous.id}>
                  <CarteRendezVous rendezVous={rendezVous} telephone={clinique.donnees?.telephone} />
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>
    </div>
  )
}
