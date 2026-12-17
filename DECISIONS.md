# Décisions (prises seul, sans enjeu pour Benjamin)
- **TOML au lieu de YAML** : `tomllib` est dans la bibliothèque standard, YAML demanderait un parseur de plus.
- **Dépôt public séparé** (`vitrine/` dans le dossier du jour, ignoré par le dépôt privé) : FICHE et JOURNAL restent privés.
- **FR à la racine, EN sous `en/`** ; chaque page a un lien vers sa jumelle.
- **Contenu rédigé à la main** à partir des README/JOURNAL des cases, pas copié : les journaux contiennent des données perso.
- **Mots interdits par empreinte SHA-256** : le contrôle de fuite ne doit pas lui-même publier le nom.
- **Aucun JavaScript**, thème clair/sombre par `prefers-color-scheme`.
