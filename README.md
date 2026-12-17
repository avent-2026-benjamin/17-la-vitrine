# Vitrine

Site portfolio statique, en français et en anglais, généré par un petit générateur Python maison (bibliothèque standard uniquement), sans JavaScript.

- `vitrine.toml` : projets montrés et textes courts.
- `contenu/<langue>/` : pages en Markdown (sous-ensemble géré par `vitrine/markdown.py`).
- `python3 -m vitrine.generer` → `_site/`.
- `python3 -m unittest` : parseur, liens relatifs, textes alternatifs, poids des pages, absence de données privées.

À chaque push sur `main`, GitHub Actions lance les tests, puis construit et publie le site sur GitHub Pages. Si un test échoue, rien n'est publié.
