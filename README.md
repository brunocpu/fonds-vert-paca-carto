# Fonds vert en Provence-Alpes-Côte d’Azur, 2023–2025

**Carte interactive non officielle des subventions engagées, par commune, mesure, département et programme territorial**

[![tests](https://github.com/brunocpu/fonds-vert-paca-carto/actions/workflows/tests.yml/badge.svg)](https://github.com/brunocpu/fonds-vert-paca-carto/actions/workflows/tests.yml)

Cette carte présente les subventions du Fonds vert engagées en Provence-Alpes-Côte d’Azur au titre des millésimes 2023, 2024 et 2025. Elle est établie à partir des données publiques diffusées sur [data.gouv.fr](https://www.data.gouv.fr/datasets/fonds-vert-liste-des-projets-subventionnes) et les croise avec les programmes territoriaux de l’Agence nationale de la cohésion des territoires (ANCT) et le zonage France ruralités revitalisation (FRR).

> [!IMPORTANT]
> **Site non officiel.** Cette carte a été réalisée à titre personnel. Elle n’émane ni du ministère de la Transition écologique ni d’aucune autre administration, et ses chiffres ne se substituent pas aux publications officielles.
>
> Les données publiques ont été retraitées : localisation des projets, harmonisation des intitulés de mesures et des noms de porteurs. Des tests automatiques contrôlent la cohérence des traitements, non l’exactitude de chaque localisation : des erreurs peuvent subsister. Pour signaler une erreur, voir [Contribuer et signaler une erreur](#contribuer-et-signaler-une-erreur).

## Accès

- **Consulter la carte** : [brunocpu.github.io/fonds-vert-paca-carto](https://brunocpu.github.io/fonds-vert-paca-carto/)
- **Note méthodologique** : [`METHODOLOGIE.md`](METHODOLOGIE.md)
- **Historique des versions** : [`CHANGELOG.md`](CHANGELOG.md)

## Aperçu

![Aperçu de la carte interactive des subventions du Fonds vert en Provence-Alpes-Côte d’Azur](docs/screenshot.png)

## Chiffres clés

| Indicateur | 2023 | 2024 | 2025 | 2023–2025 |
|:---|---:|---:|---:|---:|
| Projets (dossiers distincts) | 584 | 562 | 276 | 1 417 |
| Subventions Fonds vert engagées | 156,4 M€ | 138,1 M€ | 70,4 M€ | 364,9 M€ |
| Subvention médiane par projet | 87 k€ | 87 k€ | 120 k€ | 94 k€ |
| Part des montants localisés | 71 % | 86 % | 90 % | 80 % |
| Communes d’implantation d’au moins un projet localisé | 287 | 277 | 165 | 489 |

Les montants correspondent aux subventions engagées par l’État, et non au coût total des projets ni aux sommes effectivement versées. Quelques dossiers comptent plusieurs lignes ou figurent sur deux millésimes : la carte compte ainsi 1 430 lignes pour 1 417 dossiers.

Sur la période 2023–2025, 80 % des montants (1 082 des 1 430 lignes de projet) sont rattachés à une commune de réalisation, établie ou présumée : un projet porté par une commune est présumé réalisé sur son territoire. Les 20 % restants concernent des projets non localisés : projets dont le cercle est placé, en règle générale, sur la commune du siège de leur porteur (intercommunalité, syndicat, département, région, entreprise), ou projets à vocation territoriale ou répartis sur plusieurs sites.

| Population de la commune | Part des montants localisés |
|:---|---:|
| Moins de 500 habitants | 5 % |
| De 500 à 1 999 habitants | 11 % |
| De 2 000 à 3 499 habitants | 4 % |
| De 3 500 à 9 999 habitants | 10 % |
| 10 000 habitants et plus | 69 % |

### Programmes et zonages territoriaux

| Programme ou zonage | Communes de la région | Communes d’implantation (2023–2025) | Part |
|:---|---:|---:|---:|
| France ruralités revitalisation (FRR, situation au 10 juillet 2025) | 528 | 243 | 46 % |
| dont FRR+ | 89 | 42 | 47 % |
| Petites villes de demain (PVD) | 65 | 57 | 88 % |
| Action cœur de ville (ACV) | 12 | 12 | 100 % |
| Villages d’avenir | 208 | 118 | 57 % |

*Communes accueillant au moins un projet localisé sur la période 2023–2025. Le zonage FRR comprend les communes classées FRR (405 dans la région), FRR+ (89) et les communes « bénéficiaires » du régime transitoire des anciennes zones de revitalisation rurale (34) ; le filtre « FRR » les retient toutes, le filtre « FRR+ » seulement la deuxième catégorie.*

## Fonctionnalités

**Lecture de la carte**

- Choix du millésime : 2023, 2024, 2025 ou cumul 2023–2025, affiché par défaut ; les filtres et la commune consultée sont conservés lors d’un changement de millésime.
- Cercle plein pour les projets localisés, cercle en pointillés pour les projets non localisés ; affichage facultatif des communes sans projet localisé.
- Surface des cercles proportionnelle au montant, selon une échelle identique pour tous les millésimes et tous les filtres, une taille minimale étant appliquée aux plus petits montants ; couleur de la mesure la plus dotée, par axe du Fonds vert, dans une palette choisie pour faciliter la lecture.
- Guide de lecture intégré et rubrique « Sources et méthode » : dates de publication des fichiers, périmètre, liens vers la note méthodologique et les registres.

**Recherche et filtres**

- Recherche insensible aux accents et aux majuscules portant sur les communes (y compris celles sans projet), les projets, les porteurs et les mesures, avec choix de la portée, navigation au clavier et total des projets trouvés.
- Filtres par localisation, par mesure (regroupées par axe, seules les mesures du millésime affiché étant proposées), par département et par programme ou zonage territorial (PVD, ACV, Villages d’avenir, FRR, FRR+) ; les filtres actifs sont rappelés sous forme de pastilles, retirables en un clic.

**Fiche de la commune**

- Projets localisés et non localisés présentés séparément, avec le porteur, le montant, la mesure et, le cas échéant, le motif de localisation ou la commune indiquée dans le fichier source.
- Montants par année et projets portés par l’intercommunalité de la commune, qu’il est possible d’afficher sur la carte.

**Synthèse chiffrée**

- Subventions engagées, part des montants localisés, nombre de projets, communes d’implantation, subvention médiane, répartition par mesure.
- Cinq communes les mieux dotées et répartition selon la taille des communes, calculées sur les projets localisés.
- Mode « Par habitant (départements) » : montant annuel moyen par habitant, rapporté à la population municipale de l’ensemble des communes du département, avec carte choroplèthe.
- Liste des communes affichées, accessible au clavier et aux lecteurs d’écran.

**Export et accessibilité**

- Téléchargement des projets affichés au format CSV (14 colonnes, dont le millésime, le porteur, la subvention engagée, la localisation, son motif et le numéro de dossier), adapté aux tableurs français et accompagné d’une mention de source rappelant le caractère non officiel de la carte.
- Affichage adapté aux écrans mobiles (panneaux en plein écran, sélecteur de millésime) ; navigation au clavier, attributs `aria-*`, attention portée aux contrastes et réduction des animations lorsque le système le demande.

## Données et méthode

### Sources

| Source | Identifiant | Usage |
|:---|:---|:---|
| Fonds vert – liste des projets subventionnés, 2025 (programme 380) | `b5d38c64-3ab9-4d88-acc3-d0a5fd651132` | Projets 2025 |
| Fonds vert – liste des projets subventionnés, 2024 (programme 380) | `1fdc94e1-0f50-4d39-8be3-40ab381ee9c4` | Projets 2024 |
| Fonds vert – liste des projets subventionnés, 2023 (programme 380) | `ac2da594-aea2-4b87-973f-03f406ec4cfd` | Projets 2023 |
| Croisement ANCT (programmes territoriaux) | `617322c7c8e7b27041570e71` | PVD, ACV, Villages d’avenir |
| Liste des communes zonées FRR et FRR+ (direction générale des collectivités locales, situation au 10 juillet 2025) | classeur publié sur [collectivites-locales.gouv.fr](https://www.collectivites-locales.gouv.fr/cohesion-territoriale/france-ruralites-revitalisation) ; information publique, réutilisable (CRPA, art. L321-1 et suivants) | FRR, FRR+ |
| `geo.api.gouv.fr` | API publique | Géocodage, population, intercommunalité |
| `recherche-entreprises.api.gouv.fr` | API publique | Dénominations des porteurs (répertoire Sirene) |
| ADMIN EXPRESS COG CARTO PE (IGN) | service WFS `data.geopf.fr` | Contour des départements |

### Retraitements

- **Périmètre** : six départements (04, 05, 06, 13, 83, 84) et programme 380 uniquement. Les crédits consacrés à la biodiversité (programme 113), publiés séparément depuis 2024, ne sont pas intégrés.
- **Localisation** : un projet est rattaché à la commune où l’investissement physique est réalisé, et non au siège juridique de son porteur. Les décisions sont consignées dans `data/decisions_localisation.csv` (618 dossiers), complété pour 2023 par `data/corrections_2023.json` (115 dossiers).
- **Précision** : chaque projet est classé « localisé » ou « non localisé », avec un motif ; le résultat, projet par projet, figure dans `data/registre_localisation.csv`.
- **Mesures** : les libellés sources, qui varient d’un millésime à l’autre, sont rattachés à des étiquettes stables fondées sur les intitulés officiels.
- **Géographie** : communes géocodées à partir de `geo.api.gouv.fr`, arrondissements de Marseille regroupés ; dénominations des porteurs harmonisées d’après le répertoire Sirene.

Les règles de localisation, la définition des indicateurs et les limites connues sont exposés dans la note méthodologique [`METHODOLOGIE.md`](METHODOLOGIE.md).

## Reproduire la chaîne de traitement

### Prérequis

- Python 3.10 ou version ultérieure ; la chaîne de traitement n’utilise que la bibliothèque standard.
- `pytest` pour les tests (`pip install pytest`).
- Node.js, facultatif, pour les tests de la logique de la carte ; ils sont ignorés en son absence.

### Commandes

```bash
# 1. Facultatif, accès réseau requis : actualisation des référentiels
python extraire_sources.py           # lignes de la région -> data/fonds_vert_*_source.csv
python fetch_communes_paca.py        # référentiel des communes -> data/communes_paca.json
python refresh_geocode_cache.py      # réalignement de data/geocode_cache.json
python fetch_siret_names.py          # dénominations Sirene -> data/siret_cache.json
python fetch_frr.py                  # zonage FRR (liste DGCL) -> data/frr_paca.json
python fetch_departements.py         # contour des départements (IGN) -> data/departements_paca.geojson

# 2. Génération des données de la carte
python build_map.py --year all       # ou --year 2023, 2024, 2025
python generate_combined_data_js.py  # assemblage de data.js
python generate_sources_page.py      # page sources.html

# 3. Vérification
python -m pytest tests/ -v
```

Les fichiers sources et les caches étant versionnés, l’étape 2 s’exécute sans accès au réseau tant que le cache de géocodage couvre toutes les communes concernées ; à défaut, `build_map.py` interroge `geo.api.gouv.fr`. Le contour des départements provient de `data/departements_paca.geojson`, fichier versionné que produit `fetch_departements.py`.

### Tests

La suite comprend 63 tests `pytest` (`python -m pytest tests -q`), répartis en cinq fichiers :

- `tests/test_pipeline.py` (30 tests) : invariants sur les données produites (totaux conservés, corrections appliquées, géocodage complet, codes commune valides, référentiels des mesures et des décisions, registre complet, absence de personne physique parmi les porteurs) ;
- `tests/test_referentiels.py` (19 tests) : zonage FRR, département « certain » des projets non localisés, décisions appliquées selon leur action, projets multi-sites, robustesse du pipeline (en-têtes des fichiers sources, montants illisibles) ;
- `tests/test_logique_js.py` (2 tests) : contrôle de `data.js` et lanceur des 11 tests Node de `logique.js` (recherche, normalisation des accents, échelle des cercles, référentiel des communes) ;
- `tests/test_site.py` (9 tests) et `tests/test_sources_page.py` (3 tests) : pages du site (mentions légales, données personnelles, Sources) et génération de `sources.html`.

Les tests portent sur les fichiers produits : ils doivent être relancés après toute régénération des données.

L’intégration continue (GitHub Actions, `.github/workflows/tests.yml`) s’exécute avec Python 3.10 et 3.12, à chaque envoi sur la branche `main`, à chaque demande de fusion vers celle-ci, ainsi que sur déclenchement manuel. Elle régénère les données (`build_map.py --year all`, `generate_combined_data_js.py`) et la page `sources.html` (`generate_sources_page.py`), vérifie que les fichiers générés et versionnés (`data.js`, `data/paca_*_map_data.json`, `data/registre_localisation.csv`, `data/geocode_cache.json`, `sources.html`) sont à jour (`git diff --exit-code`), puis exécute les tests.

### Publication

Le site est servi par GitHub Pages à partir des fichiers statiques versionnés (`index.html`, `data.js`, `programmes_anct.js`, `logique.js`, pages d’information) ; c’est pourquoi `data.js`, bien que généré, est conservé dans le dépôt. La bibliothèque Leaflet est chargée depuis unpkg et le fond de carte provient d’OpenStreetMap.

## Organisation du dépôt

```text
.
├── index.html                    # page de la carte (Leaflet)
├── logique.js                    # logique de la carte : recherche, agrégats, échelle
├── data.js                       # données générées, versionnées pour la publication
├── programmes_anct.js            # programmes ANCT par commune (fichier statique)
├── extraire_sources.py           # extraits régionaux des fichiers nationaux
├── build_map.py                  # chaîne de traitement 2023–2025
├── generate_combined_data_js.py  # assemblage de data.js
├── generate_sources_page.py      # génération de sources.html (sources et licences)
├── sources.html                  # page générée « Sources et licences »
├── mentions-legales.html         # mentions légales (éditeur non professionnel, hébergeur)
├── donnees-personnelles.html     # traitement des données personnelles
├── fetch_communes_paca.py        # référentiel des communes (geo.api.gouv.fr)
├── fetch_departements.py         # contour des départements (IGN)
├── refresh_geocode_cache.py      # réalignement du cache de géocodage
├── fetch_siret_names.py          # dénominations Sirene des porteurs
├── fetch_frr.py                  # zonage FRR (liste de la DGCL)
├── data/
│   ├── fonds_vert_2023_source.csv    # lignes de la région des fichiers sources (data.gouv.fr)
│   ├── fonds_vert_2024_source.csv
│   ├── fonds_vert_2025_source.csv
│   ├── decisions_localisation.csv    # référentiel des décisions de localisation
│   ├── corrections_2023.json         # corrections propres au millésime 2023
│   ├── registre_localisation.csv     # registre généré, une entrée par ligne des fichiers sources
│   ├── communes_paca.json            # 946 communes : population, centre, intercommunalité
│   ├── frr_paca.json                 # zonage FRR et FRR+ des communes de la région
│   ├── departements_paca.geojson     # contour des départements (IGN, ADMIN EXPRESS)
│   ├── geocode_cache.json            # cache de géocodage
│   ├── siret_cache.json              # cache Sirene
│   ├── paca_2023_map_data.json       # données par millésime (sorties de build_map.py)
│   ├── paca_2024_map_data.json
│   └── paca_2025_map_data.json
├── tests/
│   ├── test_pipeline.py          # invariants sur les données produites (30 tests)
│   ├── test_referentiels.py      # zonage FRR, décisions de localisation, robustesse (19 tests)
│   ├── test_logique_js.py        # contrôle de data.js et lancement des tests Node
│   ├── test_site.py, test_sources_page.py
│   │                             # pages du site : mentions légales, données personnelles, Sources
│   └── logique.test.js           # logique de la carte (11 tests)
├── docs/screenshot.png           # aperçu de la carte
├── .github/
│   ├── ISSUE_TEMPLATE/           # modèles de signalement
│   └── workflows/tests.yml       # intégration continue
├── METHODOLOGIE.md               # note méthodologique
├── CHANGELOG.md                  # historique des versions
├── CONTRIBUTING.md               # guide de contribution
└── LICENSE                       # licence MIT
```

## Contribuer et signaler une erreur

Les signalements sont reçus dans les [tickets GitHub](https://github.com/brunocpu/fonds-vert-paca-carto/issues) du dépôt (compte GitHub nécessaire). Ce canal est public : n’y indiquez aucune donnée personnelle. Pour une demande portant sur vos données personnelles, voir la page [Données personnelles](https://brunocpu.github.io/fonds-vert-paca-carto/donnees-personnelles.html). Trois modèles sont proposés :

- [erreur de localisation](https://github.com/brunocpu/fonds-vert-paca-carto/issues/new?template=erreur-localisation.md) : projet rattaché à une commune erronée ; indiquer l’intitulé exact du projet, le porteur, la commune affichée et la commune attendue, avec l’élément qui la justifie ;
- [anomalie technique](https://github.com/brunocpu/fonds-vert-paca-carto/issues/new?template=bug.md) : comportement inattendu de la carte, de l’export ou de la chaîne de traitement ;
- [suggestion](https://github.com/brunocpu/fonds-vert-paca-carto/issues/new?template=suggestion.md) : fonctionnalité nouvelle ou évolution méthodologique.

Les conventions de contribution sont décrites dans [`CONTRIBUTING.md`](CONTRIBUTING.md). Toute proposition de relocalisation doit citer l’intitulé du projet et son porteur.

## Licence

- **Code** : licence MIT (voir [`LICENSE`](LICENSE)).
- **Données** (répertoire `data/`, `data.js`, `programmes_anct.js`) : elles ne relèvent pas de la licence MIT. Licence Ouverte 2.0 pour le Fonds vert et l’ANCT ; pour les autres sources, voir la page [Sources et licences](https://brunocpu.github.io/fonds-vert-paca-carto/sources.html).

## Crédits et transparence sur l’usage de l’IA

- **Données** : ministère de la Transition écologique (Fonds vert), ANCT, direction générale des collectivités locales (zonage FRR), Insee, IGN, Etalab.
- **Cartographie** : bibliothèque Leaflet ; fond de carte © les contributeurs d’OpenStreetMap.
- **Réalisation** : projet personnel, à caractère non officiel.

Le projet a été réalisé avec l’appui de Claude (Anthropic), utilisé au moyen de Claude Code et du connecteur MCP data.gouv.fr : exploration des jeux de données, rédaction du code et de la documentation, examen des localisations. Le téléchargement, le géocodage et l’harmonisation des noms de porteurs sont des traitements déterministes, dont le code a été écrit avec l’IA. Les décisions de localisation ont été établies avec l’appui de l’IA : des erreurs peuvent subsister. L’usage de l’IA par étape est indiqué dans la note méthodologique (section 10).
