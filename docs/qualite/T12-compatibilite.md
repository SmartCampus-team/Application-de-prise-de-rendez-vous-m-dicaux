# T12 · Compatibilité navigateurs et écrans (BNF09, BNF10)

Objectif : chaque parcours principal fonctionne sur les navigateurs du marché et sur les trois tailles d'écran
de la maquette (téléphone 375 px, tablette 768 px, ordinateur 1440 px).

## Navigateurs visés

Le site est construit par Vite pour la cible « Baseline largement disponible » :

| Navigateur | Version minimale | Poste de test |
|---|---|---|
| Chrome | 107 | Windows 11, Android 14 |
| Edge | 107 | Windows 11 |
| Firefox | 104 | Windows 11 |
| Safari | 16 | macOS ou iPhone (iOS 16) |

Fonctions à surveiller : `URLSearchParams.size` (Safari 17, Firefox 112) n'est plus utilisé, voir
`src/api/requete.js` ; `<dialog>` (Safari 15.4) ; `Array.prototype.at` (Safari 15.4).

## Grille à remplir

Une ligne par parcours ; dans chaque case : ✓, ✗ (avec le numéro du défaut ci-dessous) ou « — » (non testé).

| Parcours | Chrome 1440 | Firefox 1440 | Edge 1440 | Safari 1440 | Chrome Android 375 | Safari iPhone 375 | Tablette 768 |
|---|---|---|---|---|---|---|---|
| Recherche d'un médecin par spécialité et par nom (US06, US07) | | | | | | | |
| Créneaux d'un médecin, sélecteur de jour (US09) | | | | | | | |
| Inscription, connexion, déconnexion (US01 à US03) | | | | | | | |
| Réservation et confirmation (US10, US12) | | | | | | | |
| Mes rendez-vous, historique (US13, US14) | | | | | | | |
| Modifier, annuler un rendez-vous (US15, US16) | | | | | | | |
| Agenda du médecin, vues Semaine et Jour (US18) | | | | | | | |
| Planning du secrétariat et nouveau rendez-vous (US21, US22) | | | | | | | |
| Recherche de patient, fiche (US24) | | | | | | | |
| Déplacer, annuler par le secrétariat (US23) | | | | | | | |
| Administration : spécialités, médecins, comptes (US25 à US27) | | | | | | | |

À chaque case, vérifier aussi : pas de défilement horizontal de la page (la grille de l'agenda et du planning
défile dans son propre cadre), fenêtres de confirmation lisibles, champs utilisables au clavier, Échap ferme
une fenêtre.

## Défauts trouvés

| N° | Navigateur, écran | Page | Défaut | Correction |
|---|---|---|---|---|
| 1 | Safari 16, Firefox < 112 | Agenda, planning, comptes | L'adresse de l'API perdait ses paramètres (`URLSearchParams.size` absent) : semaine, jour et filtres ignorés | `chaineDeRequete` dans `src/api/requete.js` |

## Tests automatiques

- `frontend/e2e/` : tests Playwright des parcours principaux, sur Chrome, Firefox, Safari (WebKit), un téléphone
  et une tablette. Mode d'emploi dans `frontend/README.md`, partie « Tests de bout en bout ».
- Chaque page, pour chaque rôle, à 375, 768 et 1440 px : aucune page ne déborde horizontalement et aucune
  erreur JavaScript (vérifié sur Chrome pendant le sprint).

| Testé par | Date | Navigateurs | Résultat |
|---|---|---|---|
| | | | |
