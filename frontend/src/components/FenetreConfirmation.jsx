import { useEffect, useId, useRef } from 'react'

import styles from './FenetreConfirmation.module.css'

/**
 * Fenêtre de confirmation (écran 11, US15), construite sur <dialog> : le focus reste dans la fenêtre,
 * Échap la ferme, et le reste de la page est inactif tant qu'elle est ouverte.
 *
 *   <FenetreConfirmation titre="Annuler ce rendez-vous ?" libelleConfirmer="Oui, annuler"
 *     onConfirmer={annuler} onFermer={() => setOuverte(false)} enCours={envoi} erreur={message}>
 *     <p>Le créneau sera libéré.</p>
 *   </FenetreConfirmation>
 */
export default function FenetreConfirmation({
  titre,
  children,
  libelleConfirmer,
  libelleFermer = 'Retour',
  onConfirmer,
  onFermer,
  enCours = false,
  erreur = '',
  danger = true,
}) {
  const fenetre = useRef(null)
  const idTitre = useId()

  useEffect(() => {
    const dialogue = fenetre.current
    dialogue?.showModal()
    return () => dialogue?.close()
  }, [])

  return (
    <dialog
      ref={fenetre}
      className={styles.fenetre}
      aria-labelledby={idTitre}
      onCancel={(evenement) => {
        evenement.preventDefault() // Échap : c'est le parent qui ferme, pour garder l'état à jour
        if (!enCours) onFermer()
      }}
    >
      <div className={styles.contenu}>
        <h2 id={idTitre} className="titre-h2">
          {titre}
        </h2>
        {children}
        {erreur && (
          <p className="alerte alerte--erreur" role="alert">
            {erreur}
          </p>
        )}
        <div className={styles.boutons}>
          <button type="button" className="bouton bouton--contour" onClick={onFermer} disabled={enCours} autoFocus>
            {libelleFermer}
          </button>
          {onConfirmer && (
            <button
              type="button"
              className={`bouton ${danger ? 'bouton--danger' : 'bouton--primaire'}`}
              onClick={onConfirmer}
              disabled={enCours}
            >
              {enCours ? 'Patientez…' : libelleConfirmer}
            </button>
          )}
        </div>
      </div>
    </dialog>
  )
}
