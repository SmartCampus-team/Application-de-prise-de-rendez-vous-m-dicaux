import { useState } from 'react'
import { Link } from 'react-router'

import { creerCompte, listerComptes, modifierCompte, nouveauMotDePasse } from '../../api/adminComptes.js'
import FenetreConfirmation from '../../components/FenetreConfirmation.jsx'
import { useAuth } from '../../auth/useAuth.js'
import { useChargement } from '../../hooks/useChargement.js'
import styles from './Admin.module.css'

const FILTRES = [
  { valeur: '', libelle: 'Tous les rôles' },
  { valeur: 'admin', libelle: 'Administrateurs' },
  { valeur: 'secretaire', libelle: 'Secrétaires' },
  { valeur: 'medecin', libelle: 'Médecins' },
  { valeur: 'patient', libelle: 'Patients' },
]
const ROLES_DU_PERSONNEL = [
  { valeur: 'secretaire', libelle: 'Secrétaire' },
  { valeur: 'admin', libelle: 'Administrateur' },
]
const VIDE = { prenom: '', nom: '', email: '', telephone: '', role: 'secretaire' }

function messageApi(erreur) {
  const detail = erreur?.details?.detail
  if (Array.isArray(detail) && detail.length > 0) {
    const champ = detail[0].loc?.at(-1)
    const libelles = { email: 'Adresse e-mail', telephone: 'Téléphone', prenom: 'Prénom', nom: 'Nom', role: 'Rôle' }
    return `${libelles[champ] ?? 'Formulaire'} : ${String(detail[0].msg).replace(/^Value error, /, '')}`
  }
  return erreur?.message ?? 'Erreur inattendue.'
}

function FormulaireCompte({ onTermine, onAnnuler }) {
  const [valeurs, setValeurs] = useState(VIDE)
  const [erreur, setErreur] = useState('')
  const [envoi, setEnvoi] = useState(false)
  const modifier = (champ) => (e) => setValeurs((v) => ({ ...v, [champ]: e.target.value }))

  async function envoyer(evenement) {
    evenement.preventDefault()
    setEnvoi(true)
    setErreur('')
    try {
      onTermine(await creerCompte({ ...valeurs, telephone: valeurs.telephone.trim() || null }))
    } catch (e) {
      setErreur(messageApi(e))
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <form className={`carte ${styles.formulaire}`} onSubmit={envoyer} noValidate>
      <h2 className="titre-h2">Ajouter un compte du personnel</h2>
      <p className="texte-secondaire">
        Un patient crée son compte lui-même ; un médecin s’ajoute avec sa fiche, depuis la page{' '}
        <Link to="/admin/medecins">Médecins</Link>.
      </p>
      {erreur && (
        <p className="alerte alerte--erreur" role="alert">
          {erreur}
        </p>
      )}
      <div className={styles.grilleChamps}>
        <label className={styles.champ}>
          <span className="texte-petit">Prénom</span>
          <input value={valeurs.prenom} onChange={modifier('prenom')} required />
        </label>
        <label className={styles.champ}>
          <span className="texte-petit">Nom</span>
          <input value={valeurs.nom} onChange={modifier('nom')} required />
        </label>
        <label className={styles.champ}>
          <span className="texte-petit">Adresse e-mail (identifiant de connexion)</span>
          <input type="email" value={valeurs.email} onChange={modifier('email')} required />
        </label>
        <label className={styles.champ}>
          <span className="texte-petit">Téléphone (facultatif)</span>
          <input type="tel" value={valeurs.telephone} onChange={modifier('telephone')} placeholder="05 22 00 00 00" />
        </label>
        <label className={styles.champ}>
          <span className="texte-petit">Rôle</span>
          <select value={valeurs.role} onChange={modifier('role')}>
            {ROLES_DU_PERSONNEL.map(({ valeur, libelle }) => (
              <option key={valeur} value={valeur}>
                {libelle}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div className={styles.boutons}>
        <button type="button" className="bouton bouton--contour" onClick={onAnnuler}>
          Annuler
        </button>
        <button type="submit" className="bouton bouton--primaire" disabled={envoi}>
          {envoi ? 'Création…' : 'Créer le compte'}
        </button>
      </div>
    </form>
  )
}

// Page « Comptes » de l'espace administrateur (US27, BF23) : tous les comptes, rôles du personnel et désactivation.
export default function ComptesPage() {
  const { utilisateur } = useAuth()
  const [role, setRole] = useState('')
  const [recherche, setRecherche] = useState('')
  const q = recherche.trim().length >= 2 ? recherche.trim() : ''
  const liste = useChargement((signal) => listerComptes({ role, q }, { signal }), [role, q])
  const [formulaire, setFormulaire] = useState(false)
  const [message, setMessage] = useState(null)
  const [aRemplacer, setARemplacer] = useState(null) // compte dont on remplace le mot de passe
  const [envoi, setEnvoi] = useState(false)

  const nom = (compte) => `${compte.role === 'medecin' ? 'Dr ' : ''}${compte.prenom} ${compte.nom}`

  async function changer(compte, champs, texte) {
    setMessage(null)
    try {
      await modifierCompte(compte.id, champs)
      setMessage({ type: 'succes', texte })
      liste.recharger()
    } catch (erreur) {
      setMessage({ type: 'erreur', texte: messageApi(erreur) })
    }
  }

  async function remplacerMotDePasse() {
    setEnvoi(true)
    try {
      const { mot_de_passe_provisoire: code } = await nouveauMotDePasse(aRemplacer.id)
      setMessage({ type: 'info', texte: `Nouveau mot de passe provisoire de ${nom(aRemplacer)} : `, code })
      setARemplacer(null)
    } catch (erreur) {
      setMessage({ type: 'erreur', texte: messageApi(erreur) })
      setARemplacer(null)
    } finally {
      setEnvoi(false)
    }
  }

  function cree(compte) {
    setFormulaire(false)
    setMessage({
      type: 'info',
      texte: `Compte de ${compte.prenom} ${compte.nom} (${compte.role_libelle.toLowerCase()}) créé. Mot de passe provisoire à lui communiquer : `,
      code: compte.mot_de_passe_provisoire,
    })
    liste.recharger()
  }

  return (
    <section className={styles.page} aria-labelledby="titre-comptes">
      <header className={styles.enteteAvecAction}>
        <div>
          <h1 id="titre-comptes" className="titre-h1">
            Comptes
          </h1>
          <p className="texte-secondaire">Un compte désactivé ne peut plus se connecter ; ses rendez-vous restent.</p>
        </div>
        {!formulaire && (
          <button type="button" className="bouton bouton--primaire" onClick={() => setFormulaire(true)}>
            + Ajouter un compte du personnel
          </button>
        )}
      </header>

      {message && (
        <p className={`alerte alerte--${message.type}`} role={message.type === 'erreur' ? 'alert' : 'status'}>
          {message.texte}
          {message.code && <code className={styles.code}>{message.code}</code>}
        </p>
      )}

      {formulaire && <FormulaireCompte onTermine={cree} onAnnuler={() => setFormulaire(false)} />}

      <div className={styles.filtres}>
        <label className={styles.champ}>
          <span className="texte-petit">Rôle</span>
          <select value={role} onChange={(e) => setRole(e.target.value)}>
            {FILTRES.map(({ valeur, libelle }) => (
              <option key={valeur} value={valeur}>
                {libelle}
              </option>
            ))}
          </select>
        </label>
        <label className={styles.champ}>
          <span className="texte-petit">Nom ou adresse e-mail</span>
          <input
            type="search"
            value={recherche}
            onChange={(e) => setRecherche(e.target.value)}
            placeholder="2 lettres au moins"
          />
        </label>
      </div>

      {liste.erreur && <p className="alerte alerte--erreur">{liste.erreur.message}</p>}

      <div className={`carte ${styles.tableau}`}>
        <table>
          <thead>
            <tr>
              <th scope="col">Compte</th>
              <th scope="col">Rôle</th>
              <th scope="col">État</th>
              <th scope="col">Actions</th>
            </tr>
          </thead>
          <tbody>
            {(liste.donnees ?? []).map((compte) => {
              const soiMeme = compte.id === utilisateur?.id
              const personnel = compte.role === 'secretaire' || compte.role === 'admin'
              return (
                <tr key={compte.id}>
                  <td data-libelle="Compte">
                    <span className={styles.identite}>
                      <strong>
                        {nom(compte)}
                        {soiMeme && ' (vous)'}
                      </strong>
                      <span className="texte-legende texte-secondaire">{compte.email}</span>
                    </span>
                  </td>
                  <td data-libelle="Rôle">
                    {personnel && !soiMeme ? (
                      <select
                        className={styles.choixRole}
                        aria-label={`Rôle de ${nom(compte)}`}
                        value={compte.role}
                        onChange={(e) =>
                          changer(
                            compte,
                            { role: e.target.value },
                            `${nom(compte)} est maintenant ${e.target.value === 'admin' ? 'administrateur' : 'secrétaire'}.`,
                          )
                        }
                      >
                        {ROLES_DU_PERSONNEL.map(({ valeur, libelle }) => (
                          <option key={valeur} value={valeur}>
                            {libelle}
                          </option>
                        ))}
                      </select>
                    ) : (
                      compte.role_libelle
                    )}
                  </td>
                  <td data-libelle="État">
                    <span className={`${styles.etat} ${compte.actif ? styles.active : ''}`}>
                      {compte.actif ? 'Actif' : 'Désactivé'}
                    </span>
                  </td>
                  <td data-libelle="Actions">
                    <span className={styles.actions}>
                      {!soiMeme && (
                        <button
                          type="button"
                          className={`${styles.action} ${compte.actif ? styles.danger : ''}`}
                          onClick={() =>
                            changer(
                              compte,
                              { actif: !compte.actif },
                              compte.actif
                                ? `Compte de ${nom(compte)} désactivé : il ne peut plus se connecter.`
                                : `Compte de ${nom(compte)} réactivé.`,
                            )
                          }
                        >
                          {compte.actif ? 'Désactiver' : 'Réactiver'}
                        </button>
                      )}
                      <button type="button" className={styles.action} onClick={() => setARemplacer(compte)}>
                        Nouveau mot de passe
                      </button>
                      {compte.role === 'medecin' && (
                        <Link className={styles.action} to="/admin/medecins">
                          Fiche médecin
                        </Link>
                      )}
                    </span>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
        {liste.chargement && !liste.donnees && <p className={styles.chargement}>Chargement…</p>}
        {liste.donnees?.length === 0 && <p className={styles.chargement}>Aucun compte ne correspond.</p>}
      </div>

      {aRemplacer && (
        <FenetreConfirmation
          titre="Remplacer le mot de passe ?"
          libelleConfirmer="Oui, remplacer"
          onConfirmer={remplacerMotDePasse}
          onFermer={() => setARemplacer(null)}
          enCours={envoi}
        >
          <p>
            L’ancien mot de passe de {nom(aRemplacer)} ne fonctionnera plus. Le nouveau, provisoire, ne sera affiché
            qu’une fois : communiquez-le à la personne.
          </p>
        </FenetreConfirmation>
      )}
    </section>
  )
}
