## Le problème
J'ai un organiseur personnel (tâches, agenda, courses, échéances). Je voulais pouvoir demander à un agent IA « qu'est-ce que j'ai aujourd'hui ? » ou « ajoute du lait aux courses », sans lui ouvrir toute ma base ni lui laisser le droit de tout effacer.

## Ce que ça fait
Un **serveur MCP** (Model Context Protocol) en Python qui expose l'organiseur à un agent :

- des **lectures** : résumé du jour, tâches à venir, agenda, échéances, notes, météo ;
- quelques **écritures** seulement : ajouter une tâche ou une course, terminer une tâche, noter une idée ;
- **aucune suppression**, par construction.

```text
Moi   : qu'est-ce que j'ai aujourd'hui ?
Agent : → resume_du_jour
        Agenda : 08:00 travail
        Tâches : réserver le garage …
```

## Comment
- **Confirmation dans la conversation** : une écriture renvoie d'abord une question et un code lié aux paramètres (HMAC) ; elle n'a lieu qu'au second appel, après mon « oui ». La fenêtre de confirmation standard s'affichait sur le PC, pas sur le téléphone : la session restait bloquée.
- **Journal d'audit** : chaque tentative d'écriture, acceptée ou non, est notée.
- **Masquage RGPD** de toute réponse : IBAN, e-mails, téléphones, numéro national, cartes.
- Les dates et récurrences sont calculées par le code de l'organiseur lui-même (pont Node), pas recopiées.
- Les descriptions des outils sont le vrai prompt de l'agent : elles sont écrites et relues comme du code.

## Ce que j'ai appris
- Un outil d'agent qui écrit = périmètre étroit + audit + confirmation là où l'utilisateur se trouve.
- 57 tests contre un faux serveur ; aucun appel réel pendant les tests.
