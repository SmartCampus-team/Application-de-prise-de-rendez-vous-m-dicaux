# Maquette · espace administrateur (US25, réutilisé par US26 et US27)

À reporter dans Figma (nouvelle section « Espace administrateur », 1440 px), avec les composants
existants : en-tête, bouton (Primaire, Contour, Danger), champ de saisie.

## Gabarit commun

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ En-tête du site                                                              │
├───────────────┬──────────────────────────────────────────────────────────────┤
│ ADMINISTRATION│  Titre de la page                          [+ Ajouter …]     │
│ ▸ Spécialités │  Sous-titre                                                  │
│ ▸ Médecins    │  ┌────────────────────────────────────────────────────────┐  │
│               │  │ Liste (tableau)                                        │  │
│ (menu latéral │  └────────────────────────────────────────────────────────┘  │
│  240 px)      │                                                              │
└───────────────┴──────────────────────────────────────────────────────────────┘
```

Mobile (375 px) : le menu latéral devient une rangée d'onglets au-dessus du contenu ; le
tableau devient une liste de cartes.

## Liste (exemple : Spécialités)

| Nom | Médecins | État | Actions |
|---|---|---|---|
| Cardiologie | 3 | ● Active | Renommer · Désactiver |
| Ancienne spécialité | 0 | ○ Désactivée | Renommer · Réactiver · Supprimer |

- « Supprimer » n'apparaît que si aucun médecin n'est rattaché ; sinon seule la désactivation est possible.
- État : pastille verte (`success/500`) ou grise (`text/tertiary`).

## Formulaire (ajout ou modification)

Carte au-dessus de la liste : un champ par information, boutons « Annuler » (Contour) et
« Enregistrer » (Primaire). Erreur sous le champ concerné (`danger/500`), par exemple
« Cette spécialité existe déjà. ».
