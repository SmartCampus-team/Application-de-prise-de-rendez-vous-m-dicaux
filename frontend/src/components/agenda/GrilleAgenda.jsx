import { heure } from '../../outils/dates.js'
import CaseAgenda from './CaseAgenda.jsx'
import styles from './GrilleAgenda.module.css'

/**
 * Grille horaire (vue Semaine de US18) : une ligne par heure de début, une colonne par jour.
 * Générique : le planning du secrétariat (US21) l'utilise avec une colonne par médecin.
 *
 * colonnes : [{ cle, titre, sousTitre, entrees, consultation, miseEnAvant }]
 * onChoisirColonne(colonne) : clic sur l'en-tête (par exemple, passer en vue Jour) ;
 * onEntree(entree, colonne) : clic sur une case (rend les cases cliquables) ;
 * estCliquable(entree) : limite les cases cliquables (par exemple, les rendez-vous seulement).
 */
export default function GrilleAgenda({
  colonnes,
  onChoisirColonne,
  onEntree,
  estCliquable = () => true,
  largeurColonne = '140px',
}) {
  const heures = [...new Set(colonnes.flatMap((c) => c.entrees.map((e) => heure(e.debut))))].sort()
  const ligne = (horaire) => heures.indexOf(horaire) + 2
  const finDe = (entree) => {
    const suivante = heures.findIndex((h) => h >= heure(entree.fin))
    return suivante === -1 ? heures.length + 2 : suivante + 2
  }

  return (
    <div className={styles.defilement}>
      <div
        className={styles.grille}
        style={{
          gridTemplateColumns: `56px repeat(${colonnes.length}, minmax(${largeurColonne}, 1fr))`,
          gridTemplateRows: `auto repeat(${Math.max(heures.length, 1)}, minmax(52px, auto))`,
        }}
      >
        {colonnes.map((colonne, index) => {
          const classes = `${styles.entete} ${colonne.miseEnAvant ? styles.miseEnAvant : ''}`
          const contenu = (
            <>
              <strong>{colonne.titre}</strong>
              {colonne.sousTitre && <span className="texte-legende">{colonne.sousTitre}</span>}
            </>
          )
          return onChoisirColonne ? (
            <button
              key={colonne.cle}
              type="button"
              className={classes}
              style={{ gridColumn: index + 2, gridRow: 1 }}
              onClick={() => onChoisirColonne(colonne)}
            >
              {contenu}
            </button>
          ) : (
            <div key={colonne.cle} className={classes} style={{ gridColumn: index + 2, gridRow: 1 }}>
              {contenu}
            </div>
          )
        })}

        {heures.map((horaire) => (
          <span key={horaire} className={styles.heure} style={{ gridColumn: 1, gridRow: ligne(horaire) }}>
            {horaire}
          </span>
        ))}

        {colonnes.map((colonne, index) =>
          colonne.consultation || colonne.entrees.length > 0 ? (
            colonne.entrees.map((entree) => (
              <div
                key={`${colonne.cle}-${entree.debut}`}
                className={styles.cellule}
                style={{ gridColumn: index + 2, gridRow: `${ligne(heure(entree.debut))} / ${finDe(entree)}` }}
              >
                <CaseAgenda
                  entree={entree}
                  onClic={onEntree && estCliquable(entree) ? (e) => onEntree(e, colonne) : undefined}
                />
              </div>
            ))
          ) : (
            <div
              key={`${colonne.cle}-ferme`}
              className={styles.ferme}
              style={{ gridColumn: index + 2, gridRow: `2 / ${Math.max(heures.length, 1) + 2}` }}
            >
              Pas de consultation
            </div>
          ),
        )}
      </div>
    </div>
  )
}
