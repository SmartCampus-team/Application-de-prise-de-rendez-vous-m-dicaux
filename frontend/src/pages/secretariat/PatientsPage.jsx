import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router'

import { rechercherPatients } from '../../api/secretariat.js'
import { useChargement } from '../../hooks/useChargement.js'
import { dateLongue, heure } from '../../outils/dates.js'
import styles from './Secretariat.module.css'

const ATTENTE_SAISIE = 300 // ms : on cherche quand la personne s'arrête de taper

// Espace secrétariat : rechercher un patient qui appelle, par nom, téléphone ou e-mail (US24, BF16).
// La recherche est gardée dans l'adresse (?q=…) : Retour depuis une fiche ramène aux mêmes résultats.
export default function PatientsPage() {
  const [parametres, setParametres] = useSearchParams()
  const q = parametres.get('q') ?? ''
  const [saisie, setSaisie] = useState(q)

  useEffect(() => {
    const minuteur = setTimeout(() => {
      if (saisie.trim() !== q) setParametres(saisie.trim() ? { q: saisie.trim() } : {}, { replace: true })
    }, ATTENTE_SAISIE)
    return () => clearTimeout(minuteur)
  }, [saisie, q, setParametres])

  const assezLong = q.length >= 2
  const resultats = useChargement(
    (signal) => (assezLong ? rechercherPatients(q, { signal }) : Promise.resolve(null)),
    [q],
  )

  return (
    <div className="conteneur">
      <section className={styles.page} aria-labelledby="titre-patients">
        <Link to="/espace-secretariat" className={`texte-petit ${styles.retour}`}>
          ← Planning
        </Link>
        <header>
          <h1 id="titre-patients" className="titre-h1">
            Rechercher un patient
          </h1>
          <p className="texte-secondaire">Par nom, numéro de téléphone ou adresse e-mail.</p>
        </header>

        <label className={styles.recherche}>
          <span className="visuellement-cache">Nom, téléphone ou e-mail du patient</span>
          <input
            type="search"
            value={saisie}
            onChange={(e) => setSaisie(e.target.value)}
            placeholder="Ex. : Bennani, 06 00 00 00 01, sara@…"
            autoFocus
          />
        </label>

        {!assezLong && <p className="texte-secondaire">Saisissez au moins 2 caractères.</p>}
        {resultats.erreur && <p className="alerte alerte--erreur">{resultats.erreur.message}</p>}
        {assezLong && resultats.donnees?.length === 0 && (
          <p className="texte-secondaire" role="status">
            Aucun patient ne correspond à « {q} ».
          </p>
        )}
        {assezLong && resultats.donnees?.length > 0 && (
          <ul className={`carte ${styles.resultats}`} aria-label="Patients trouvés">
            {resultats.donnees.map((patient) => (
              <li key={patient.id} className={styles.resultat}>
                <span>
                  <strong>
                    {patient.prenom} {patient.nom}
                  </strong>
                  {!patient.actif && <span className={`${styles.badge} ${styles.annulation}`}>Compte désactivé</span>}
                  <br />
                  <span className="texte-petit texte-secondaire">
                    {patient.telephone ?? 'Pas de téléphone'} · {patient.email}
                  </span>
                </span>
                <span className="texte-petit texte-secondaire">
                  {patient.prochain_rendez_vous
                    ? `Prochain rendez-vous : ${dateLongue(patient.prochain_rendez_vous)} à ${heure(patient.prochain_rendez_vous)}`
                    : 'Aucun rendez-vous à venir'}
                </span>
                <Link to={`/espace-secretariat/patients/${patient.id}`} className={`texte-petit ${styles.lien}`}>
                  Voir la fiche
                </Link>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  )
}
