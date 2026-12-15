import { Link } from 'react-router'

import { dateLongue, heure } from '../outils/dates.js'
import styles from './Confirmation.module.css'

// Les trois confirmations de RG13 : après une réservation (US12), une modification (US16), une annulation (US15).
const TEXTES = {
  reservation: {
    titre: 'Réservation confirmée',
    message: 'Votre rendez-vous est enregistré. Présentez-vous 10 minutes avant l’heure prévue.',
    ton: 'succes',
  },
  modification: {
    titre: 'Rendez-vous modifié',
    message: 'Votre rendez-vous est déplacé sur le nouveau créneau ; l’ancien est libéré.',
    ton: 'succes',
  },
  annulation: {
    titre: 'Rendez-vous annulé',
    message: 'Le créneau est libéré. Le rendez-vous reste visible dans votre historique.',
    ton: 'info',
  },
}

function Icone({ action }) {
  return (
    <svg viewBox="0 0 24 24" width="32" height="32" aria-hidden="true">
      <path
        d={action === 'annulation' ? 'M7 7l10 10M17 7L7 17' : 'M5 12.5l4.5 4.5L19 7.5'}
        fill="none"
        stroke="currentColor"
        strokeWidth="2.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  )
}

/**
 * Écran 08 « Réservation confirmée », réutilisé pour la modification et l'annulation (RG13).
 *   <Confirmation action="reservation" rendezVous={rdv} clinique={clinique} />
 *   <Confirmation action="modification" rendezVous={rdv} clinique={clinique} ancienDebut="2026-12-08T09:00:00" />
 */
export default function Confirmation({ action = 'reservation', rendezVous, clinique, ancienDebut }) {
  const { titre, message, ton } = TEXTES[action] ?? TEXTES.reservation
  return (
    <section className={`carte ${styles.carte}`} aria-labelledby="titre-confirmation">
      <span className={`${styles.pastille} ${styles[ton]}`}>
        <Icone action={action} />
      </span>
      <div>
        <h1 id="titre-confirmation" className="titre-h1">
          {titre}
        </h1>
        <p className="texte-secondaire" role="status">
          {message}
        </p>
      </div>
      <dl className={styles.resume}>
        <dt>Médecin</dt>
        <dd>
          {rendezVous.medecin}
          {rendezVous.specialites.length > 0 && ` · ${rendezVous.specialites.join(', ')}`}
        </dd>
        {action === 'modification' && ancienDebut && (
          <>
            <dt>Ancien créneau</dt>
            <dd className={`${styles.ancien} ${styles.date}`}>
              {dateLongue(ancienDebut)} à {heure(ancienDebut)}
            </dd>
          </>
        )}
        <dt>Date</dt>
        <dd className={styles.date}>{dateLongue(rendezVous.debut)}</dd>
        <dt>Heure</dt>
        <dd>
          {heure(rendezVous.debut)} – {heure(rendezVous.fin)}
        </dd>
        <dt>Motif</dt>
        <dd>{rendezVous.motif}</dd>
        <dt>Statut</dt>
        <dd>{rendezVous.statut_libelle}</dd>
        <dt>Adresse</dt>
        <dd>{clinique ? `${clinique.nom}, ${clinique.adresse}` : 'Clinique Atlas'}</dd>
        {clinique && (
          <>
            <dt>Secrétariat</dt>
            <dd>{clinique.telephone}</dd>
          </>
        )}
      </dl>
      <div className={styles.actions}>
        <Link to="/mes-rendez-vous" className="bouton bouton--primaire">
          Voir mes rendez-vous
        </Link>
        <Link to="/" className="bouton bouton--contour">
          Retour à l’accueil
        </Link>
      </div>
    </section>
  )
}
