# Recette US22 · Le secrétariat prend un rendez-vous pour un patient qui appelle (BF17)

Décisions du Product Owner (Sprint 3) : un nouveau patient a une **fiche sans mot de passe** ; le secrétariat
réserve **jusqu'au début du créneau** (le délai de 4 heures de RG07 ne vaut que pour la réservation en ligne) ;
RG05 et RG06 s'appliquent ; la secrétaire est l'auteur du rendez-vous (BNF13).

Prérequis : données fictives neuves, mot de passe `AtlasSante2026!`. Fatima Ouali a une fiche sans compte en
ligne (`fatima.ouali@atlas-sante.test`, 0600000006).

| # | Action | Résultat attendu | OK ? |
|---|---|---|---|
| 1 | Connexion `secretaire@atlas-sante.test` → planning du jour, un créneau libre **dans moins de 4 heures** | Fenêtre « Nouveau rendez-vous » : médecin, date et heure du créneau | |
| 2 | Chercher `idrissi` → choisir Hamza Idrissi → motif « Fièvre depuis hier » → « Confirmer le rendez-vous » | Message « Rendez-vous de Hamza Idrissi avec Dr … enregistré … » ; la case devient le rendez-vous de Hamza ; en tête du journal : « Création … par Khadija Naciri (Secrétariat) » | |
| 3 | Connexion `hamza.idrissi@atlas-sante.test` → Mes rendez-vous | Le rendez-vous est là, avec son motif | |
| 4 | Secrétariat : créneau libre → « Créer sa fiche » : Youssef Tahiri, 06 12 12 12 12, `youssef.tahiri@exemple.ma`, sans cocher l'accord | « Le patient doit accepter le traitement de ses données personnelles (loi 09-08). » | |
| 5 | Cocher l'accord → « Créer la fiche » → motif → Confirmer | Rendez-vous enregistré ; la fiche porte « fiche sans compte en ligne » | |
| 6 | Créer une fiche avec `patient@atlas-sante.test` | « Un compte existe déjà avec cette adresse e-mail : recherchez ce patient. » | |
| 7 | Sara Bennani (rendez-vous chez Dr Leila Chraibi aujourd'hui) : lui prendre un autre rendez-vous chez Dr Chraibi | « Sara Bennani a déjà un rendez-vous à venir avec Dr Leila Chraibi … (RG06) » | |
| 8 | Deux fenêtres secrétariat ouvertes sur le même créneau : réserver dans A, puis dans B | B : « Ce créneau vient d'être réservé. Choisissez-en un autre. » (RG05) | |
| 9 | Créneaux passés du jour | Pâlis et non cliquables | |
| 10 | Connexion `fatima.ouali@atlas-sante.test` avec n'importe quel mot de passe | « E-mail ou mot de passe incorrect. » | |
| 11 | Créer un compte (US01) avec `fatima.ouali@atlas-sante.test` et le téléphone 0611111111 | « La clinique a déjà une fiche à cette adresse e-mail. Saisissez le numéro de téléphone donné au secrétariat … » | |
| 12 | Même inscription avec le téléphone 06 00 00 00 06 | Compte créé, connectée ; Mes rendez-vous montre ceux pris par le secrétariat | |
| 13 | Mobile (375 px) : ouvrir la fenêtre | La fenêtre tient dans l'écran ; champs l'un sous l'autre | |

Tests automatiques : `backend/tests/test_rendez_vous_secretariat.py`, `backend/tests/test_donnees_fictives.py`.

| Testé par | Date | Navigateur | Résultat |
|---|---|---|---|
| | | | |
