## Le problème
Une petite société de transport doit répartir ses livraisons du jour entre plusieurs véhicules : capacité limitée, pauses obligatoires, clients qui n'ouvrent qu'à certaines heures, bouchons aux heures de pointe. À la main, on obtient une tournée qui marche, rarement une bonne tournée.

## Ce que ça fait
- Une page web unique, sans serveur, pensée pour le téléphone : villes, flotte, planification et feuille de route.
- Deux modes : à vol d'oiseau, ou **par la route** avec les vraies distances et durées (OpenStreetMap / OSRM).
- Trafic selon l'heure, créneaux « pas avant / au plus tard », plusieurs dépôts, véhicules indisponibles (entretien, papiers expirés).
- Export CSV de la feuille de route.

![Carte de Belgique avec deux tournées tracées par la route](../images/tournee-carte.webp)

## Comment
1. Chaque client est rattaché au dépôt le plus proche.
2. Répartition entre véhicules par la méthode des économies de **Clarke & Wright**.
3. Ordre de passage optimisé : plus proche voisin, **2-opt**, **Or-opt**, **3-opt** ou **recuit simulé**.
4. Échanges entre véhicules puis **recherche à grand voisinage (LNS)**.

Tout coût passe par une simulation complète de la tournée : avec le trafic et les créneaux, le gain d'un mouvement ne se calcule pas localement. Les matrices routières sont asymétriques, ce qui change aussi le calcul du 2-opt.

## Mesuré, pas supposé
Sur l'instance de référence **berlin52** (optimum connu : 7 542), un « labo en direct » montre chaque algorithme converger étape par étape :

- plus proche voisin : +19,1 %
- 2-opt : +6,9 %
- 3-opt : +5,3 %
- recuit simulé : +1,5 % (et 0,0 % sur certaines graines)

![Labo : le recuit simulé atteint l'optimum de berlin52](../images/tournee-labo.webp)

## Ce que j'ai appris
- Un benchmark avec optimum connu évite de se raconter des histoires sur la qualité d'un algorithme.
- Les versions « pas à pas » des algorithmes sont testées pour donner **exactement** le même résultat que les versions directes.
- 41 tests (Python et JavaScript), aléa toujours reproductible par graine.
