# Journal des modifications

Ce journal retrace les évolutions de la carte **non officielle** des subventions du Fonds vert en Provence-Alpes-Côte d’Azur. Sa présentation s’inspire du format [*Keep a Changelog*](https://keepachangelog.com/fr/1.1.0/) : versions de la plus récente à la plus ancienne.

## v2.0 — 19/12/2026

Version majeure : intégration du millésime 2025, qualification et traçabilité de la localisation de chaque projet, refonte de l’interface.

### Données

- **Millésime 2025** (ressource P380 `b5d38c64`) : 276 projets, 70,4 M€, 165 communes avec un projet localisé.
- **Exclusion** d’un dossier 2025 sans lieu de réalisation en Provence-Alpes-Côte d’Azur.
- **Localisation** : examen des intitulés et des résumés des projets. Le fichier des décisions porte sur 618 dossiers : 65 relocalisations, 258 confirmations, 293 projets sans lieu unique, 1 projet dont le lieu n’est pas établi et 1 exclusion.
- **Référentiel des mesures** refondu à partir des intitulés officiels (le fichier CSV 2025 ne comporte que des libellés abrégés) : étiquettes stables sur les trois millésimes ; nouvelles mesures 2025 (Aide aux maires bâtisseurs, Transition écologique maritime, Aménagements cyclables).
- **Géocodage** : coordonnées, populations et noms des communes mis à jour depuis geo.api.gouv.fr (`refresh_geocode_cache.py`) ; les arrondissements de Marseille sont rattachés à la commune 13055.
- **Référentiel des communes** : `fetch_communes_paca.py` produit `data/communes_paca.json` (946 communes de la région).
- **Compteurs** : 2023 : 584 projets, 156,4 M€ · 2024 : 562 projets, 138,1 M€ · 2025 : 276 projets, 70,4 M€ · cumul 2023–2025 : 1 417 projets (dossiers), 364,9 M€, 489 communes avec un projet localisé (80 % des montants localisés).
- **Contour des départements** : remplacé par celui de l’IGN (ADMIN EXPRESS COG CARTO PE), produit par `fetch_departements.py`.
- **Fichiers sources** : seules les lignes de la région, sans les résumés de projets, sont désormais versionnées (`extraire_sources.py`), les fichiers nationaux n’étant plus recopiés.

### Ajouts

- **Pages** : mentions légales (`mentions-legales.html`), données personnelles (`donnees-personnelles.html`), sources et licences (`sources.html`).
- **Zonage France ruralités revitalisation** (FRR et FRR+, situation au 10 juillet 2025), en remplacement des zones de revitalisation rurale (ZRR).
- **Sélecteur de millésime** 2023 / 2024 / 2025 / 2023–2025, le cumul étant affiché par défaut.
- **Précision de localisation** : chaque projet est classé « localisé » (porteur communal, lieu cité par l’intitulé ou le résumé, lieu établi d’après une source publique en ligne, ou projet placé par la source hors de la commune du siège de son porteur) ou « non localisé » (cercle placé au siège du porteur, ou projet territorial ou multi-sites), avec un motif. Les deux catégories sont distinguées par un cercle plein ou en pointillés, disposent d’un filtre dédié et d’une section propre dans la fenêtre de détail de chaque commune. Sur 2023–2025, 80 % des subventions sont rattachées à une commune de réalisation, établie ou présumée.
- **Traçabilité des décisions** : référentiel `data/decisions_localisation.csv` (actions `relocaliser`, `confirmer`, `territorial`, `non_localise`, `exclure`, avec indice, justification et version) ; registre généré `data/registre_localisation.csv`, qui indique la localisation et le motif de chaque projet.
- **Aide à la lecture** : encadré « Guide de lecture » ; montants par année dans chaque fenêtre de détail ; année de chaque projet en vue cumulée ; projets relocalisés signalés avec la commune indiquée dans le fichier source (nouveau champ `commune_source`).
- **Export CSV** : colonnes « Millésime », « Localisation », « Motif de localisation », « N° de dossier » et « Commune indiquée dans le fichier source (projet relocalisé) » ; mention de source rappelant le caractère non officiel de la carte.
- **Transparence** : rubrique « Sources et méthode » (dates de publication des fichiers, périmètre), motif de localisation affiché en clair.
- **Approche territoriale** : projets de l’intercommunalité présentés dans chaque fenêtre de détail, avec un filtre par porteur ; affichage des communes sans projet localisé ; ventilation par taille de commune ; carte choroplèthe par habitant ; lien vers Aides-territoires.
- **Logique de la carte** isolée dans `logique.js` (fonctions pures), couverte par 11 tests exécutés avec Node.js.
- **Tests** : 63 tests `pytest` (invariants sur les données, référentiels, pages du site) et 11 tests Node.js sur la logique de la carte ; la conservation des totaux est vérifiée pour les trois millésimes. L’intégration continue vérifie que les fichiers générés sont à jour.

### Modifications

- **Refonte de l’interface** :
  - *justesse des indicateurs* : échelle des cercles fixe et légende calculée ; classement des cinq communes les mieux dotées établi sur les projets localisés ; montants par habitant et par an établis sur les projets dont le département est certain ; ajout de la médiane ; projets comptés en dossiers ; mesure la plus dotée déterminée sur les projets localisés ;
  - *affichage mobile et cadrage* : en-tête et bandeau intégrés au flux de la page, sélecteur d’année, fenêtres de détail adaptées et recadrées, cadrage initial sur la région ;
  - *identité visuelle* : couleur d’accent bleu pétrole ; palette par axe du Fonds vert choisie pour faciliter la lecture ; liseré blanc autour des cercles ; masque hors région ;
  - *accessibilité* : liste des communes utilisable au clavier, résultats de recherche présentés sous forme de boutons, attributs `aria-*`, contrastes renforcés, contrôles de la carte traduits, animations réduites.
- **Libellés** : fenêtres de détail aux libellés explicites, intitulés très longs tronqués à l’affichage ; libellés des montants clarifiés (« Subventions engagées », « Subvention médiane par projet », « Subvention engagée : … »).
- **Subventions par habitant** calculées sur la population municipale de l’ensemble des communes du département.
- **Rédaction** : textes de l’interface, note méthodologique, README, guide de contribution et modèles de signalement réécrits ; échelle des cercles rendue strictement proportionnelle à la surface (taille minimale pour les plus petits montants).
- **Filtre des mesures** limité aux mesures présentes dans le millésime affiché ; mesure « Appui en ingénierie » renommée « Appui à l’ingénierie des collectivités » et présentée comme mesure transversale.
- **Bandeau** : mention « Site non officiel » suivie de la liste des sources (Fonds vert, ANCT, zonage FRR, Insee, répertoire Sirene).
- **Sobriété de l’interface** : textes d’aide retirés de l’affichage (disponibles derrière les boutons ⓘ, dans « Sources et méthode » et pour les lecteurs d’écran), guide de lecture condensé et replié par défaut, répartition par taille de commune repliable, fenêtres de détail allégées.

## Versions antérieures

Versions 1.0 à 1.9.2, de mars à septembre 2026 : millésimes 2023 et 2024.
