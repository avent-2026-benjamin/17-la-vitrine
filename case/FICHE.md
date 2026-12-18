# 🎄 Jour 17 — La Vitrine (portfolio + CI/CD)

> **Niveau** 🟠 Challengeant · **Budget** 60 min · 📱 Tout depuis le téléphone
> 🎯 **Problème réel :** une URL publique à donner à un recruteur, qui présente tes meilleurs projets et se met à jour seule
> 🧠 **Concept :** l'intégration et le déploiement continus (CI/CD) : tests → construction → publication à chaque push
> 🛠️ **Compétence Claude Code :** donner à l'agent l'accès au retour (logs de CI) pour qu'il corrige seul
> ✅ **Bonne pratique 2027 :** chaque dépôt a une CI qui lance les tests. Une branche rouge ne se fusionne pas

> 🤖 Claude : lis d'abord `../../REGLES.md`.

## Le problème
Les projets existent (Avent, Intendant, ptits jeux…), mais un recruteur ne fouillera pas 20 dépôts privés. On veut un site sobre : une page par projet choisi (problème réel, ce que ça fait, captures, techniques, ce que j'ai appris), généré depuis les dossiers et publié automatiquement.

## Ce que tu décides
1. Les projets à montrer (Claude en propose 5 à 6 d'après ce qui existe) et ce qui reste privé.
2. Le ton et la langue : français, anglais ou les deux.
3. L'hébergement : GitHub Pages sur un dépôt public (c'est toi qui le crées depuis l'appli GitHub), ou autre.

## 🛠️ La compétence du jour (Claude la met en place)
1. Claude écrit le workflow `.github/workflows/deploy.yml` (tests → build → déploiement Pages) en vérifiant les **versions actuelles** des actions dans la doc GitHub, pas de mémoire.
2. Quand la CI échoue (ça arrivera), Claude **lit lui-même les logs** : via `gh` si disponible (installation légère), sinon via l'API GitHub. Il corrige et repousse.
3. Le journal note la différence entre « je te colle le log » et « tu le lis toi-même » : un agent est efficace quand il a accès au retour.

## Spécification du MVP (pour Claude)
1. **Générateur de site statique** maison (Python stdlib) : lit un `vitrine.yml` (projets choisis, textes) et les README, JOURNAL et captures des projets, puis produit un site HTML/CSS sans JS obligatoire.
2. **Parseur Markdown** maison pour le sous-ensemble utilisé (titres, listes, liens, code, images, gras/italique), testé.
3. **Pages** : accueil (qui je suis en 3 lignes, cartes des projets), une page par projet, page « comment je travaille avec l'IA » tirée de `WORKFLOW-2027.md`.
4. **Responsive** (vérifié à 390 px et 1280 px), accessible (contrastes, textes alternatifs), léger.
5. **CI/CD** : tests + build + déploiement à chaque push sur `main`. Les PR lancent seulement les tests.

## Critères d'acceptation
- [x] L'URL publique s'ouvre sur ton téléphone.
- [x] Un push qui casse un test **ne déploie pas** (démontré).
- [x] Claude a lu et corrigé au moins un échec de CI sans que tu copies de log.
- [x] Aucune donnée privée (jeton, e-mail, données de l'Intendant) dans le site.

## 🚀 Prompt de lancement
```
Lis ../../REGLES.md puis FICHE.md. Pose-moi les questions (propose-moi les projets à montrer).
Construis générateur et parseur en TDD, puis la CI. Quand je t'ai créé le dépôt public, pousse et suis la CI jusqu'au vert.
```

## ⚠️ Pièges (pour Claude)
- GitHub Pages sur un dépôt privé demande un plan payant : dépôt public, donc relecture de ce qui y entre.
- Les chemins relatifs sous `/<dépôt>/` sur Pages cassent les liens absolus.
- Les captures lourdes : les compresser.

