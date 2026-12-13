import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router'

import { seConnecter } from '../api/auth.js'
import { avecRetour, pageApresConnexion } from '../auth/roles.js'
import { useAuth } from '../auth/useAuth.js'
import ChampSaisie from '../components/ChampSaisie.jsx'
import styles from './ConnexionPage.module.css'

const FORME_EMAIL = /^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$/

function verifier({ email, motDePasse }) {
  const erreurs = {}
  if (!email.trim()) erreurs.email = 'Saisissez votre adresse e-mail.'
  else if (!FORME_EMAIL.test(email.trim())) erreurs.email = 'Cette adresse e-mail n’est pas valide.'
  if (!motDePasse) erreurs.motDePasse = 'Saisissez votre mot de passe.'
  return erreurs
}

// Écran 02 du prototype, en version site web.
export default function ConnexionPage() {
  const navigate = useNavigate()
  const [parametres] = useSearchParams()
  const { connecter } = useAuth()
  const retour = parametres.get('retour')
  const [valeurs, setValeurs] = useState({ email: '', motDePasse: '' })
  const [erreurs, setErreurs] = useState({})
  const [erreurServeur, setErreurServeur] = useState('')
  const [envoi, setEnvoi] = useState(false)

  const modifier = (champ) => (evenement) => setValeurs((v) => ({ ...v, [champ]: evenement.target.value }))

  async function envoyer(evenement) {
    evenement.preventDefault()
    const nouvellesErreurs = verifier(valeurs)
    setErreurs(nouvellesErreurs)
    setErreurServeur('')
    if (Object.keys(nouvellesErreurs).length > 0) return

    setEnvoi(true)
    try {
      const reponse = await seConnecter(valeurs.email.trim(), valeurs.motDePasse)
      connecter(reponse)
      navigate(pageApresConnexion(retour, reponse.utilisateur.role), { replace: true })
    } catch (erreur) {
      setErreurServeur(erreur.message)
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <div className="conteneur">
      <section className={`carte ${styles.carte}`} aria-labelledby="titre-connexion">
        <div className={styles.entete}>
          <h1 id="titre-connexion" className="titre-h1">
            Connexion
          </h1>
          <p className="texte-secondaire">Accédez à votre espace Atlas Santé.</p>
        </div>

        {retour?.startsWith('/reserver') && !erreurServeur && (
          <p className="alerte alerte--info">Connectez-vous, ou créez votre compte, pour réserver le créneau choisi.</p>
        )}
        {erreurServeur && (
          <p className="alerte alerte--erreur" role="alert">
            {erreurServeur}
          </p>
        )}

        <form className="formulaire" onSubmit={envoyer} noValidate>
          <ChampSaisie
            libelle="Adresse e-mail"
            type="email"
            name="email"
            autoComplete="email"
            placeholder="prenom.nom@exemple.ma"
            value={valeurs.email}
            onChange={modifier('email')}
            erreur={erreurs.email}
          />
          <ChampSaisie
            libelle="Mot de passe"
            type="password"
            name="mot_de_passe"
            autoComplete="current-password"
            value={valeurs.motDePasse}
            onChange={modifier('motDePasse')}
            erreur={erreurs.motDePasse}
          />
          <button type="submit" className="bouton bouton--primaire" disabled={envoi}>
            {envoi ? 'Connexion…' : 'Se connecter'}
          </button>
        </form>

        <p className={`texte-petit texte-secondaire ${styles.pied}`}>
          Pas encore de compte ? <Link to={avecRetour('/inscription', retour)}>Créer un compte</Link>
        </p>
      </section>
    </div>
  )
}
