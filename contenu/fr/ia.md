En décembre 2026, j'ai construit un projet par jour avec un agent de code (Claude Code), en pilotant surtout depuis mon téléphone. Chaque pratique ci-dessous a été essayée sur un vrai projet avant d'être gardée.

## Démarrer
- **Un plan d'abord**, en étapes vérifiables, corrigé avant tout code. Corriger un plan coûte 30 secondes ; refaire du code, 20 minutes.
- **Un `CLAUDE.md` par projet** dès le premier jour : commandes, architecture courte, pièges, et une **définition de « terminé »** vérifiable.

## Construire
- **TDD : les tests rouges sont commités avant le code.** Ils sont le contrat ; l'agent ne les modifie pas pour faire passer son code.
- **Choix subjectif → trois versions, pas un débat** : trois sous-agents dans trois worktrees git, puis une page qui les compare.
- **Découper, déléguer, intégrer** : un contrat écrit, des sous-agents en parallèle qui ne touchent qu'à leurs fichiers.

## Vérifier
- **Toute sortie d'IA est validée par du code** avant usage : schéma JSON, puis des règles déterministes (sommes, dates, modulo 97).
- **Un prompt se mesure** sur un banc d'essai avec les réponses attendues, il ne se devine pas.
- **Les garde-fous sont des hooks, pas des promesses** : ce que l'agent ne doit jamais faire est bloqué techniquement, et testé.
- **Vérifier à 390 px**, en clair et en sombre, et regarder les captures : des tests verts n'ont jamais vu une page.
- **Générer des données dont on connaît la réponse**, puis des tests par propriétés : quatre bugs trouvés que mes tests à la main laissaient passer.
- **Un agent qui optimise travaille contre une mesure figée** qu'il ne peut pas modifier ; chaque essai est noté et gardé seulement s'il sort du bruit.
- **Relecture automatique avant chaque fusion**, puis tri : vraie remarque (test rouge puis correction), fausse, ou discutable.

## Livrer et automatiser
- **Une branche par version**, fusionnée seulement après un test réel sur téléphone.
- **Chaque dépôt a une CI** qui lance les tests ; une branche rouge ne se fusionne pas, un push rouge ne se déploie pas. Ce site en est l'exemple.
- **Tout processus répété deux fois devient un skill** versionné ; l'outillage (skills, hooks) vit dans un plugin testé comme n'importe quel projet.
- **Utilisable sans l'IA d'abord** : l'outil marche seul, l'IA n'est qu'un accélérateur.

Contact : demo-fuite@exemple.be
