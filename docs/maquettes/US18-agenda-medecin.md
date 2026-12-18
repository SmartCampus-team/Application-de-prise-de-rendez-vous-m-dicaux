# Maquette · agenda du médecin (US18, version ordinateur)

L'agenda est absent du prototype Figma (écrans patients seulement). À reporter dans le fichier « Atlas Santé »,
page 📱 Prototype, section « Espace médecin », avec les couleurs de statut déjà utilisées pour les cartes
rendez-vous (À venir en bleu, Terminé en vert, Absent en orange).

## Vue Semaine (par défaut sur ordinateur)

```
┌────────────────────────────────────────────────────────────────────────────────────────────┐
│ Mon agenda · Dr Salma Benali                                    [Gérer mes horaires]       │
│ [‹ Semaine précédente] [Aujourd'hui] [Semaine suivante ›]        ( Semaine | Jour )        │
│ Semaine du 14 au 20 décembre 2026        12 rendez-vous · 30 créneaux libres                │
├────────┬──────────────┬──────────────┬──────────────┬──────────────┬──────────────┬────────┤
│        │ lun. 14 déc. │ mar. 15 déc. │ mer. 16 déc. │ jeu. 17 déc. │ ven. 18 déc. │ sam.   │
├────────┼──────────────┼──────────────┼──────────────┼──────────────┼──────────────┼────────┤
│ 09:00  │ Sara Bennani │   Libre      │   Libre      │   Libre      │░ Formation ░│  Pas de │
│        │ Contrôle     │              │              │              │░░░░░░░░░░░░░│ consul- │
│ 09:30  │   Libre      │ I. Kettani   │   Libre      │   Libre      │░░░░░░░░░░░░░│ tation  │
│  …     │              │ Douleurs …   │              │              │              │         │
└────────┴──────────────┴──────────────┴──────────────┴──────────────┴──────────────┴────────┘
```

- Une colonne par jour, une ligne par créneau (durée du créneau du médecin, RG04).
- Un rendez-vous montre le patient, l'heure et le motif ; sa couleur suit son statut.
- Les périodes bloquées (congés, réunion, formation, garde) sont grisées et hachurées, avec leur motif.
- Les créneaux passés sont pâlis ; la colonne du jour est mise en avant.
- Les rendez-vous annulés n'apparaissent pas : leur créneau est libre (RG09).

## Vue Jour (par défaut sur téléphone et tablette)

```
[‹ Jour précédent] [Aujourd'hui] [Jour suivant ›]   ( Semaine | Jour )
Mardi 15 décembre
09:00 – 09:30   Libre
09:30 – 10:00   Imane Kettani · À venir
                Motif : Douleurs thoraciques à l'effort
10:00 – 10:30   Libre
14:00 – 17:00   Bloqué · Formation
```

## Règles

- Le motif n'est visible que par le médecin concerné et le secrétariat (BNF05) : l'agenda est celui du
  médecin connecté (`/medecins/moi/agenda`), sans identifiant dans l'adresse.
- La semaine affichée et la vue sont gardées dans l'adresse (`?vue=jour&date=2026-12-15`) : Retour et F5
  ramènent au même endroit.
