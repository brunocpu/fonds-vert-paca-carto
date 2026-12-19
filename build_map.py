"""
Script unifié de construction des données de la carte du Fonds vert en Provence-Alpes-Côte d’Azur.
Supporte les millésimes 2023, 2024 et 2025 avec un pipeline unique.

Usage:
    python build_map.py --year 2025
    python build_map.py --year all      # tous les millésimes

Données sources : extraits régionaux des fichiers de data.gouv.fr (extraire_sources.py).
"""

import argparse
import csv
import json
import sys
import time
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent  # chemins indépendants du répertoire courant

# ============================================================
# CONFIGURATION PAR MILLÉSIME
# ============================================================
YEARS_CONFIG = {
    2023: {
        'csv_url': 'https://static.data.gouv.fr/resources/fonds-vert-liste-des-projets-subventionnes-en-2023/20240731-110636/fonds-vert-2023-export.csv',
        'csv_path': ROOT / 'data/fonds_vert_2023_source.csv',
        'output_json': ROOT / 'data/paca_2023_map_data.json',
        'publication': '2024-07-31',  # date de publication de la ressource sur data.gouv.fr
        'col_demarche': 'nom_demarche_ds',
        'col_beneficiaire': 'nom_beneficiaire_principal',
        'col_siren': 'siren',
        'siret_mode': False,
    },
    2024: {
        'csv_url': 'https://static.data.gouv.fr/resources/fonds-vert-liste-des-projets-subventionnes/20250731-095516/fonds-vert-2024-export.csv',
        'csv_path': ROOT / 'data/fonds_vert_2024_source.csv',
        'output_json': ROOT / 'data/paca_2024_map_data.json',
        'publication': '2025-07-31',  # date de publication de la ressource sur data.gouv.fr
        'col_demarche': 'demarche',
        'col_beneficiaire': 'raison_sociale_beneficiaire',
        'col_siren': 'siret_beneficiaire',
        'siret_mode': True,
    },
    2025: {
        # Ressource P380 b5d38c64-3ab9-4d88-acc3-d0a5fd651132 (la ressource P113 séparée n'est pas intégrée)
        'csv_url': 'https://static.data.gouv.fr/resources/fonds-vert-liste-des-projets-subventionnes/20260622-085623/fonds-vert-2025-export.csv',
        'csv_path': ROOT / 'data/fonds_vert_2025_source.csv',
        'output_json': ROOT / 'data/paca_2025_map_data.json',
        'publication': '2026-06-22',  # date de publication de la ressource sur data.gouv.fr
        'col_demarche': 'demarche',
        'col_beneficiaire': 'raison_sociale_beneficiaire',
        'col_siren': 'siret_beneficiaire',
        'siret_mode': True,
    },
}

# Colonnes communes (identiques 2023/2024/2025)
COL_REGION = 'nom_region'
COL_DEPT = 'code_departement'
COL_DEPT_NOM = 'nom_departement'
COL_COMMUNE = 'code_commune'
COL_COMMUNE_NOM = 'nom_commune'
COL_PROJET = 'nom_du_projet'
COL_MONTANT = 'montant_engage'
COL_DOSSIER = 'numero_dossier_ds'

COLONNES_COMMUNES = [COL_REGION, COL_DEPT, COL_DEPT_NOM, COL_COMMUNE, COL_COMMUNE_NOM, COL_PROJET, COL_MONTANT, COL_DOSSIER]

PACA_DEPTS = {'04', '05', '06', '13', '83', '84'}
REGION_PACA = "Provence-Alpes-Côte d'Azur"

# ============================================================
# RÉFÉRENTIEL DES DÉCISIONS DE LOCALISATION (data/decisions_localisation.csv)
# ============================================================
# Référence unique des décisions individuelles de localisation, clé = n° de dossier (stable entre versions CSV) :
#   relocaliser : placer le projet sur code_commune (lieu de réalisation du projet identifié)
#   confirmer   : la commune indiquée par la source est conservée (l'indice précise sur quoi repose ce choix)
#   territorial : projet sans lieu unique (animation, plan départemental, multi-sites) : classé « non
#                 localisé », son cercle étant placé sur code_commune, choisie au cas par cas (par défaut,
#                 la commune de la source)
#   non_localise: lieu de réalisation non établi : laissé où la source le place, « non localisé »
#   exclure     : rangé PACA dans le CSV mais non localisable en PACA (retiré de la carte et des totaux)
# Chaque ligne porte l'indice (titre, résumé, toponyme, règle), la justification
# et la version. La construction produit en retour data/registre_localisation.csv (une ligne par ligne PACA des fichiers sources).
DECISIONS_FILE = ROOT / 'data/decisions_localisation.csv'
REGISTRE_FILE = ROOT / 'data/registre_localisation.csv'


def load_decisions(path=DECISIONS_FILE):
    with open(path, encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    decisions = {}
    for r in rows:
        d = r['dossier'].strip()
        if d in decisions:
            raise ValueError(f"{path} : dossier {d} en double")
        if r['action'] not in ('relocaliser', 'confirmer', 'territorial', 'non_localise', 'exclure'):
            raise ValueError(f"{path} : action inconnue {r['action']!r} (dossier {d})")
        decisions[d] = r
    return decisions


DECISIONS = load_decisions()
DOSSIER_CORRECTIONS = {d: r['code_commune'] for d, r in DECISIONS.items() if r['action'] == 'relocaliser'}
DOSSIER_LIEU_CONFIRME = {d for d, r in DECISIONS.items() if r['action'] == 'confirmer'}
DOSSIER_TERRITORIAL = {d for d, r in DECISIONS.items() if r['action'] == 'territorial'}
DOSSIER_NON_LOCALISE = {d for d, r in DECISIONS.items() if r['action'] == 'non_localise'}
# Projets multi-sites : commune où placer le cercle (le projet reste « non localisé »)
DOSSIER_ANCRAGE = {d: r['code_commune'] for d, r in DECISIONS.items() if r['action'] == 'territorial' and r['code_commune']}
DOSSIER_EXCLUSIONS = {d: r['justification'] for d, r in DECISIONS.items() if r['action'] == 'exclure'}

# Motifs de localisation (champ 'motif' des projets et colonne du registre)
MOTIFS = {
    'territorial': "Projet à vocation territoriale ou réparti sur plusieurs sites",
    'relocalise': "Lieu de réalisation déduit de l’intitulé ou du résumé du projet",
    'source_en_ligne': "Lieu de réalisation établi d’après une source publique en ligne",
    'confirme': "Commune citée ou désignée par l’intitulé ou le résumé du projet",
    'porteur_commune': "Projet porté par la commune",
    'hors_siege': "Projet rattaché par la source à une commune distincte de celle du siège du porteur",
    'siege': "Lieu de réalisation non établi ; projet rattaché à la commune du siège du porteur",
    'non_etabli': "Lieu de réalisation non établi ; projet rattaché à la commune indiquée par la source",
    'siege_2023': "Commune non renseignée dans la source 2023 ; projet rattaché à la commune du siège du porteur",
    'prefecture': "Commune non renseignée dans la source 2023 ; projet rattaché par défaut au chef-lieu du département",
}
# Décisions dont l'indice n'est ni l'intitulé ni le résumé : le motif affiché doit dire sur quoi repose le lieu
MOTIF_PAR_INDICE = {'source en ligne': 'source_en_ligne', 'commune de la source': 'hors_siege',
                    'règle porteur communal': 'porteur_commune', 'bénéficiaire (SIREN)': 'porteur_commune'}
MOTIFS_COMMUNE = {'relocalise', 'source_en_ligne', 'confirme', 'porteur_commune', 'hors_siege'}
REGISTRE_COLS = ['annee', 'dossier', 'projet', 'montant', 'porteur', 'siren', 'commune_siege_porteur',
                 'code_commune_source', 'commune_source', 'code_commune_carte', 'precision', 'motif',
                 'decision', 'indice', 'justification', 'version']

MARSEILLE = '13055'
NATURE_COMMUNE = '7210'  # catégorie juridique Insee « Commune et commune nouvelle »
# Porteurs dont le territoire est un département : « Département » (7220) et « Service départemental
# d'incendie et de secours » (7372)
NATURES_DEPARTEMENTALES = {'7220', '7372'}

# Périmètre des intercommunalités (départements couverts, communes hors région comprises) : fetch_communes_paca.py
EPCIS = json.loads((ROOT / 'data/communes_paca.json').read_text(encoding='utf-8')).get('epcis', {})


def departement_certain(siren, nature, siege):
    """Département de réalisation d'un projet non localisé, lorsqu'il est certain : porteur départemental,
    ou intercommunalité dont toutes les communes relèvent d'un même département. None sinon (syndicat,
    région, État, entreprise, intercommunalité à cheval sur plusieurs départements…)."""
    if siren in EPCIS:
        depts = EPCIS[siren]['depts']
        return depts[0] if len(depts) == 1 else None
    if nature in NATURES_DEPARTEMENTALES and siege:
        return siege[:2]
    return None


def norm_commune(code):
    """Arrondissements municipaux de Marseille (13201-13216) → 13055."""
    if code.startswith('132') and code.isdigit() and 13201 <= int(code) <= 13216:
        return MARSEILLE
    return code

# Lignes 2023 sans commune dans le fichier source : commune d'après l'intitulé, le siège du porteur ou le chef-lieu
DOSSIER_CORRECTIONS_2023_FILE = ROOT / 'data/corrections_2023.json'

# ============================================================
# RÉFÉRENTIEL DES MESURES (établi 2026-09-27, cf. METHODOLOGIE.md §Référentiel des mesures)
# ============================================================
# Libellé source du CSV (norm() appliqué) → étiquette affichée sur la carte.
# Étiquettes fondées sur les intitulés officiels (CSV 2023/2024 = intitulés des démarches ;
# 2025 = Bilan Fonds vert 2025, le CSV 2025 ne portant que des libellés abrégés).
M_RENOV = "Rénovation énergétique des bâtiments publics"
M_FRICHE = "Recyclage foncier"
M_RENAT = "Renaturation des villes et villages"
M_INOND = "Prévention des inondations"
M_INCEND = "Prévention des incendies de forêt et de végétation"
M_MONTAGNE = "Prévention des risques émergents en montagne"
M_TRAIT = "Recul du trait de côte"
M_ZFE = "Zones à faibles émissions (ZFE)"
M_COVOIT = "Covoiturage"
M_MOBRUR = "Mobilités durables en zones rurales"
M_INDUS = "Territoires d'industrie"
M_INGE = "Appui à l'ingénierie des collectivités"
M_ECLAIR = "Rénovation des parcs de luminaires d'éclairage public"
M_BIODECH = "Tri et valorisation des biodéchets"
M_BIODIV = "Biodiversité"
M_MAIRES = "Aide aux maires bâtisseurs"
M_MER = "Transition écologique maritime"
M_CYCLA = "Aménagements cyclables"
M_PCAET = "Soutien aux PCAET"

DEMARCHE_SHORT = {
    # 2023 et 2024 (intitulés officiels des démarches)
    "Rénovation énergétique des bâtiments publics locaux": M_RENOV,
    "Recyclage foncier": M_FRICHE,
    "Renaturation des villes et des villages": M_RENAT,
    "Rénovation des parcs de luminaires d'éclairage public": M_ECLAIR,
    "Développement du covoiturage": M_COVOIT,
    "Ingénierie": M_INGE,  # aussi libellé 2025 (intitulé officiel 2025 : Appui en ingénierie)
    "Appui aux collectivités de montagne soumises à des risques émergents": M_MONTAGNE,
    "Renforcement des aides apportées par les PAPI et appui financier aux gestionnaires d'ouvrages dans le cadre de la GEMAPI": M_INOND,
    "Renforcement des aides apportées par les PAPI et appui financier aux collectivités, gestionnaires de digues, dans le cadre de la compétence GEMAPI": M_INOND,
    "Accompagnement du déploiement des zones à faibles émissions mobilité (ZFE)": M_ZFE,
    "Prévention des risques d'incendies de forêt et de végétation": M_INCEND,
    "Soutien aux projets des Territoires d'industrie": M_INDUS,
    "Territoires d'Industrie en transition écologique": M_INDUS,
    "Tri à la source et valorisation des biodéchets": M_BIODECH,
    "Soutien au tri à la source et à la valorisation des biodéchets": M_BIODECH,
    "Soutien aux autorités organisatrices de mobilités des territoires ruraux": M_MOBRUR,
    "Développement des mobilités durables en zones rurales": M_MOBRUR,
    "Accompagnement pour l'adaptation des territoires littoraux au recul du trait de côte": M_TRAIT,
    "Accompagnement de la stratégie nationale biodiversité 2030": M_BIODIV,
    # 2025 (libellés abrégés du CSV ; intitulé officiel du Bilan 2025 en commentaire)
    "Rénovation bâtiment": M_RENOV,            # Rénovation énergétique des bâtiments publics locaux
    "Friche – recyclage foncier": M_FRICHE,    # Recyclage foncier
    "Renaturation": M_RENAT,                   # Renaturation des villes et des villages
    "Inondations": M_INOND,                    # Prévention des inondations
    "Incendies": M_INCEND,                     # Prévention des risques d'incendies de forêt et de végétation
    "Montagne": M_MONTAGNE,                    # Adaptation aux risques émergents en montagne
    "Trait de côte": M_TRAIT,                  # Accompagnement pour l'adaptation des territoires littoraux au recul du trait de côte
    "ZFE": M_ZFE,                              # Accompagnement du déploiement des zones à faibles émissions
    "Covoiturage": M_COVOIT,                   # Développement du covoiturage
    "Mobilité Rurales": M_MOBRUR,              # Mobilités durables en zones rurales
    "Territoire Industrie": M_INDUS,           # Territoires d'industrie en transition écologique
    "Biodéchets": M_BIODECH,                   # Renforcement du tri à la source et à la valorisation des biodéchets
    "SN Biodiversité": M_BIODIV,               # (P113 hors carte ; 3 dossiers hors PACA dans le fichier P380)
    "Maires batisseurs": M_MAIRES,             # Aide aux maires bâtisseurs (nouvelle)
    "Mer et Littoral": M_MER,                  # Soutien à la planification et à la transition écologiques des espaces maritimes et littoraux (nouvelle)
    "Aménagements cyclables": M_CYCLA,         # Aménagements cyclables (nouvelle)
    "PCAET": M_PCAET,                          # Soutien aux PCAET (enveloppe de financement, aucun projet PACA)
}

DEPT_NAMES = {
    "04": "Alpes-de-Haute-Provence", "05": "Hautes-Alpes",
    "06": "Alpes-Maritimes", "13": "Bouches-du-Rhône",
    "83": "Var", "84": "Vaucluse",
}


# ============================================================
# UTILITAIRES
# ============================================================
def norm(s):
    """Remplace les apostrophes typographiques par des apostrophes droites."""
    return s.replace('\u2019', "'").replace('\u2018', "'") if s else ''


def clean(s):
    """Remplace sauts de ligne et tabulations par des espaces, supprime retours chariot et espaces de bord."""
    return s.replace('\n', ' ').replace('\r', '').replace('\t', ' ').strip() if s else ''


def write_atomic(path, text):
    """Écrit un fichier texte d'un seul tenant (fichier temporaire puis renommage), fins de ligne LF."""
    tmp = path.with_suffix(path.suffix + '.tmp')
    with open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    tmp.replace(path)


def parse_montant(raw, dossier=''):
    """Montant du fichier source (« 12 345,67 » ou « 12345.67 ») ; erreur explicite si illisible."""
    m = (raw or '0').replace('\xa0', '').replace(' ', '').replace(',', '.')
    try:
        return float(m) if m else 0.0
    except ValueError:
        raise ValueError(f"Montant illisible {raw!r} (dossier {dossier})") from None


def check_columns(path, required):
    """Arrête la construction si une colonne attendue manque (en-tête renommé dans une nouvelle publication) :
    sans ce contrôle, toutes les lignes seraient écartées sans erreur."""
    with open(path, encoding='utf-8') as f:
        header = next(csv.reader(f))
    missing = [c for c in required if c not in header]
    if missing:
        raise ValueError(f"{path.name} : colonne(s) absente(s) {missing} ; en-tête lu : {header}")


def fmt_montant(n):
    if n >= 1e6:
        return f"{n/1e6:.1f} M€"
    if n >= 1e3:
        return f"{n/1e3:.0f} k€"
    return f"{n:.0f} €"


def check_csv(url, path):
    if path.exists():
        print(f"  CSV présent : {path}")
        return
    raise FileNotFoundError(f"{path} absent : lancer « python extraire_sources.py » (extrait régional de {url})")


def geocode_commune(code):
    """Géocode une commune via geo.api.gouv.fr. Retourne (lat, lng, pop, nom) ou None."""
    try:
        url = f"https://geo.api.gouv.fr/communes?code={code}&fields=nom,centre,population&limit=1"
        req = urllib.request.Request(url, headers={'User-Agent': 'FondsVert-PACA/2.0'})
        resp = urllib.request.urlopen(req, timeout=5)
        results = json.loads(resp.read())
        if results and 'centre' in results[0] and results[0]['centre']:
            c = results[0]['centre']['coordinates']
            return (c[1], c[0], results[0].get('population'), results[0].get('nom'))
    except Exception as e:  # signalé : l'appelant arrête la construction si la commune reste sans coordonnées
        print(f"  ⚠ géocodage impossible pour {code} : {e}", file=sys.stderr)
    return None


# ============================================================
# PIPELINE PRINCIPAL
# ============================================================
def build_year(year):
    cfg = YEARS_CONFIG[year]
    print(f"\n{'='*60}")
    print(f"  FONDS VERT {year} — BUILD PACA")
    print(f"{'='*60}")

    # 1. Vérifier la présence du CSV et son en-tête
    check_csv(cfg['csv_url'], cfg['csv_path'])
    check_columns(cfg['csv_path'], COLONNES_COMMUNES + [cfg['col_demarche'], cfg['col_beneficiaire'], cfg['col_siren']])

    # 2. Charger corrections spécifiques
    corrections = dict(DOSSIER_ANCRAGE)
    corrections.update(DOSSIER_CORRECTIONS)
    corrections_titre = set(DOSSIER_CORRECTIONS)  # lieu de réalisation identifié (indice : voir MOTIF_PAR_INDICE)
    corrections_prefecture = set()                # 2023, méthode 'chef-lieu' : commune inconnue
    corr_2023_src = {}                             # dossier → justification (corrections_2023.json)
    registre = []                                  # lignes du registre de localisation
    if year == 2023 and DOSSIER_CORRECTIONS_2023_FILE.exists():
        with open(DOSSIER_CORRECTIONS_2023_FILE, 'r', encoding='utf-8') as f:
            corr_2023 = json.load(f)
            for dossier, info in corr_2023.items():
                corrections[dossier] = info['code_commune']
                # Siège du porteur ou chef-lieu : le lieu de réalisation reste inconnu
                methode = info['methode']
                if methode == 'intitule':
                    corrections_titre.add(dossier)
                else:
                    corrections_titre.discard(dossier)
                if methode == 'chef-lieu':
                    corrections_prefecture.add(dossier)
                corr_2023_src[dossier] = info['justification']
        print(f"  Corrections 2023 chargées : {len(corr_2023)} dossiers")

    # 3. Parser CSV
    communes = defaultdict(lambda: {
        'count': 0, 'montant': 0, 'commune': '', 'dept': '',
        'code_dept': '', 'demarches': defaultdict(float), 'projets': []
    })
    stats = {'paca': 0, 'corrected': 0, 'skipped': 0, 'excluded': 0, 'arrondissements': 0}

    col_dem = cfg['col_demarche']
    col_benef = cfg['col_beneficiaire']
    col_siren = cfg['col_siren']
    siret_mode = cfg['siret_mode']

    # Charger le cache Sirene (dénominations officielles)
    siret_cache_path = ROOT / 'data/siret_cache.json'
    siret_cache = {}
    if siret_cache_path.exists():
        with open(siret_cache_path, 'r', encoding='utf-8') as f_sc:
            siret_cache = json.load(f_sc)
        print(f"  Cache Sirene : {len(siret_cache)} entrées")

    # Noms de communes du cache géocodage (pour afficher la commune source d'un projet relocalisé)
    geo_cache_path = ROOT / 'data/geocode_cache.json'
    noms_cache = {}
    if geo_cache_path.exists():
        with open(geo_cache_path, 'r', encoding='utf-8') as f_gc:
            noms_cache = {k: v['nom'] for k, v in json.load(f_gc).items() if v.get('nom')}

    # Dossiers ventilés avec une ligne sans commune (ex. 2023 : 11501927 = ligne NULL + ligne
    # Taradeau) : la correction vise la ligne NULL et ne doit pas déplacer la ligne déjà localisée.
    with open(cfg['csv_path'], 'r', encoding='utf-8') as f:
        dossiers_avec_ligne_null = {
            r.get(COL_DOSSIER, '').strip() for r in csv.DictReader(f)
            if r.get(COL_REGION, '').strip() == REGION_PACA and r.get(COL_COMMUNE, '').strip() in ('', 'NULL', 'nan')}

    with open(cfg['csv_path'], 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get(COL_REGION, '').strip() != REGION_PACA:
                continue
            stats['paca'] += 1

            code = row.get(COL_COMMUNE, '').strip()
            code_source = code
            dossier = row.get(COL_DOSSIER, '').strip()
            dept = row.get(COL_DEPT, '').strip()

            if dossier in DOSSIER_EXCLUSIONS:
                stats['excluded'] += 1
                print(f"  Exclu {dossier} : {DOSSIER_EXCLUSIONS[dossier]}")
                dec = DECISIONS[dossier]
                registre.append({
                    'annee': year, 'dossier': dossier, 'projet': clean(row.get(COL_PROJET, ''))[:200],
                    'montant': (row.get(COL_MONTANT) or '').strip(), 'porteur': clean(row.get(col_benef, '')),
                    'siren': (row.get(col_siren, '') or '').strip()[:9], 'commune_siege_porteur': '',
                    'code_commune_source': code, 'commune_source': clean(row.get(COL_COMMUNE_NOM, '')),
                    'code_commune_carte': '', 'precision': 'exclu', 'motif': 'Exclu de la carte et des totaux',
                    'decision': 'exclure', 'indice': dec['indice'], 'justification': dec['justification'],
                    'version': dec['version'],
                })
                continue

            # Appliquer corrections par dossier
            corrected = False
            ligne_localisee_d_un_dossier_ventile = (dossier in dossiers_avec_ligne_null and code not in ('', 'NULL', 'nan'))
            if dossier in corrections and not ligne_localisee_d_un_dossier_ventile:
                code = corrections[dossier]
                stats['corrected'] += 1
                corrected = True
            elif code in ('', 'NULL', 'nan'):
                stats['skipped'] += 1
                continue
            elif code[:2] not in PACA_DEPTS:
                stats['skipped'] += 1
                continue

            # Arrondissements municipaux de Marseille (13201-13216) → commune de Marseille
            if norm_commune(code) != code:
                code = MARSEILLE
                stats['arrondissements'] += 1

            # Le département suit la commune retenue, qui peut différer de celle du fichier source
            dept = code[:2]

            montant = parse_montant(row.get(COL_MONTANT), dossier)

            # Démarche
            dem_raw = norm(row.get(col_dem, '') or '')
            dem_short = DEMARCHE_SHORT.get(dem_raw)
            if dem_short is None:  # mesure absente du référentiel : signalée (et détectée par les tests)
                dem_short = dem_raw[:30] if dem_raw else 'Autre'
                print(f"  ⚠ mesure absente du référentiel : {dem_raw!r} (dossier {dossier})", file=sys.stderr)

            # Agréger
            nom_commune = clean(row.get(COL_COMMUNE_NOM, '')).title()
            communes[code]['count'] += 1
            communes[code]['montant'] += montant
            communes[code]['demarches'][dem_short] += montant
            # Le nom du fichier source ne vaut que si sa commune est conservée
            if not communes[code]['commune'] and not corrected:
                if nom_commune and nom_commune.lower() != 'null':
                    communes[code]['commune'] = nom_commune
            communes[code]['dept'] = DEPT_NAMES.get(dept, dept)
            communes[code]['code_dept'] = dept
            # Résolution du bénéficiaire : dénomination Sirene si disponible, sinon libellé du CSV
            siren_raw = (row.get(col_siren, '') or '').strip()
            siren = siren_raw[:9] if (siret_mode and len(siren_raw) >= 9) else siren_raw
            if siren and not siren.isdigit():
                siren = ''
            elif siren and len(siren) < 9:
                siren = siren.zfill(9)  # zéros de tête perdus dans la source (ex. 6650089 → 006650089)
            benef_csv = clean(row.get(col_benef, ''))
            benef_canonical = benef_csv
            # Une personne physique (catégorie juridique 1xxx) n'est pas publiée : le libellé du fichier est
            # conservé et le SIREN ignoré.
            # Ces SIREN ne figurent pas dans le cache : un SIREN absent du cache n'est donc jamais publié.
            if siren and (siren not in siret_cache or str(siret_cache[siren].get('nature') or '').startswith('1')):
                print(f"  ⚠ SIREN non publié (absent du cache Sirene ou personne physique) : dossier {dossier}", file=sys.stderr)
                siren = ''
            if siren and siren in siret_cache:
                nom_off = siret_cache[siren].get('nom') or ''
                if nom_off:
                    benef_canonical = nom_off

            projet = {
                'nom': clean(row.get(COL_PROJET, '')),
                'montant': montant,
                'demarche_short': dem_short,
                'beneficiaire': benef_canonical,
                'siren': siren,
                'dossier': dossier,  # n° de dossier Démarches (clé stable, traçabilité)
            }
            # Relocalisation : garder la commune du CSV pour l'afficher (transparence)
            # Nom canonique API si la commune source est en cache (2023 : CSV en majuscules sans accents)
            nom_source = noms_cache.get(code_source) or clean(row.get(COL_COMMUNE_NOM, ''))
            if corrected and code_source != code and code_source not in ('', 'NULL', 'nan') \
                    and nom_source and nom_source.lower() != 'null':
                projet['commune_source'] = nom_source
            # Précision de localisation : 'commune' = lieu de réalisation du projet identifié ; 'siege' = localisation
            # non précise (siège d'un porteur supra-communal ou d'une société, ou projet territorial).
            porteur = siret_cache.get(siren, {})
            nature = str(porteur.get('nature') or '')
            siege = norm_commune(porteur.get('commune_siege') or '')
            if dossier in DOSSIER_TERRITORIAL:
                motif = 'territorial'
            elif dossier in DOSSIER_NON_LOCALISE:
                motif = 'siege' if siege == code else 'non_etabli'
            elif corrected and dossier in corrections_titre:
                motif = MOTIF_PAR_INDICE.get(DECISIONS.get(dossier, {}).get('indice'), 'relocalise')
            elif corrected and dossier in corrections_prefecture:
                motif = 'prefecture'
            elif dossier in DOSSIER_LIEU_CONFIRME:
                motif = MOTIF_PAR_INDICE.get(DECISIONS[dossier]['indice'], 'confirme')
            elif nature == NATURE_COMMUNE and (not siege or siege == code):
                motif = 'porteur_commune'  # une commune placée ailleurs que chez elle relève des autres règles
            elif corrected:
                motif = 'siege_2023'  # corrections_2023.json, méthode 'porteur'
            elif siege and siege != code:
                motif = 'hors_siege'
            else:
                motif = 'siege'
            projet['loc'] = 'commune' if motif in MOTIFS_COMMUNE else 'siege'
            projet['motif'] = motif
            # Projet non localisé dont le département de réalisation est néanmoins certain (euros par habitant)
            if projet['loc'] == 'siege' and departement_certain(siren, nature, siege) == dept:
                projet['dept_certain'] = True
            stats['loc_' + projet['loc']] = stats.get('loc_' + projet['loc'], 0) + 1
            communes[code]['projets'].append(projet)
            dec = DECISIONS.get(dossier, {})
            registre.append({
                'annee': year, 'dossier': dossier, 'projet': projet['nom'][:200], 'montant': f"{montant:.2f}",
                'porteur': benef_canonical, 'siren': siren,
                'commune_siege_porteur': porteur.get('commune_siege') or '',
                'code_commune_source': code_source,
                'commune_source': nom_source if code_source not in ('', 'NULL', 'nan') else '',
                'code_commune_carte': code, 'precision': projet['loc'], 'motif': MOTIFS[motif],
                'decision': ((dec.get('action', '') or ('correction 2023' if dossier in corr_2023_src else ''))
                             if corrected or dossier not in corrections
                             else "aucune (ligne déjà localisée d'un dossier ventilé)"),
                'indice': dec.get('indice', ''),
                'justification': dec.get('justification', '') or (corr_2023_src.get(dossier, '') if corrected else ''),
                'version': dec.get('version', ''),
            })

    print(f"\n  Statistiques de lecture :")
    print(f"    Lignes PACA : {stats['paca']}")
    print(f"    Corrigées   : {stats['corrected']}")
    print(f"    Ignorées    : {stats['skipped']}")
    print(f"    Exclues     : {stats['excluded']}")
    print(f"    Arrondissements → Marseille : {stats['arrondissements']}")
    print(f"    Localisation : {stats.get('loc_commune', 0)} dans la commune, {stats.get('loc_siege', 0)} non localisés")
    print(f"    Communes    : {len(communes)}")

    # 4. Géocodage
    print(f"\n  Géocodage ({len(communes)} communes)...")
    cache_path = ROOT / 'data/geocode_cache.json'
    geo_cache = {}
    if cache_path.exists():
        with open(cache_path, 'r', encoding='utf-8') as f:
            geo_cache = json.load(f)

    # Enrichir le cache avec les noms manquants (tout le cache, et non seulement le millésime traité)
    codes_need_name = [code for code, v in geo_cache.items() if 'nom' not in v]
    if codes_need_name:
        print(f"  Enrichissement des noms du cache ({len(codes_need_name)} entrées)...")
        for code in codes_need_name:
            result = geocode_commune(code)
            if result and result[3]:
                geo_cache[code]['nom'] = result[3]
            time.sleep(0.05)
        write_atomic(cache_path, json.dumps(geo_cache, ensure_ascii=False))
        print(f"    Fait.")

    data = []
    geo_ok, geo_cached, geo_fail, echecs_geo = 0, 0, 0, []
    for code in sorted(communes.keys(), key=lambda c: -communes[c]['montant']):
        c = communes[code]
        # Nom : priorité au cache API (canonique), sinon CSV (le fallback final est appliqué après géocodage)
        nom_final = geo_cache.get(code, {}).get('nom') or c['commune'] or ''
        entry = {
            'code': code,
            'commune': nom_final,
            'code_dept': c['code_dept'],
            'dept': c['dept'],
            'montant': round(c['montant'], 2),
            'count': c['count'],
            'demarche_short': max(c['demarches'], key=c['demarches'].get) if c['demarches'] else '',
            'projets': sorted(c['projets'], key=lambda p: -p['montant']),
        }

        if code in geo_cache:
            entry['lat'] = geo_cache[code]['lat']
            entry['lng'] = geo_cache[code]['lng']
            entry['population'] = geo_cache[code].get('population')
            # Résoudre nom depuis cache si manquant ou "Null"
            if (not entry['commune'] or entry['commune'].lower() == 'null') and 'nom' in geo_cache[code]:
                entry['commune'] = geo_cache[code]['nom']
            geo_cached += 1
        else:
            result = geocode_commune(code)
            if result:
                lat, lng, pop, nom = result
                entry['lat'] = lat
                entry['lng'] = lng
                entry['population'] = pop
                geo_cache[code] = {'lat': lat, 'lng': lng, 'population': pop, 'nom': nom}
                # Résoudre nom depuis API si manquant
                if (not entry['commune'] or entry['commune'].lower() == 'null') and nom:
                    entry['commune'] = nom
                geo_ok += 1
            else:
                geo_fail += 1
                echecs_geo.append(code)
            time.sleep(0.05)

        # Filet de sécurité : nom non vide
        if not entry['commune']:
            entry['commune'] = code
        data.append(entry)

    # Sauvegarder cache
    write_atomic(cache_path, json.dumps(geo_cache, ensure_ascii=False))
    if echecs_geo:  # une commune sans coordonnées ne peut figurer sur la carte : arrêt explicite
        raise RuntimeError(f"Communes non géocodées : {echecs_geo} (geo.api.gouv.fr indisponible ou code erroné)")

    total_geo = sum(1 for d in data if 'lat' in d)
    print(f"    Cache  : {geo_cached}")
    print(f"    API    : {geo_ok}")
    print(f"    Échecs : {geo_fail}")
    print(f"    Total  : {total_geo}/{len(data)} ({total_geo/len(data)*100:.1f}%)")

    # 5. Sauvegarder JSON
    write_atomic(cfg['output_json'], json.dumps(data, ensure_ascii=False, indent=2))
    print(f"\n  JSON : {cfg['output_json']}")

    # 6. Stats finales
    tm = sum(d['montant'] for d in data)
    tp = sum(d['count'] for d in data)
    print(f"\n  === RÉSULTAT {year} ===")
    print(f"  Communes : {len(data)}")
    print(f"  Projets  : {tp}")
    print(f"  Montant  : {fmt_montant(tm)}")

    return data, registre


def write_registre(registres):
    """Écrit data/registre_localisation.csv ; les millésimes non reconstruits sont conservés."""
    rows = []
    if REGISTRE_FILE.exists():
        with open(REGISTRE_FILE, encoding='utf-8') as f:
            rows = [r for r in csv.DictReader(f) if int(r['annee']) not in registres]
    for year_rows in registres.values():
        rows.extend(year_rows)
    rows.sort(key=lambda r: (int(r['annee']), r['dossier']))
    tmp = REGISTRE_FILE.with_suffix('.csv.tmp')
    with open(tmp, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=REGISTRE_COLS, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    tmp.replace(REGISTRE_FILE)
    print(f"\n  Registre de localisation : {REGISTRE_FILE} ({len(rows)} lignes)")


# ============================================================
# MAIN
# ============================================================
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')  # console Windows ou sortie redirigée
    parser = argparse.ArgumentParser(description='Construit les données de la carte du Fonds vert en PACA')
    parser.add_argument('--year', choices=[str(y) for y in YEARS_CONFIG] + ['all'], default='all',
                        help="millésime, ou 'all' pour tous")
    args = parser.parse_args()

    years = list(YEARS_CONFIG) if args.year == 'all' else [int(args.year)]
    registres = {}
    for y in years:
        _, registres[y] = build_year(y)
    write_registre(registres)
