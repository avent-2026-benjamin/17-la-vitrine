# Vitrine — CLAUDE.md
Portfolio public (dépôt PUBLIC `avent-2026-benjamin/17-la-vitrine`, GitHub Pages). Tout ce qui est commité est visible.

## Commandes
- Tests : `python3 -m unittest`
- Construire : `python3 -m vitrine.generer` → `_site/`
- Voir : `python3 -m http.server 8765 -d _site` puis `/atelier:verif http://127.0.0.1:8765/index.html --scenario outils/scenario.py` (pas en file:// : verif copie la page)
- CI avec jeton : `python3 ~/projets/avent-2026/commun/github/depot.py ci 17-la-vitrine <sha>` puis `… log 17-la-vitrine <job_id>` (skill /nouveau-depot)
- Logs de CI (dépôt public, sans jeton) : `curl -s https://api.github.com/repos/avent-2026-benjamin/17-la-vitrine/actions/runs?per_page=3`, puis `…/actions/runs/<id>/jobs` (étape en échec) et `…/check-runs/<job id>/annotations` (message d'erreur). Le log brut `…/jobs/<id>/logs` exige un jeton (403).

## Architecture
- `vitrine.toml` (projets + textes FR/EN) → `vitrine/generer.py` (pages, liens relatifs, contrôle de confidentialité) → `_site/`
- `vitrine/markdown.py` : Markdown maison, tout échappé, schémas d'URL dangereux refusés.
- `.github/workflows/deploy.yml` : tests sur push et PR ; build + Pages seulement sur `main` si tests verts.

## Pièges
- Liens TOUJOURS relatifs (le site vit sous `/17-la-vitrine/`). Un test le vérifie.
- Images dans le Markdown : `../images/` en FR, `../../images/` en EN.
- Confidentialité : `confidentialite()` bloque la construction (e-mail, IBAN, téléphone, jetons, mots interdits stockés en SHA-256 : ne jamais écrire le nom de famille en clair, même dans un test).
- Images : WebP < 400 Ko, captures de données d'exemple uniquement.

## Terminé =
Tests verts, /atelier:verif propre (390 px clair/sombre + 1280 px), CI verte, URL publique ouverte sur le téléphone.
