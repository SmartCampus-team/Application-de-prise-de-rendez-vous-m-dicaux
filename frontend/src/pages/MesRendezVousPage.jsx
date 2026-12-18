import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router'

import { lireClinique } from '../api/clinique.js'
import { annulerRendezVous, listerMesRendezVous } from '../api/rendezVous.js'
import CarteRendezVous from '../components/CarteRendezVous.jsx'
import FenetreConfirmation from '../components/FenetreConfirmation.jsx'
import { useChargement } from '../hooks/useChargement.js'
import { dateLongue, heure } from '../outils/dates.js'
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
  const navigate = useNavigate()
  const [aAnnuler, setAAnnuler] = useState(null)
  const [envoi, setEnvoi] = useState(false)
  const [erreurAnnulation, setErreurAnnulation] = useState('')

  // US15 : fenêtre de confirmation, puis page « Rendez-vous annulé » (RG13)
  async function confirmerAnnulation() {
    setEnvoi(true)
    setErreurAnnulation('')
    try {
      await annulerRendezVous(aAnnuler.id)
      navigate(`/mes-rendez-vous/${aAnnuler.id}/confirmation?action=annulation`)
    } catch (erreur) {
      setErreurAnnulation(erreur.message)
      liste.recharger() // la carte reflète l'état réel, par exemple le message des 3 heures (RG08)
    } finally {
      setEnvoi(false)
    }
  }

  function fermerFenetre() {
    setAAnnuler(null)
    setErreurAnnulation('')
  }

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
                  <CarteRendezVous
                    rendezVous={rendezVous}
                    telephone={clinique.donnees?.telephone}
                    actions={
                      <>
                        <Link to={`${rendezVous.id}/modifier`} className="bouton bouton--secondaire">
                          Modifier
                        </Link>
                        <button
                          type="button"
                          className="bouton bouton--contour-danger"
                          onClick={() => setAAnnuler(rendezVous)}
                        >
                          Annuler
                        </button>
                      </>
                    }
                  />
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>

      {aAnnuler && (
        <FenetreConfirmation
          titre="Annuler ce rendez-vous ?"
          libelleConfirmer="Oui, annuler le rendez-vous"
          libelleFermer="Garder le rendez-vous"
          onConfirmer={erreurAnnulation ? undefined : confirmerAnnulation}
          onFermer={fermerFenetre}
          enCours={envoi}
          erreur={erreurAnnulation}
        >
          <p>
            <strong>{aAnnuler.medecin}</strong>, le {dateLongue(aAnnuler.debut)} à {heure(aAnnuler.debut)}
          </p>
          <p className="texte-secondaire">
            Le créneau sera aussitôt libéré pour un autre patient. Le rendez-vous restera visible dans votre historique.
          </p>
        </FenetreConfirmation>
      )}
    </div>
  )
}
