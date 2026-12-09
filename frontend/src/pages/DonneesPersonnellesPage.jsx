import { Link } from 'react-router'

import styles from './DonneesPersonnellesPage.module.css'

// Texte validé dans docs/donnees-personnelles.md (T09, BNF04, loi 09-08).
// Les mentions entre crochets restent à compléter par la clinique avant une mise en ligne réelle.
const DONNEES = [
  [
    'Identité et contact',
    'nom, prénom, adresse e-mail, téléphone',
    'créer votre compte, vous joindre en cas d’imprévu',
  ],
  ['Compte', 'mot de passe, enregistré uniquement sous forme chiffrée', 'sécuriser votre accès'],
  ['Rendez-vous', 'médecin, date, heure, motif, statut', 'organiser vos consultations'],
  ['Traçabilité', 'date et auteur de chaque action sur un rendez-vous', 'sécurité, résolution des litiges'],
]

export default function DonneesPersonnellesPage() {
  return (
    <div className="conteneur">
      <article className={`carte ${styles.page}`} aria-labelledby="titre-donnees">
        <header className={styles.entete}>
          <p className={`texte-legende ${styles.surtitre}`}>Loi n° 09-08</p>
          <h1 id="titre-donnees" className="titre-h1">
            Vos données personnelles
          </h1>
          <p className="texte-secondaire">
            Ce que la Clinique Atlas fait des informations que vous lui confiez en utilisant Atlas Santé.
          </p>
        </header>

        <section>
          <h2 className="titre-h2">Qui traite vos données ?</h2>
          <p>
            La Clinique Atlas, responsable du traitement, gère vos données pour vous permettre de prendre et de suivre
            vos rendez-vous en ligne.
          </p>
        </section>

        <section>
          <h2 className="titre-h2">Quelles données, et pourquoi ?</h2>
          <div className={styles.tableauDefilant}>
            <table className={styles.tableau}>
              <thead>
                <tr>
                  <th scope="col">Catégorie</th>
                  <th scope="col">Données</th>
                  <th scope="col">Utilisation</th>
                </tr>
              </thead>
              <tbody>
                {DONNEES.map(([categorie, donnees, usage]) => (
                  <tr key={categorie}>
                    <th scope="row">{categorie}</th>
                    <td>{donnees}</td>
                    <td>{usage}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="texte-petit texte-secondaire">
            Le motif d’un rendez-vous n’est visible que par le médecin concerné et le secrétariat.
          </p>
        </section>

        <section>
          <h2 className="titre-h2">Finalité et base légale</h2>
          <p>
            Vos données servent uniquement à la gestion de vos rendez-vous. Elles ne sont ni vendues, ni utilisées à des
            fins publicitaires, ni transférées hors du Maroc. Leur traitement repose sur votre consentement, donné en
            cochant la case du formulaire d’inscription ; la date de ce consentement est enregistrée.
          </p>
        </section>

        <section>
          <h2 className="titre-h2">Qui y a accès ?</h2>
          <p>
            Le personnel habilité : le médecin qui vous reçoit, le secrétariat médical et, pour la maintenance du site
            uniquement, l’administrateur. Chacun n’accède qu’aux informations nécessaires à son rôle.
          </p>
        </section>

        <section>
          <h2 className="titre-h2">Combien de temps ?</h2>
          <p>
            Tant que votre compte est actif, puis [durée à fixer par la clinique] après sa clôture. Les rendez-vous
            passés sont conservés pour l’historique de vos consultations.
          </p>
        </section>

        <section>
          <h2 className="titre-h2">Vos droits</h2>
          <ul className={styles.liste}>
            <li>un droit d’accès à vos données ;</li>
            <li>un droit de rectification des données inexactes ou incomplètes ;</li>
            <li>un droit d’opposition, pour des motifs légitimes, au traitement de vos données.</li>
          </ul>
          <p>
            Pour les exercer, écrivez à [adresse e-mail de la clinique] en joignant un justificatif d’identité. Vous
            pouvez aussi saisir la Commission nationale de contrôle de la protection des données à caractère personnel
            (CNDP) :{' '}
            <a href="https://www.cndp.ma" target="_blank" rel="noopener noreferrer">
              www.cndp.ma
            </a>
            .
          </p>
          <p className="texte-petit texte-secondaire">
            Les données de santé sont des données sensibles : leur traitement est soumis à l’autorisation préalable de
            la CNDP. Numéro d’autorisation : [à compléter].
          </p>
        </section>

        <footer className={styles.pied}>
          <Link to="/inscription" className="bouton bouton--primaire">
            Créer un compte
          </Link>
          <Link to="/" className="bouton bouton--contour">
            Retour à l’accueil
          </Link>
        </footer>
      </article>
    </div>
  )
}
