# Dictionnaire des données

## Source

| | |
|---|---|
| Producteur | Ministère de l'Économie, via data.economie.gouv.fr |
| Jeu de données | Prix des carburants en France – flux instantané (v2) |
| Licence | Licence Ouverte / Etalab |
| Mise à jour | En continu par les stations ; téléchargé toutes les heures par `scripts/fetch_prices.sh` |
| Fichier local | `data/stations.json` (environ 9 800 stations, 47 colonnes) |

## Colonnes utilisées par l'application

| Colonne brute | Type | Description | Traitement dans l'appli |
|---|---|---|---|
| `id` | entier | Identifiant unique de la station | Repris tel quel |
| `adresse` | texte | Adresse de la station | Repris tel quel |
| `cp` | texte | Code postal | Repris tel quel |
| `ville` | texte | Commune | Repris tel quel |
| `latitude` | nombre | Latitude WGS84 **multipliée par 100 000** (ex. 4365100 = 43,651°) | Divisée par 100 000 |
| `longitude` | nombre | Longitude WGS84 multipliée par 100 000 | Divisée par 100 000 |
| `prix` | texte (JSON) | Liste des carburants vendus : `@nom` (carburant), `@valeur` (prix en €/L), `@maj` (date de mise à jour) | Transformée en une colonne par carburant ; les prix ≤ 0 sont ignorés |

Carburants obtenus : **Gazole, SP95, SP98, E10, E85, GPLc** (prix en €/L, vide si la station ne le vend pas).

## Autres colonnes du fichier (non utilisées)

| Colonne | Description |
|---|---|
| `pop` | Type d'implantation : `R` = route, `A` = autoroute |
| `horaires`, `horaires_jour`, `horaires_automate_24_24` | Horaires d'ouverture et présence d'un automate 24 h/24 |
| `services`, `services_service` | Services proposés (boutique, lavage, gonflage...) |
| `rupture`, `<carburant>_rupture_debut`, `<carburant>_rupture_type` | Ruptures de stock : date de début et type (`temporaire` ou `definitive`) |
| `carburants_disponibles`, `carburants_indisponibles` | Listes des carburants vendus ou non |
| `carburants_rupture_temporaire`, `carburants_rupture_definitive` | Carburants en rupture, séparés par `;` |
| `<carburant>_prix`, `<carburant>_maj` | Prix et date de mise à jour déjà extraits par la source (doublon de `prix`) |
| `geom` | Coordonnées en degrés (`lon`, `lat`) |
| `departement`, `code_departement`, `region`, `code_region` | Localisation administrative |

## Géocodage

| | |
|---|---|
| API | Géoplateforme IGN : `https://data.geopf.fr/geocodage/search` |
| Appelée par | `scripts/geocode.sh` |
| Réponse utilisée | `features[0].geometry.coordinates` (dans l'ordre **[longitude, latitude]**) et `features[0].properties.label` (nom affiché) |