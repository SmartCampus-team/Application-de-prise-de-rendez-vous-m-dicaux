# Maquette · page « Mes horaires » (US08, version ordinateur)

À reporter dans le fichier Figma « Atlas Santé » (page 📱 Prototype, nouvelle section « Espace
personnel »), avec les composants existants : en-tête, bouton, champ de saisie.

## Organisation (1440 px)

```
┌──────────────────────────────────────────────────────────────────────────────┐
│ En-tête : logo · navigation · [SB] Salma · Déconnexion                       │
├──────────────────────────────────────────────────────────────────────────────┤
│ Mes horaires de consultation                                                 │
│ Les patients ne peuvent réserver que pendant ces plages.                     │
│                                                                              │
│ [Médecin ▾ Dr Salma Benali]   ← secrétariat uniquement                       │
│ Durée d'un créneau  [30 min ▾]                                               │
│                                                                              │
│ ┌──────────┬──────────────────────────────────────────────────────────────┐  │
│ │ Lundi    │ [09:00] – [12:00]  ✕    [14:00] – [17:00]  ✕   + Ajouter     │  │
│ │ Mardi    │ [09:00] – [12:00]  ✕                            + Ajouter     │  │
│ │ …        │                                                              │  │
│ │ Dimanche │ Fermé                                           + Ajouter     │  │
│ └──────────┴──────────────────────────────────────────────────────────────┘  │
│                                                                              │
│ ⓘ Modifier les horaires ne supprime aucun rendez-vous déjà pris.            │
│                                             [Annuler]  [Enregistrer]         │
└──────────────────────────────────────────────────────────────────────────────┘
```

## Règles d'affichage

- Une ligne par jour ; un jour sans plage affiche « Fermé ».
- Une plage = deux champs heure (pas de 15 min) et une croix pour la supprimer.
- Erreur sous la ligne concernée : « La fin doit être après le début », « Les plages se chevauchent ».
- Mobile (375 px) : chaque jour devient une carte, les plages s'empilent.
- Couleurs et textes : variables de la charte (`primary/500` pour « Enregistrer », `danger/500` pour les erreurs).
