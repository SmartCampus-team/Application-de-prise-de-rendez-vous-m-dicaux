# Site web Atlas Santé (React)

Front-end du site Atlas Santé : React 19, Vite 8 et React Router 8, aux couleurs de la charte
du prototype Figma. Le site est responsive : ordinateur, tablette et mobile.

## Lancer le site

Prérequis : Node.js 22.22 ou plus récent (version LTS 24 conseillée), `node --version` pour vérifier.

```bash
npm install
cp .env.example .env      # Windows : copy .env.example .env
npm run dev
```

Le site s'ouvre sur <http://localhost:5173>. Lancer l'API en parallèle (voir `backend/README.md`) :
le pied de page affiche alors « API connectée ».

| Commande | Effet |
|---|---|
| `npm run dev` | serveur de développement avec rechargement automatique |
| `npm run build` | version de production dans `dist/` |
| `npm run preview` | sert la version de production en local |
| `npm run lint` | analyse du code avec oxlint |

## Organisation du code

```
src/
├── main.jsx                 point d'entrée : police, styles globaux, application
├── App.jsx                  routes du site (React Router)
├── api/
│   ├── client.js            client HTTP unique vers l'API, gestion des erreurs
│   └── sante.js             appel GET /sante
├── components/              éléments réutilisables : Header, Footer, Logo, StatutApi
├── layouts/MainLayout.jsx   gabarit commun : en-tête, contenu centré, pied de page
├── pages/                   une page par route
└── styles/
    ├── theme.css            variables de la charte (couleurs, textes, espacements, points de rupture)
    └── global.css           styles de base, styles de texte, boutons, cartes
```

Chaque composant a son fichier `.module.css` : ses classes ne débordent pas sur le reste du site.

## Charte Atlas Santé

Les variables de `src/styles/theme.css` reprennent celles du fichier Figma :

| Figma | CSS |
|---|---|
| `primary/500` (#0F766E) | `var(--primary-500)` |
| `text/secondary` | `var(--text-secondary)` |
| `bg/app` | `var(--bg-app)` |
| Style de texte `Titre/H1` | classe `titre-h1` |
| Composant `Bouton`, variante Primaire | classes `bouton bouton--primaire` |
| Effet `Ombre/Douce` | `var(--ombre-douce)` ou classe `carte` |

Police : Plus Jakarta Sans (400, 500, 600, 700), installée avec le site par `@fontsource`.

## Points de rupture

| Écran | Largeur | Maquette de référence |
|---|---|---|
| Mobile | moins de 768 px | 375 px |
| Tablette | 768 px à 1023 px | — |
| Ordinateur | 1024 px et plus | 1440 px |

On écrit le style mobile d'abord, puis `@media (min-width: 768px)` et `@media (min-width: 1024px)`.
Sous 1024 px (mobile et tablette), la navigation de l'en-tête se replie derrière un bouton menu.

## Appeler l'API

Toujours passer par `src/api/client.js` :

```js
import { api, ErreurApi } from '../api/client.js'

try {
  const etat = await api.get('/sante')
} catch (erreur) {
  if (erreur instanceof ErreurApi) {
    afficherMessage(erreur.message) // message en français, prêt à afficher
  }
}
```

- L'adresse de l'API vient de `VITE_API_URL` (fichier `.env`), `http://localhost:8000` par défaut.
- Une requête abandonne après 10 secondes.
- Toute réponse en échec lève une `ErreurApi` avec `statut` (0 si le serveur n'a pas répondu),
  un `message` en français (le `detail` renvoyé par FastAPI s'il existe) et les `details` bruts.
- Passer `{ signal }` (AbortController) pour annuler une requête quand le composant disparaît.

## Ajouter une page

1. Créer `src/pages/MaPage.jsx` (et `MaPage.module.css` si besoin).
2. Déclarer la route dans `src/App.jsx`, à l'intérieur de `children` pour garder l'en-tête et le pied de page.
3. Si la page doit apparaître dans le menu, l'ajouter à `LIENS` dans `src/components/Header.jsx`.

## Tests de bout en bout (T12)

Les parcours principaux (visiteur, patient, médecin, secrétariat, administrateur) sont rejoués par Playwright
sur 7 profils : `chrome`, `edge`, `firefox`, `safari` (WebKit), `telephone` (Pixel 7), `iphone` (iPhone 14)
et `tablette` (iPad). Chaque test vérifie aussi que la page ne déborde pas horizontalement.

Une fois, pour télécharger les navigateurs de test (Edge doit être installé sur le poste) :

```powershell
npx playwright install chromium firefox webkit
```

Puis, avec l'API (port 8000) et le site (port 5173) démarrés sur des données fictives neuves
(`python -m scripts.donnees_fictives --reinitialiser` dans `backend/`) :

```powershell
npm run test:e2e                          # les 7 profils
npm run test:e2e -- --project=firefox     # un seul profil
npx playwright show-report e2e-rapport    # rapport HTML, avec captures et traces des échecs
```

Le test du patient réserve puis annule son rendez-vous : on peut relancer les tests sans recharger les données.
Variables : `E2E_URL` (adresse du site, `http://localhost:5173` par défaut) ; `E2E_CANAL_CHROME=chrome` pour
utiliser le Chrome du poste au lieu de celui de Playwright.
