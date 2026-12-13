import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router'

import { erreursParChamp } from '../api/erreurs.js'
import { creerComptePatient } from '../api/inscription.js'
import { avecRetour, pageApresConnexion } from '../auth/roles.js'
import { useAuth } from '../auth/useAuth.js'
import ChampSaisie from '../components/ChampSaisie.jsx'
import styles from './InscriptionPage.module.css'

const VIDE = {
  prenom: '',
  nom: '',
  email: '',
  telephone: '',
  mot_de_passe: '',
  confirmation_mot_de_passe: '',
  consentement: false,
}

const FORME_EMAIL = /^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$/
const FORME_TELEPHONE = /^(?:\+212|00212|0)[5-7]\d{8}$/

// Mêmes règles que l'API, vérifiées avant l'envoi pour répondre tout de suite.
function verifier(v) {
  const e = {}
  if (!v.prenom.trim()) e.prenom = 'Saisissez votre prénom.'
  if (!v.nom.trim()) e.nom = 'Saisissez votre nom.'
  if (!FORME_EMAIL.test(v.email.trim())) e.email = 'Saisissez une adresse e-mail valide.'
  if (!FORME_TELEPHONE.test(v.telephone.replace(/[\s.-]/g, '')))
    e.telephone = 'Numéro invalide (exemple : 06 12 34 56 78).'
  if (v.mot_de_passe.length < 8) e.mot_de_passe = 'Le mot de passe doit compter au moins 8 caractères.'
  if (v.confirmation_mot_de_passe !== v.mot_de_passe)
    e.confirmation_mot_de_passe = 'Les deux mots de passe ne sont pas identiques.'
  if (!v.consentement) e.consentement = 'Cochez cette case pour créer votre compte.'
  return e
}

// Écran 03 du prototype, en version site web.
export default function InscriptionPage() {
  const navigate = useNavigate()
  const [parametres] = useSearchParams()
  const retour = parametres.get('retour') // créneau choisi avant de créer le compte (US10)
  const { connecter } = useAuth()
  const [valeurs, setValeurs] = useState(VIDE)
  const [erreurs, setErreurs] = useState({})
  const [erreurServeur, setErreurServeur] = useState('')
  const [envoi, setEnvoi] = useState(false)

  const modifier = (champ) => (evenement) => {
    const { type, checked, value } = evenement.target
    setValeurs((v) => ({ ...v, [champ]: type === 'checkbox' ? checked : value }))
  }

  async function envoyer(evenement) {
    evenement.preventDefault()
    const nouvellesErreurs = verifier(valeurs)
    setErreurs(nouvellesErreurs)
    setErreurServeur('')
    if (Object.keys(nouvellesErreurs).length > 0) return

    setEnvoi(true)
    try {
      const reponse = await creerComptePatient({ ...valeurs, email: valeurs.email.trim() })
      connecter(reponse)
      navigate(pageApresConnexion(retour, reponse.utilisateur.role), { replace: true })
    } catch (erreur) {
      const parChamp = erreursParChamp(erreur)
      setErreurs(parChamp)
      setErreurServeur(Object.keys(parChamp).length > 0 ? 'Corrigez les champs signalés.' : erreur.message)
    } finally {
      setEnvoi(false)
    }
  }

  const champ = (nom) => ({ name: nom, value: valeurs[nom], onChange: modifier(nom), erreur: erreurs[nom] })

  return (
    <div className="conteneur">
      <section className={`carte ${styles.carte}`} aria-labelledby="titre-inscription">
        <div className={styles.entete}>
          <h1 id="titre-inscription" className="titre-h1">
            Créer un compte
          </h1>
          <p className="texte-secondaire">Réservez vos rendez-vous en ligne, sans appeler la clinique.</p>
        </div>

        {erreurServeur && (
          <p className="alerte alerte--erreur" role="alert">
            {erreurServeur}
          </p>
        )}

        <form className="formulaire" onSubmit={envoyer} noValidate>
          <div className={styles.ligne}>
            <ChampSaisie libelle="Prénom" autoComplete="given-name" {...champ('prenom')} />
            <ChampSaisie libelle="Nom" autoComplete="family-name" {...champ('nom')} />
          </div>
          <ChampSaisie libelle="Adresse e-mail" type="email" autoComplete="email" {...champ('email')} />
          <ChampSaisie
            libelle="Téléphone"
            type="tel"
            autoComplete="tel"
            placeholder="06 12 34 56 78"
            {...champ('telephone')}
          />
          <ChampSaisie
            libelle="Mot de passe"
            type="password"
            autoComplete="new-password"
            aide="8 caractères minimum."
            {...champ('mot_de_passe')}
          />
          <ChampSaisie
            libelle="Confirmation du mot de passe"
            type="password"
            autoComplete="new-password"
            {...champ('confirmation_mot_de_passe')}
          />

          <div className={styles.consentement}>
            <label className={styles.case}>
              <input
                type="checkbox"
                name="consentement"
                checked={valeurs.consentement}
                onChange={modifier('consentement')}
                aria-invalid={erreurs.consentement ? true : undefined}
                aria-describedby={erreurs.consentement ? 'consentement-erreur' : undefined}
              />
              <span className="texte-petit">
                J’accepte que la Clinique Atlas traite mes données personnelles pour gérer mes rendez-vous, conformément
                à la loi 09-08.{' '}
                <Link to="/donnees-personnelles" target="_blank" rel="noopener">
                  En savoir plus sur mes données
                </Link>
              </span>
            </label>
            {erreurs.consentement && (
              <p id="consentement-erreur" className={`texte-legende ${styles.erreur}`}>
                {erreurs.consentement}
              </p>
            )}
          </div>

          <button type="submit" className="bouton bouton--primaire" disabled={envoi}>
            {envoi ? 'Création du compte…' : 'Créer mon compte'}
          </button>
        </form>

        <p className={`texte-petit texte-secondaire ${styles.pied}`}>
          Déjà un compte ? <Link to={avecRetour('/connexion', retour)}>Se connecter</Link>
        </p>
      </section>
    </div>
  )
}
