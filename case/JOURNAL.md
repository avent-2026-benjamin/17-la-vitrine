# Journal — Jour 17
<!-- Tenu par Claude au fil de la session (voir REGLES.md). Benjamin valide la phrase « ce que j'en retiens ». -->

- **Ouverture** : 2026-12-17 14:08
- **Début du chrono** : 16:50
- **MVP atteint à** : 17:20 (30 min)
- **Interventions de Benjamin** :

## Ses décisions et ses idées
- Projets : Tournée du traîneau, Lecteur de Tickets, Majordome. Site FR + EN, prénom seulement.
- Hébergement : il a choisi « ton compte », puis créé le dépôt dans l'orga Avent (`avent-2026-benjamin/17-la-vitrine`), en privé → à passer public pour Pages gratuit.
- Question : « pourquoi Python ? » → fiche (stdlib), zéro dépendance, CI rapide, site final sans JS.

## Déroulé
- 14:08 case ouverte à sa demande (« il y a la case ajd ? »). Questions posées (projets, langue, hébergement, identité) : il a répondu « on commence pas maintenant », donc rien n'est décidé. Chrono pas lancé.
- 16:49 pesée des salaisons faite (hors case), puis « on fait la case 17 ». Questions reposées, réponses à 16:50.
- TDD : tests rouges commités (parseur + site), puis parseur (13 tests) et générateur (25 tests verts). Versions des actions vérifiées sur l'API GitHub (checkout v7, setup-python v7, configure-pages v6, upload-pages-artifact v5, deploy-pages v5).
- /atelier:verif : en file:// les liens cassaient (verif copie la page) → serveur local ; favicon 404 et zones tactiles < 32 px corrigés.
- Relecture avant push public : le nom de famille était en clair dans le filtre anti-fuite et dans un test → remplacé par une empreinte SHA-256, historique réécrit avant tout push. Test modifié pour la confidentialité, pas pour le faire passer.

- 17:08 dépôt public, push. 1er échec de CI (17:09) : `configure-pages` → « Get Pages site failed » (Pages pas activé, `has_pages: false`). Lu par Claude sans jeton : le log brut demande une authentification (403), mais les **annotations** du check-run sont publiques sur un dépôt public. Benjamin n'a rien copié.

- 17:16 Pages activé par Benjamin (Source = GitHub Actions) → commit vide de relance → CI verte (tests, construction, déploiement). Site : https://avent-2026-benjamin.github.io/17-la-vitrine/
- 17:17 démo : fausse adresse e-mail glissée dans le contenu → tests rouges (filtre de confidentialité), construction et déploiement sautés, site en ligne inchangé (vérifié). Annulé à 17:18, CI de nouveau verte.
- Question de Benjamin : « une interface ou mon PC plutôt ? » → Pages gardé (toujours en ligne, gratuit, adresse propre) ; piste : jeton GitHub limité à l'orga + skill `/nouveau-depot` (aucun jeton GitHub sur le PC, seulement la clé SSH).

## Ce que Claude a bien fait
- Échec de CI diagnostiqué seul (annotations publiques), cause expliquée en une ligne.
- Audit de confidentialité de l'historique complet avant le premier push (nom de famille retiré du code et de l'historique).

## Où Benjamin a dû intervenir (et pourquoi)
- Créer le dépôt, le passer public, activer Pages : pas de jeton GitHub avec droits d'admin (clé SSH = push seulement).

## La compétence du jour : ce que j'en retiens
« Un agent qui lit lui-même le retour de la CI corrige en une minute ; si je dois lui copier les logs, c'est moi qui deviens l'outil. »

## Bonne pratique ajoutée à WORKFLOW-2027.md
- Chaque dépôt a une CI ; une branche rouge ne se fusionne pas ; l'agent lit lui-même le retour de la CI.

## Améliorations faites ensuite
Branche `feat/v2-pistes` du dépôt public, fusionnée dans main à 17:58 à sa demande (CI verte, déployée, branche supprimée) :
- Démo jouable de la Tournée (`demos/`, copiée par `outils/importer-demos.sh`, données d'exemple, localStorage).
- CV imprimable FR/EN (`@media print`), depuis vitrine.toml ; expérience/formation non inventées (sections libres à compléter).
- Flux RSS FR/EN (liens absolus, un article par projet).
- Lighthouse dans la CI (@lhci/cli 0.17.0) : seuils perf 90 / a11y 95 / BP 90 / SEO 90. Premier passage local : SEO 90 à cause de hreflang relatifs → hreflang + canonical absolus → 100 partout.
- CI sur toutes les branches (déploiement toujours limité à main) : sinon une branche n'était jamais testée sans PR.
- Spécification changée par la V2 : « pas de JavaScript » sauf dans `demos/` (test adapté dans un commit test: séparé, rouge d'abord).
Piste « jeton + /nouveau-depot » : `commun/github/depot.py` (10 tests, aucune suppression, orga seulement, audit) + skill projet `.claude/skills/nouveau-depot` (avent-2026, pas dans ~/.claude). Jeton reçu à 17:52 (fine-grained, orga seulement, 90 j → expire le 17/03/2027), rangé dans ~/.config/github-avent/jeton (600). Test réel : lecture CI OK, création du dépôt PRIVÉ `17-vitrine-portfolio` + push, Pages (409 déjà actif = OK), DELETE refusé par le code. Audit : ~/.local/state/github-avent/audit.jsonl.

## Reste à faire
- Retravailler le CV (remarque de Benjamin le 17/12, 18:24) : noté dans la boîte à idées de l'Intendant.
- Démo testée sur téléphone : OK (onglet Comparer, labo berlin52).
