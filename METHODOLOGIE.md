# Note méthodologique — Carte du Fonds vert en Provence-Alpes-Côte d’Azur (2023–2025)

**Version 2.0 — mise à jour du 19 décembre 2026**

Carte : https://brunocpu.github.io/fonds-vert-paca-carto/ · Code source et données retraitées : https://github.com/brunocpu/fonds-vert-paca-carto

## 1. Objet et statut du document

La présente note décrit les sources, la chaîne de traitement, les règles de localisation, les indicateurs et les limites de la carte interactive des subventions du Fonds vert engagées en Provence-Alpes-Côte d’Azur de 2023 à 2025. Elle complète le `README.md`, consacré à l’utilisation et à l’organisation du dépôt.

**Statut.** La carte a été réalisée à titre personnel (usage de l’intelligence artificielle : section 10). Elle n’a aucun caractère officiel : ses chiffres ne se substituent pas aux publications du ministère de la Transition écologique. Le code est publié sous licence MIT ; les licences des données sont indiquées à la section 2.1.

**Conventions.** Un *projet* correspond à un dossier, identifié par son numéro (`numero_dossier_ds`) ; une *ligne* correspond à une ligne d’un fichier source, un dossier pouvant en compter plusieurs. Les *montants* sont les subventions engagées (`montant_engage`). Sauf mention contraire, les chiffres cités portent sur le cumul 2023–2025 produit par la chaîne de traitement à la date de la présente note ; les montants étant arrondis, un total peut différer de la somme de ses composantes.

## 2. Sources et périmètre

### 2.1 Sources de données

| Source | Identifiant (data.gouv.fr) | Usage | Licence | Version utilisée |
|---|---|---|---|---|
| Fonds vert 2023, programme 380 | `ac2da594-aea2-4b87-973f-03f406ec4cfd` | Projets 2023 | Licence Ouverte 2.0 | Publiée le 31/07/2024 |
| Fonds vert 2024, programme 380 | `1fdc94e1-0f50-4d39-8be3-40ab381ee9c4` | Projets 2024 | Licence Ouverte 2.0 | Publiée le 31/07/2025 |
| Fonds vert 2025, programme 380 | `b5d38c64-3ab9-4d88-acc3-d0a5fd651132` | Projets 2025 | Licence Ouverte 2.0 | Publiée le 22/06/2026 |
| Croisement ANCT | `617322c7c8e7b27041570e71` | PVD, ACV, VA, TI, FS, Cités éducatives | Licence Ouverte 2.0 | Extrait versionné (`programmes_anct.js`) |
| Liste des communes zonées FRR et FRR+ (direction générale des collectivités locales) | classeur sur collectivites-locales.gouv.fr | France ruralités revitalisation (FRR et FRR+) | Information publique, réutilisable (CRPA, art. L321-1 et suivants) | Situation au 10/07/2025 |
| `geo.api.gouv.fr` | API publique | Centre, population municipale, nom officiel et intercommunalité des communes | Conditions du service | Relevé du 27/09/2026 |
| ADMIN EXPRESS COG CARTO PE (IGN) | service WFS `data.geopf.fr` | Contour des six départements | Licence Ouverte 2.0 | Relevé du 19/12/2026 |
| `recherche-entreprises.api.gouv.fr` | API publique | Dénomination Sirene, catégorie juridique et commune du siège des porteurs, par SIREN | Conditions du service | Extrait versionné (`data/siret_cache.json`) |
| [Bilan Fonds vert 2025](https://www.ecologie.gouv.fr/sites/default/files/documents/Bilan_Fonds_vert_2025.pdf) (ministère, juin 2026) | PDF | Intitulés officiels des mesures 2025 | — | Juin 2026 |

Les trois fichiers du Fonds vert (jeu « Fonds vert – liste des projets subventionnés ») sont nationaux ; seules leurs lignes relatives à la région, sans les résumés de projets, sont conservées dans `data/` (`fonds_vert_2023_source.csv`, `fonds_vert_2024_source.csv`, `fonds_vert_2025_source.csv`) par `extraire_sources.py` ; leurs adresses de téléchargement figurent dans `YEARS_CONFIG` (`build_map.py`). Leur structure diffère : le fichier 2023 désigne la mesure par `nom_demarche_ds` et le porteur par `nom_beneficiaire_principal` et `siren` ; les fichiers 2024 et 2025 utilisent `demarche`, `raison_sociale_beneficiaire` et `siret_beneficiaire`, et comportent en outre un résumé du projet (`resume_du_projet`), consulté pour les décisions de localisation mais non recopié dans le dépôt, ce texte libre pouvant contenir des noms de personnes.

### 2.2 Périmètre

**Couvert.**

- **Territoire** : région Provence-Alpes-Côte d’Azur, soit six départements (04, 05, 06, 13, 83, 84), sélectionnée sur la colonne `nom_region` des fichiers.
- **Millésimes** : 2023, 2024 et 2025, consultables séparément ou en cumul.
- **Programme budgétaire** : programme 380 (subventions de droit commun du Fonds vert) uniquement.
- **Zonages** : Petites villes de demain, Action cœur de ville, Villages d’avenir (ANCT) et France ruralités revitalisation (FRR et FRR+).
- **Volume** : 1 431 lignes rattachées à la région dans les fichiers (586 pour 2023, 568 pour 2024, 277 pour 2025), dont 1 430 retenues après l’exclusion d’un dossier (section 5.5).

**Non couvert.**

- **Programme 113 (biodiversité)** : à partir de 2024, les crédits consacrés à la biodiversité (« Fonds vert Biodiversité ») sont publiés dans une ressource distincte : `fonds-vert-p113-2024-export.csv` (environ 130 Ko) et `fonds-vert-p113-2025-export.csv` (32 projets en Provence-Alpes-Côte d’Azur, 3,05 M€ en 2025). Ces ressources ne sont pas intégrées à la carte. La mesure « Biodiversité » n’y apparaît donc qu’en 2023 : son absence en 2024 et 2025 résulte d’un changement de périmètre, non d’un arrêt des financements.
- Les autres régions, les autres millésimes et les autres programmes.
- Les sommes effectivement versées et le coût total des projets, que les fichiers ne renseignent pas.

## 3. Chaîne de traitement

### 3.1 Étapes

Le script `build_map.py` traite chaque millésime selon les étapes suivantes.

1. **Acquisition.** L’extrait régional du fichier source est lu dans `data/` et la présence des colonnes attendues est contrôlée. Cet extrait est produit au préalable par `extraire_sources.py` à partir du fichier national de data.gouv.fr.
2. **Sélection régionale.** Seules les lignes dont la colonne `nom_region` vaut `Provence-Alpes-Côte d'Azur` sont retenues.
3. **Exclusion.** Les dossiers faisant l’objet d’une décision `exclure` sont retirés de la carte et des totaux, mais inscrits au registre.
4. **Localisation.** Les décisions `relocaliser` du référentiel (`data/decisions_localisation.csv`) et, pour 2023 uniquement, les corrections de `data/corrections_2023.json` remplacent la commune du fichier source (section 5). Une ligne restée sans commune, ou rattachée à une commune extérieure aux six départements, serait écartée ; aucune ne l’est sur 2023–2025.
5. **Normalisation géographique.** Les arrondissements municipaux de Marseille (13201 à 13216) sont rattachés à la commune de Marseille (13055). Le département est déduit du code de la commune retenue, et non de la colonne `code_departement`.
6. **Montant et mesure.** Le montant engagé est converti en nombre ; le libellé de la mesure est rattaché à une étiquette du référentiel des mesures (section 4).
7. **Porteur.** Le libellé du porteur est remplacé par sa dénomination Sirene lorsque son SIREN figure dans le cache (section 6.3).
8. **Précision de localisation.** Chaque ligne reçoit une classe (localisée ou non localisée) et un motif (section 5.2).
9. **Agrégation et géocodage.** Les lignes sont regroupées par commune ; chaque commune reçoit les coordonnées de son centre, sa population et son nom officiel depuis le cache de géocodage.
10. **Sorties.** Un fichier `data/paca_{année}_map_data.json` par millésime, et le registre `data/registre_localisation.csv`.

Le script `generate_combined_data_js.py` assemble ensuite ces sorties et le référentiel des communes dans `data.js`, chargé par `index.html` avec `logique.js` (calculs de la carte) et `programmes_anct.js` (zonages par commune).

### 3.2 Scripts et fichiers

| Script | Rôle | Fichier produit |
|---|---|---|
| `extraire_sources.py` | Extrait des fichiers nationaux les lignes de la région | `data/fonds_vert_{2023,2024,2025}_source.csv` |
| `fetch_siret_names.py` | Interroge l’API Recherche d’entreprises pour chaque SIREN porteur d’un projet dans la région | `data/siret_cache.json` (643 entités) |
| `refresh_geocode_cache.py` | Réaligne le cache de géocodage sur `geo.api.gouv.fr` (une requête par département) | `data/geocode_cache.json` |
| `fetch_communes_paca.py` | Constitue le référentiel des communes de la région | `data/communes_paca.json` (946 communes) |
| `fetch_frr.py` | Lit la liste des communes zonées FRR et FRR+ de la DGCL (classeur XLSX, bibliothèque standard) | `data/frr_paca.json` (528 communes de la région) |
| `fetch_departements.py` | Télécharge le contour des six départements et en arrondit les coordonnées | `data/departements_paca.geojson` |
| `build_map.py` | Chaîne de traitement principale | `data/paca_{2023,2024,2025}_map_data.json`, `data/registre_localisation.csv` |
| `generate_combined_data_js.py` | Assemblage des données de la carte | `data.js` |
| `generate_sources_page.py` | Génère la page « Sources et licences » | `sources.html` |

### 3.3 Reproductibilité hors ligne

```bash
python build_map.py --year all        # ou --year 2023, 2024, 2025
python generate_combined_data_js.py
python generate_sources_page.py
python -m pytest tests/
```

La chaîne n’utilise que la bibliothèque standard de Python (version 3.10 ou ultérieure ; l’intégration continue teste Python 3.10 et 3.12). Les tests requièrent `pytest`, et Node.js pour ceux de `logique.js`, ignorés en son absence. La chaîne s’exécute sans accès au réseau dès lors que les fichiers sources et les caches versionnés sont complets : `build_map.py` n’interroge `geo.api.gouv.fr` que pour une commune absente du cache de géocodage ou une entrée dépourvue de nom. Les scripts `fetch_*.py` et `refresh_geocode_cache.py` ne servent qu’à mettre à jour les référentiels et les caches.

Le fichier `programmes_anct.js` est statique : aucun script du dépôt ne le produit.

## 4. Référentiel des mesures

Les libellés de mesure changent d’une année à l’autre dans les fichiers sources ; en 2025, le fichier ne porte plus que des libellés abrégés (« Rénovation bâtiment », « Inondations »…). Pour suivre une mesure dans le temps, chaque libellé source est rattaché à une **étiquette unique**, fondée sur les intitulés officiels : intitulés des démarches pour 2023 et 2024 (libellés longs des fichiers), table des mesures du *Bilan Fonds vert 2025* pour 2025. Ce référentiel, établi le 27 septembre 2026, est défini par le dictionnaire `DEMARCHE_SHORT` de `build_map.py`. Les étiquettes et intitulés sont reproduits ci-dessous tels qu’ils figurent dans le code et les fichiers sources.

| Étiquette sur la carte | Intitulé officiel 2023 / 2024 | Intitulé officiel 2025 (libellé CSV) |
|---|---|---|
| Rénovation énergétique des bâtiments publics | Rénovation énergétique des bâtiments publics locaux | *idem* (« Rénovation bâtiment ») |
| Recyclage foncier | Recyclage foncier | *idem* (« Friche – recyclage foncier ») |
| Renaturation des villes et villages | Renaturation des villes et des villages | *idem* (« Renaturation ») |
| Prévention des inondations | Renforcement des aides apportées par les PAPI et appui financier aux collectivités, gestionnaires de digues, dans le cadre de la compétence GEMAPI | Prévention des inondations (« Inondations ») |
| Prévention des incendies de forêt et de végétation | Prévention des risques d'incendies de forêt et de végétation | *idem* (« Incendies ») |
| Prévention des risques émergents en montagne | Appui aux collectivités de montagne soumises à des risques émergents | Adaptation aux risques émergents en montagne (« Montagne ») |
| Recul du trait de côte | Accompagnement pour l'adaptation des territoires littoraux au recul du trait de côte | *idem* (« Trait de côte ») |
| Zones à faibles émissions (ZFE) | Accompagnement du déploiement des zones à faibles émissions mobilité (ZFE) | Accompagnement du déploiement des zones à faibles émissions (« ZFE ») |
| Covoiturage | Développement du covoiturage | *idem* (« Covoiturage ») |
| Mobilités durables en zones rurales | Développement des mobilités durables en zones rurales (2024) | Mobilités durables en zones rurales (« Mobilité Rurales ») |
| Territoires d'industrie | Territoires d'Industrie en transition écologique (2024) | *idem* (« Territoire Industrie ») |
| Appui à l’ingénierie des collectivités | Ingénierie | Appui en ingénierie (« Ingénierie ») |
| Rénovation des parcs de luminaires d'éclairage public | Rénovation des parcs de luminaires d'éclairage public | *mesure supprimée en 2025* |
| Tri et valorisation des biodéchets | Soutien au tri à la source et à la valorisation des biodéchets | Renforcement du tri à la source… (« Biodéchets », aucun projet dans la région) |
| Biodiversité | Accompagnement de la stratégie nationale biodiversité 2030 (2023) | P113, hors carte (section 2.2) |
| Aide aux maires bâtisseurs | — | Aide aux maires bâtisseurs (« Maires batisseurs », nouvelle) |
| Transition écologique maritime | — | Soutien à la planification et à la transition écologiques des espaces maritimes et littoraux (« Mer et Littoral », nouvelle) |
| Aménagements cyclables | — | Aménagements cyclables (nouvelle) |

- Quatre mesures présentent, dans le code, une variante de libellé pour 2023–2024 (par exemple « Soutien aux projets des Territoires d’industrie », à côté de « Territoires d’Industrie en transition écologique ») ; chaque variante est rattachée à la même étiquette.
- Parmi les libellés 2025 sans projet dans la région figurent « SN Biodiversité » (trois dossiers du fichier du programme 380, tous hors de la région, rattachés à l’étiquette « Biodiversité ») et « PCAET » (étiquette « Soutien aux PCAET »).
- Dans l’interface, les étiquettes sont regroupées selon les trois axes du Fonds vert (« Performance environnementale », « Adaptation au changement climatique », « Cadre de vie »), selon l’axe indiqué par le fichier 2023 ; les mesures apparues ensuite y sont rattachées par la carte. « Appui à l’ingénierie des collectivités », que le fichier 2023 rattache à l’axe « Adaptation au changement climatique », est présenté à part, comme mesure transversale : c’est un choix de la carte.
- Un test échoue si le libellé d’une ligne de la région n’est pas couvert par le référentiel, ou si une étiquette n’a pas de couleur dans `index.html`.

## 5. Localisation des projets

### 5.1 Règles

Un projet est rattaché à la commune où l’**investissement physique** est réalisé, et non au siège juridique de son porteur, qui est souvent la commune indiquée par le fichier source. Il en découle les règles suivantes.

1. **Commune désignée par l’intitulé ou le résumé.** Le projet y est placé, même si le fichier source indique une autre commune (exemple : « Rénovation de l’internat du lycée Paul Cézanne à Aix en Provence », porté par la Région, dont le siège est à Marseille). La commune peut être désignée par son nom, ou par celui d’un lieu-dit, d’un quartier ou d’un équipement.
2. **Projet porté par une commune.** Il est présumé réalisé dans cette commune. Deux dossiers de 2024 codés sur une commune voisine sont replacés dans la commune porteuse (Senez et La Mure-Argens).
3. **Projet sans lieu unique** (animation, plan départemental, réseau, travaux dans plusieurs communes) : il est classé non localisé, sans ventilation du montant entre les communes. Son cercle est placé, sauf exception indiquée dans la justification, sur la commune du fichier source ou du siège du porteur, ou, pour certaines lignes de 2023, au chef-lieu du département. Exemple : quatre poteaux d’incendie à Aubignosc, Simiane-la-Rotonde et Vachères, portés par un syndicat dont le siège est à Banon.
4. **Nom de lieu trompeur** (rue Châteauvieux à Caderousse, Pont de Briançon à Jausiers, Plan Porte d’Orange à Carpentras) : il ne donne lieu à aucun déplacement.
5. **Commune du fichier source distincte du siège du porteur.** Cette indication suffit à localiser le projet, sauf si l’intitulé ou le résumé désigne un autre lieu (exemple : la « maison forestière du Brusq », que la source rattache à Aix-en-Provence, se trouve à Val Buëch-Méouge, dans les Hautes-Alpes).
6. **Lieu non établi.** Le projet reste où la source le place et il est classé non localisé. Exemple : « Restructuration bâtiment industriel en logements sociaux », dont ni l’intitulé ni le résumé n’indiquent la commune.

Ces règles sont un choix de la carte ; d’autres conventions sont possibles.

### 5.2 Précision de localisation

Chaque ligne reçoit une précision (champ `loc` : `commune` ou `siege`) et un motif (champ `motif`), calculés par `build_map.py`.

| Motif (libellé affiché) | Critère | Classe | Lignes | Montant |
|---|---|---|---:|---:|
| Projet porté par la commune | Catégorie juridique Insee 7210 (commune et commune nouvelle), projet placé dans la commune du siège du porteur, ou décision `relocaliser` vers la commune porteuse | Localisé | 746 | 131,7 M€ |
| Commune citée ou désignée par l’intitulé ou le résumé du projet | Décision `confirmer` | Localisé | 207 | 88,7 M€ |
| Lieu de réalisation déduit de l’intitulé ou du résumé du projet | Décision `relocaliser`, ou correction 2023 de méthode `intitule` | Localisé | 71 | 38,4 M€ |
| Projet rattaché par la source à une commune distincte de celle du siège du porteur | Décision `confirmer`, indice `commune de la source` ; ni l’intitulé ni le résumé ne citent la commune | Localisé | 34 | 17,7 M€ |
| Lieu de réalisation établi d’après une source publique en ligne | Décision `relocaliser` ou `confirmer`, indice `source en ligne` ; l’adresse de la page figure dans la justification | Localisé | 24 | 16,8 M€ |
| Lieu de réalisation non établi ; projet rattaché à la commune du siège du porteur | Porteur autre qu’une commune, projet placé à son siège, ou décision `non_localise` | Non localisé | 40 | 8,6 M€ |
| Projet à vocation territoriale ou réparti sur plusieurs sites | Décision `territorial` | Non localisé | 298 | 60,8 M€ |
| Commune non renseignée dans la source 2023 ; projet rattaché à la commune du siège du porteur | Correction 2023 de méthode `porteur` | Non localisé | 9 | 2,1 M€ |
| Commune non renseignée dans la source 2023 ; projet rattaché par défaut au chef-lieu du département | Correction 2023 de méthode `chef-lieu` | Non localisé | 1 | 0,1 M€ |

La carte distingue deux classes : les **projets localisés** (cercle plein), dont le lieu de réalisation est établi ou présumé, et les **projets non localisés** (cercle en pointillés). Le lieu est présumé, et non vérifié, pour les projets portés par une commune (36 % des montants) et pour ceux que la source rattache à une commune distincte du siège du porteur (5 %).

Sur 2023–2025, **1 082 lignes et 293,3 M€ (80 %) sont localisées** ; 348 lignes et 71,6 M€ (20 %) ne le sont pas. La part localisée est de 71 % des montants en 2023, 86 % en 2024 et 90 % en 2025. En 2023, 113 lignes du fichier ne mentionnent aucune commune et le fichier ne comporte pas de résumé des projets. Un filtre permet de masquer les projets non localisés.

### 5.3 Décisions et registre

**Décisions** (`data/decisions_localisation.csv`). Ce fichier recense les décisions prises dossier par dossier. Il comporte une ligne par dossier, avec les colonnes `dossier`, `annee`, `action`, `code_commune` et `commune` (commune retenue ; pour un projet `territorial`, commune où le cercle est placé), `indice`, `justification` et `version`. Une décision s’applique à toutes les lignes du dossier, quel que soit le millésime, sous la réserve des dossiers ventilés (section 5.5). La génération échoue si un dossier figure deux fois ou si une action est inconnue.

| Action | Effet | Décisions |
|---|---|---:|
| `relocaliser` | Le projet est placé dans une autre commune que celle du fichier source | 65 |
| `confirmer` | La commune indiquée par la source est conservée (ou, si la source n’en indique pas, celle retenue dans `corrections_2023.json`) ; l’indice précise sur quoi repose ce choix | 258 |
| `territorial` | Projet sans lieu unique, non localisé | 293 |
| `non_localise` | Lieu de réalisation non établi, projet non localisé | 1 |
| `exclure` | Projet sans lieu d’investissement dans la région, retiré de la carte et des totaux | 1 |

Le fichier compte 618 décisions. L’indice est l’intitulé du projet pour 467 d’entre elles, le résumé pour 50, un nom de lieu-dit, de quartier ou d’équipement pour 34, la commune indiquée par la source pour 34 et une source en ligne pour 27 ; les 6 autres reposent sur l’identité du porteur ou sur plusieurs indices.

**Corrections 2023** (`data/corrections_2023.json`). Ce fichier ne concerne que le millésime 2023. Il compte 115 entrées, une par dossier : 113 lignes dépourvues de commune dans le fichier source et 2 relocalisations. Le champ `methode` indique l’origine de la commune retenue : siège du porteur (`porteur`, 74), intitulé du projet (`intitule`, 20) ou, à défaut, chef-lieu du département (`chef-lieu`, 21).

**Registre** (`data/registre_localisation.csv`). Produit par `build_map.py`, il comporte une ligne par ligne des fichiers sources rattachée à la région (1 431, dossier exclu compris), avec la commune de la source, la commune retenue, la précision, le motif et, le cas échéant, la décision et sa justification.

Au total, **643 dossiers** font l’objet d’une correction ou d’une décision : 115 dans `corrections_2023.json` et 618 dans `decisions_localisation.csv`, dont 90 dans les deux.

### 5.4 Méthode d’examen

Les noms de communes de la région, y compris ceux des communes déléguées, ont été recherchés automatiquement dans les intitulés et, pour 2024 et 2025, dans les résumés. Les occurrences ont ensuite été triées avec l’appui de l’IA, car la recherche automatique retient aussi des noms de rues, d’intercommunalités ou de personnes. Pour les projets restés sans commune établie, les lieux-dits, quartiers et équipements cités ont été recherchés dans les toponymes du service de géocodage de l’IGN (`data.geopf.fr`) et sur des pages publiques, dont l’adresse figure dans la justification lorsque la décision repose sur elles. Des erreurs peuvent subsister.

Cet examen repère les écarts décelables dans le texte, non les erreurs tenant à un intitulé lui-même imprécis. Chaque décision est justifiée et peut être contrôlée ; les résumés cités dans les justifications figurent dans les fichiers nationaux publiés sur data.gouv.fr.

### 5.5 Cas particuliers

- **Dossiers ventilés.** Le fichier 2023 contient deux dossiers associant une ligne sans commune et une ligne dont la commune est renseignée : 11501927 (1,6 M€ sans commune, dont le cercle est placé à Draguignan, et 150 k€ à Taradeau) et 11595047 (13,6 k€ sans commune et 20 k€ à Bédarrides). La correction ne porte que sur la ligne sans commune.
- **Dossiers présents sur deux millésimes.** Cinq dossiers figurent à la fois dans les fichiers 2023 et 2024 ; en cumul, chacun compte pour un seul projet. Quatre dossiers de 2024 comptent par ailleurs plusieurs lignes (11338517, 11560120, 14998683 et 17300544). Avec les dossiers ventilés, cela explique l’écart entre 1 430 lignes et 1 417 projets.
- **Arrondissements de Marseille.** Les projets codés sur un arrondissement municipal sont rattachés à Marseille (13055), de même que les sièges des porteurs.
- **Communes déléguées.** La mention d’une commune déléguée conduit à la commune nouvelle : Ristolas à Abriès-Ristolas.
- **Exclusion.** Le dossier n° 24250871 (365 883 €), porté depuis Saint-Pierre-Quiberon (Morbihan), n’a pas de lieu de réalisation dans la région. Il est écarté de la carte et des totaux.
- **Intitulés longs.** Quelques intitulés sont très longs. Ils sont conservés dans les données et l’export, et tronqués à 180 caractères à l’affichage.
- **Commune d’origine.** Lorsqu’un projet est déplacé alors que le fichier source indiquait une commune, celle-ci est conservée (champ `commune_source`, 76 dossiers) et affichée dans la fenêtre de détail et dans l’export.

## 6. Géographie, population et bénéficiaires

### 6.1 Géocodage

Chaque commune est représentée par son centre, tel que le fournit `geo.api.gouv.fr` (coordonnées WGS84), et non par le lieu exact du ou des projets. Les coordonnées, la population et le nom officiel des communes sont conservés dans `data/geocode_cache.json`, mis à jour par `refresh_geocode_cache.py` ; chaque entrée est datée (champ `maj`).

### 6.2 Référentiel des communes et intercommunalités

Le fichier `data/communes_paca.json` (`fetch_communes_paca.py`, relevé du 27 septembre 2026 sur `geo.api.gouv.fr`) recense les 946 communes de la région avec leur nom, leur département, leur population municipale (Insee), leur centre et leur intercommunalité (code EPCI, qui est le SIREN de l’intercommunalité, et nom). Toutes sont rattachées à un EPCI. Ce référentiel sert à afficher et dénombrer les communes sans projet localisé, à ventiler les montants par taille de commune, à calculer la population des départements et à retrouver, par le SIREN du porteur, les projets portés par l’intercommunalité d’une commune. La recherche porte sur l’ensemble de ces communes, y compris celles qui n’ont aucun projet.

### 6.3 Harmonisation des porteurs (Sirene)

Les fichiers sources désignent parfois une même entité juridique par plusieurs libellés (par exemple `AIX MARSEILLE PROVENCE BP MET` et `METROPOLE D'AIX-MARSEILLE-PROVENCE`, qui correspondent au SIREN `200054807`).

Pour chaque SIREN (colonne `siren` en 2023 ; neuf premiers chiffres de `siret_beneficiaire` en 2024 et 2025), `fetch_siret_names.py` interroge l’API publique `recherche-entreprises.api.gouv.fr` et retient le premier résultat : dénomination officielle (`nom_raison_sociale`, à défaut `nom_complet`), catégorie juridique (`nature_juridique`) et commune du siège. Le cache `data/siret_cache.json` compte 643 entités. La dénomination officielle remplace le libellé du fichier ; la catégorie juridique et la commune du siège servent à établir la précision de localisation (section 5.2).

### 6.4 Zonages

Le fichier `programmes_anct.js` associe à chaque commune ses programmes de l’ANCT : Petites villes de demain, Action cœur de ville et Villages d’avenir, proposés comme filtres, ainsi que Territoires d’industrie, France Services et Cités éducatives, présents dans le fichier mais non exposés. Le filtre s’applique à la commune où le projet est représenté.

Le zonage **France ruralités revitalisation (FRR)** remplace, depuis la version 2.0, le classement en zones de revitalisation rurale (ZRR, COG 2021) utilisé jusqu’à la version 1.9. Il provient de la liste des communes zonées FRR et FRR+ publiée par la direction générale des collectivités locales (classeur XLSX national, situation au 10 juillet 2025), lue par `fetch_frr.py` et enregistrée dans `data/frr_paca.json` avec l’empreinte du classeur d’origine. Cette liste est une information publique, réutilisable librement (art. L321-1 et suivants du code des relations entre le public et l’administration). Dans la région, 528 communes figurent dans ce zonage : 405 en FRR (arrêté du 19 juin 2024 modifié), 89 en FRR+ (arrêté du 9 juillet 2025, effet au 1er janvier 2025) et 34 « bénéficiaires », communes des anciennes ZRR dont le régime est prorogé jusqu’au 31 décembre 2029. Le filtre « FRR » retient les trois catégories, le filtre « FRR+ » la seule deuxième. Le zonage est appliqué à l’ensemble des millésimes, quelle que soit la date de chaque projet.

## 7. Indicateurs diffusés et règles de lecture

Tous les indicateurs sont recalculés sur la sélection affichée (millésime, départements, mesures, zonage, affichage ou non des projets non localisés, porteur, recherche) ; l’export au format CSV porte sur la même sélection.

| Indicateur | Définition | Valeur 2023–2025 | Règle de lecture |
|---|---|---|---|
| Subventions engagées | Somme des montants engagés | 364,9 M€ | Ni les sommes versées, ni le coût total des projets |
| Nombre de projets (dossiers) | Dossiers distincts | 1 417 (1 430 lignes) | Un dossier ventilé ou présent sur deux millésimes compte une fois |
| Communes d’implantation | Communes comptant au moins un projet localisé | 489 sur 946 | 17 autres communes n’apparaissent qu’au titre de projets non localisés |
| Part des montants localisés | Montant des projets localisés rapporté au total | 80 % | Part des montants rattachée à une commune de réalisation, établie ou présumée |
| Subvention médiane par projet | Médiane des montants cumulés par dossier | 94 k€ | Affichée en premier : la moyenne est sensible aux dossiers de montant élevé |
| Subvention moyenne par projet | Total divisé par le nombre de dossiers | 258 k€ | Non affichée sur la carte, la médiane lui étant préférée |
| Répartition par mesure | Part de chaque mesure dans le total ; au-delà de six mesures, les cinq premières et « Autres mesures » | — | Porte sur l’ensemble des projets |
| Cinq communes les mieux dotées | Classement sur les seuls projets localisés | — | Les projets non localisés accroissent les montants des communes sièges : 27 % des montants affichés à Marseille ne sont pas localisés |
| Montant annuel moyen par habitant (mode « Par habitant ») | Projets dont le département de réalisation est certain (projets localisés, et projets non localisés portés par le département ou par une intercommunalité située dans un seul département), divisés par la population municipale de l’ensemble des communes du département et par le nombre de millésimes | — | Mesure un volume de financement, non les besoins ni l’équité territoriale ; généralement plus élevé dans les départements peu peuplés |
| Répartition selon la taille des communes | Montants localisés et nombre de communes d’implantation rapporté au nombre total de communes, par strate : moins de 500, 500 à 1 999, 2 000 à 3 499, 3 500 à 9 999, 10 000 habitants et plus | — | Strates établies d’après la population du référentiel des communes |

Précisions sur le mode « Par habitant » : la population est celle de l’ensemble des communes du département, et non des seules communes financées ; les projets non localisés dont le département n’est pas certain ne sont pas comptés ; les départements sont colorés en cinq classes d’égale amplitude, rapportées à la valeur maximale.

Règles de lecture de la carte :

- chaque cercle regroupe des projets rattachés à une même commune ; une commune peut être représentée par deux cercles, l’un pour les projets localisés, l’autre pour les projets non localisés ;
- l’échelle est fixe : rayon = 28 (20 sur petit écran) × √(montant / référence), la référence étant le plus grand cercle du cumul 2023–2025 ; un même montant a donc la même taille quels que soient le millésime et les filtres, et la légende (1 M€, 5 M€, 20 M€) est calculée par la même fonction. La surface est proportionnelle au montant, sous réserve d’un rayon minimal de 1,5 pixel, qui garantit la visibilité des plus petits montants, porté à 3 pixels pour les cercles des projets non localisés ;
- la couleur correspond à la mesure la plus dotée ;
- la fenêtre de détail d’une commune indique ses montants par année (ensemble des projets, hors filtres) et les projets portés par son intercommunalité ; la liste des communes indique, pour chacune, la part localisée de ses montants ;
- l’export, au format des tableurs français (séparateur point-virgule, virgule décimale, UTF-8 avec BOM), comporte pour chaque projet le millésime, le département, la commune, la population, la mesure, l’intitulé, le porteur, le montant, la localisation, le motif, le numéro de dossier et, le cas échéant, la commune du fichier source ; il se termine par une mention de source précisant le caractère non officiel de la carte.

## 8. Limites connues

**Liées aux données sources.**

- Le programme 113 (biodiversité) n’est pas couvert en 2024 et 2025 (section 2.2) ; les millésimes ne sont donc pas strictement comparables.
- Le zonage FRR utilisé est celui de la liste de la direction générale des collectivités locales au 10 juillet 2025, appliqué à tous les millésimes ; un classement ultérieur n’est pris en compte qu’après une nouvelle exécution de `fetch_frr.py`, et le statut de quelques communes peut différer de la version officielle en vigueur.
- La population est la dernière population municipale disponible sur `geo.api.gouv.fr` à la date du relevé.
- La présence des colonnes attendues est contrôlée à chaque génération, mais non l’exactitude de leur contenu. Une nouvelle publication des fichiers peut rendre certaines décisions obsolètes ; aucune mise à jour automatique n’est prévue.

**Liées au retraitement.**

- 20 % des montants ne sont pas localisés ; ils accroissent les montants affichés dans les communes sièges. En 2023, 21 lignes (7,2 M€) sont placées par défaut au chef-lieu du département ; 20 d’entre elles figurent parmi les projets sans lieu unique.
- L’examen des intitulés et des résumés ne décèle pas les erreurs tenant à un texte incomplet ou imprécis (section 5.4).
- 41 % des montants sont rattachés à une commune par présomption : projets portés par une commune, ou commune indiquée par la source et distincte du siège du porteur (section 5.2).
- Le point représentant une commune est son centre, non le lieu exact du ou des projets.

**Liées aux outils techniques.**

- Les tests portent sur des invariants de bout en bout ; le rendu cartographique, les fenêtres de détail et l’export ne sont pas couverts par des tests automatisés.
- L’hébergement sur GitHub Pages n’offre aucune garantie de disponibilité.

## 9. Contrôle qualité

La suite de tests comprend 63 tests `pytest` (`python -m pytest tests -q`) : 30 sur les données produites (`tests/test_pipeline.py`), 19 sur les référentiels et la robustesse du pipeline (`tests/test_referentiels.py`), 2 dans `tests/test_logique_js.py` (l’un exécute les 11 tests Node.js de `logique.js`, l’autre vérifie que `data.js` contient chaque constante une seule fois) et 12 sur les pages du site (`tests/test_site.py`, `tests/test_sources_page.py`). Ils vérifient notamment :

- l’application des décisions et des corrections, et la conservation de la commune d’origine ;
- la conservation des totaux entre fichier source et données produites, en nombre de lignes et en montant (écart inférieur à 1 €), pour chacun des trois millésimes ;
- le géocodage complet et la validité des codes commune ;
- l’application des dénominations Sirene et l’absence de personne physique parmi les porteurs ;
- la couverture du référentiel des mesures ;
- la validité du fichier des décisions et l’exhaustivité du registre.

Ces tests contrôlent la cohérence des traitements, non l’exactitude de chaque localisation. L’intégration continue (GitHub Actions, Python 3.10 et 3.12) régénère les données, vérifie par `git diff --exit-code` que les fichiers versionnés sont à jour, puis exécute les tests.

## 10. Usage de l’intelligence artificielle

| Étape | Usage de l’IA |
|---|---|
| Téléchargement, lecture, géocodage, harmonisation des porteurs | Traitements déterministes ; code écrit avec l’IA |
| Localisation des projets | Détection automatique, puis tri et décisions établies avec l’IA (section 5.4) |
| Référentiel des mesures | Établi avec l’appui de l’IA à partir des intitulés officiels |
| Code et documentation | Réalisés avec l’IA (Claude, Claude Code) |

## 11. Reproductibilité et signalement des erreurs

- **Code source** : https://github.com/brunocpu/fonds-vert-paca-carto (licence MIT).
- **Données** : répertoire `data/` du dépôt (extraits régionaux des fichiers sources, référentiels, données produites et registre, versionnés).
- **Caches** : `data/geocode_cache.json` et `data/siret_cache.json`, versionnés pour permettre une exécution hors ligne.
- **Sources et licences** : la page `sources.html`, générée par `generate_sources_page.py`, liste les données, services et bibliothèques utilisés par la carte, avec leur licence.
- **Exécution** : commandes de la section 3.3.
- **Signalements** : tickets GitHub du dépôt. Pour une erreur de localisation, le modèle « erreur de localisation » demande la commune affichée, l’intitulé exact du projet, le porteur, la commune attendue et l’indice qui la justifie ; toute proposition de relocalisation doit citer l’intitulé du projet et le porteur.

## 12. Crédits

- **Données** : ministère de la Transition écologique (Fonds vert), ANCT, Insee, IGN, Etalab ; direction générale des collectivités locales (zonage FRR). Les licences sont indiquées à la section 2.1.
- **Fond de carte** : © les contributeurs d’OpenStreetMap.
- **Code et retraitement** : projet personnel, sous licence MIT.
- **Assistance de l’IA** : Claude (Anthropic), via Claude Code et le connecteur MCP de data.gouv.fr.
