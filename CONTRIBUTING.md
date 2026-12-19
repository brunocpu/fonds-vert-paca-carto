# Contribuer

Cette carte est **non officielle** : elle a été réalisée à titre personnel à partir des données publiques du Fonds vert. Signaler une erreur de localisation ne demande aucune compétence technique.

Les échanges passent par les [tickets GitHub](https://github.com/brunocpu/fonds-vert-paca-carto/issues) du dépôt (un compte GitHub est nécessaire), qui proposent trois modèles : erreur de localisation, anomalie technique et suggestion d’amélioration.

## Signaler une erreur de localisation

Ouvrez un ticket à l’aide du modèle [« Erreur de localisation »](https://github.com/brunocpu/fonds-vert-paca-carto/issues/new?template=erreur-localisation.md) en précisant :

- le **millésime** (2023, 2024 ou 2025) ;
- le **numéro de dossier** : il figure dans la colonne « N° de dossier » de l’export CSV (bouton « Télécharger (CSV) ») et dans `data/registre_localisation.csv`. C’est la clé stable qui permet d’appliquer une décision d’une version des données à l’autre ;
- l’**intitulé exact** du projet et son **porteur**, tels qu’ils apparaissent dans la fenêtre de détail de la commune ;
- la **commune affichée** sur la carte et la **commune attendue**, avec son code Insee si possible ;
- l’**indice** qui fonde la correction : intitulé, résumé, document public. Seules des informations publiques et vérifiables peuvent être prises en compte.

Exemple de signalement bien documenté :

> Millésime 2024, dossier 17074097 : projet « Travaux de restauration du torrent de Réallon à Savines-le-Lac - La Paroisse » (porteur : CC Serre-Ponçon), affiché à Embrun. Il devrait l’être à Savines-le-Lac : d’après son intitulé, l’investissement est réalisé à Savines-le-Lac.

Ce cas figure dans `data/decisions_localisation.csv`.

Les signalements sont examinés au regard des règles de localisation décrites dans [`METHODOLOGIE.md`](METHODOLOGIE.md) (section 5.1).

## Proposer une décision de localisation

Si vous êtes familier de Git, vous pouvez proposer directement la décision en ajoutant une ligne au fichier `data/decisions_localisation.csv`. Ce fichier est lu par `build_map.py` ; chaque ligne doit être justifiée.

| Colonne | Contenu |
|---|---|
| `dossier` | Numéro de dossier ; une seule ligne par dossier |
| `annee` | Millésime : 2023, 2024 ou 2025 |
| `action` | `relocaliser`, `confirmer`, `territorial`, `non_localise` ou `exclure` |
| `code_commune` | Code Insee à 5 chiffres de la commune retenue (obligatoire pour `relocaliser` et `confirmer` ; pour `territorial`, commune où le cercle est placé, la commune de la source par défaut) |
| `commune` | Nom officiel de la commune, identique à celui de `data/geocode_cache.json` |
| `indice` | Nature de l’indice : `titre`, `résumé`, `titre + résumé`, `titre + toponyme`, `résumé + toponyme`, `commune de la source`, `source en ligne`, etc. |
| `justification` | Ce qui fonde la décision : extrait de l’intitulé, commune ou lieu-dit cité, adresse de la page pour une source en ligne |
| `version` | Version de la carte qui introduit la décision (valeurs existantes : `v1.0`, `v1.7`, `v1.8`, `v2.0`) |

Signification des actions :

- `relocaliser` : le projet est placé dans la commune `code_commune`, où il est réalisé ;
- `confirmer` : la commune indiquée par la source est conservée (ou, si la source n’en indique pas, celle retenue dans `data/corrections_2023.json`) ; l’indice précise sur quoi repose ce choix ;
- `territorial` : le projet n’a pas de lieu unique (animation, plan départemental, plusieurs sites) ; il est classé « non localisé » et son cercle est placé sur la commune de la source, ou sur `code_commune` lorsqu’elle est renseignée ;
- `non_localise` : le lieu de réalisation n’est pas établi ; le projet reste où la source le place et il est classé « non localisé » ;
- `exclure` : le projet est rangé en Provence-Alpes-Côte d’Azur dans le fichier source, mais n’a aucun lieu d’investissement dans la région ; il est retiré de la carte et des totaux.

Exemple de ligne existante (les champs contenant une virgule sont placés entre guillemets, selon les règles habituelles du format CSV) :

```csv
17074097,2024,relocaliser,05164,Savines-le-Lac,titre,L’intitulé cite la commune : « Travaux de restauration du torrent de Réallon à Savines-le-Lac - La Paroisse » ; la source indiquait Embrun,v1.7
```

Les tests vérifient que chaque dossier existe dans un fichier source de la région, que l’indice, la justification et la version sont renseignés et, pour les actions `relocaliser` et `confirmer`, que le code commune appartient à l’un des départements 04, 05, 06, 13, 83 ou 84 et que le nom de la commune est conforme au cache de géocodage. Un dossier en double ou une action inconnue interrompt la génération. Les corrections de 2023 (projets sans code commune dans la source) restent consignées dans `data/corrections_2023.json`.

Après modification, régénérez les données puis lancez les tests (voir ci-dessous). Si la commune retenue ne figure pas encore dans `data/geocode_cache.json`, la génération interroge geo.api.gouv.fr (connexion requise) et l’ajoute au cache ; lancez alors `python refresh_geocode_cache.py`, qui date l’entrée (champ `maj`, contrôlé par les tests), puis relancez la génération.

## Signaler une anomalie technique

Ouvrez un ticket à l’aide du modèle [« Anomalie technique »](https://github.com/brunocpu/fonds-vert-paca-carto/issues/new?template=bug.md) en indiquant :

- le navigateur et sa version ;
- les étapes permettant de reproduire l’anomalie ;
- le résultat attendu et le résultat obtenu ;
- le cas échéant, une capture d’écran ou le message affiché dans la console.

## Demander un retrait ou exercer ses droits

Les tickets sont publics : n’y indiquez aucune donnée personnelle. Pour une demande portant sur vos données personnelles, suivez les indications de la page [Données personnelles](https://brunocpu.github.io/fonds-vert-paca-carto/donnees-personnelles.html).

## Proposer une amélioration

Ouvrez un ticket à l’aide du modèle [« Suggestion d’amélioration »](https://github.com/brunocpu/fonds-vert-paca-carto/issues/new?template=suggestion.md) en décrivant le besoin et le bénéfice attendu.

## Proposer une modification du code

1. Créez une copie (*fork*) du dépôt et une branche dédiée (`feat/...`, `fix/...`, `docs/...`).
2. Préparez l’environnement : Python 3.10 ou ultérieur (l’intégration continue teste Python 3.10 et 3.12) et `pip install pytest`. La chaîne de traitement n’utilise que la bibliothèque standard de Python. Node.js est nécessaire pour les tests de `logique.js` ; en son absence, ces tests sont ignorés.
3. Régénérez les données et lancez les tests :

   ```bash
   python build_map.py --year all       # données par millésime et registre de localisation
   python generate_combined_data_js.py  # data.js, lu par index.html
   python generate_sources_page.py      # sources.html, page « Sources et licences »
   python -m pytest tests/ -v           # 63 tests
   ```

   Ouvrez ensuite `index.html` dans un navigateur pour contrôler l’affichage.

   Les scripts suivants ne sont à relancer qu’en cas de besoin, car ils interrogent des services en ligne : `python extraire_sources.py` (lignes de la région, `data/fonds_vert_*_source.csv`), `python fetch_siret_names.py` (noms Sirene des porteurs, `data/siret_cache.json`), `python fetch_communes_paca.py` (référentiel des communes, `data/communes_paca.json`), `python fetch_frr.py` (zonage FRR, `data/frr_paca.json`), `python fetch_departements.py` (contour des départements, `data/departements_paca.geojson`) et `python refresh_geocode_cache.py` (réalignement du cache de géocodage sur geo.api.gouv.fr).
4. Mettez à jour `CHANGELOG.md` pour toute modification visible par l’utilisateur.
5. Ouvrez une demande de fusion (*pull request*) accompagnée d’un message clair, en français.

## Conventions du dépôt

- **Tests** : toute correction ou nouvelle fonctionnalité s’accompagne d’un test de régression (`tests/test_pipeline.py` pour les données, `tests/logique.test.js` pour la logique de la carte). La suite complète doit réussir en local. L’intégration continue (`.github/workflows/tests.yml`, Python 3.10 et 3.12) régénère les données avec `python build_map.py --year all`, `python generate_combined_data_js.py` et `python generate_sources_page.py`, vérifie qu’elles sont identiques à celles du dépôt, puis lance `python -m pytest tests/ -v`, à chaque envoi sur la branche `main` et à chaque demande de fusion qui la vise.
- **Documentation** : elle est mise à jour dans le même commit que la modification qu’elle décrit (`README.md`, `METHODOLOGIE.md`, `CHANGELOG.md` selon le cas).
- **Fichiers générés** : `data.js`, `data/paca_*_map_data.json`, `data/registre_localisation.csv`, `data/geocode_cache.json` et `sources.html` sont versionnés afin de permettre le déploiement statique sur GitHub Pages ; ils doivent être régénérés et intégrés au commit. L’intégration continue les régénère puis vérifie par `git diff --exit-code` qu’ils sont identiques à ceux du dépôt : un fichier généré périmé fait échouer le contrôle. Le contour des départements (`data/departements_paca.geojson`) est produit par `fetch_departements.py`, que l’intégration continue n’exécute pas.
- **Langue** : les messages de commit sont rédigés en français. Les noms de variables métier peuvent également rester en français (`commune`, `demarche`, `beneficiaire`), ce qui est volontaire pour la lisibilité du domaine.
- **Encodage** : UTF-8 sans BOM pour tous les fichiers, à l’exception des CSV exportés par la carte (BOM, pour une ouverture correcte dans Excel en français).

## Limites

Ce dépôt relève d’un projet personnel. Les contributions sont examinées au cas par cas, sans engagement de délai.
