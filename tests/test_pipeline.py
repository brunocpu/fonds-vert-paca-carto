"""Tests d'invariants sur les données produites par le pipeline.

Ces tests vérifient que :
- les corrections de localisation (DOSSIER_CORRECTIONS, corrections_2023.json)
  sont effectivement appliquées dans les JSON de sortie ;
- les totaux de subventions ne dérivent pas entre le CSV brut et l'agrégat
  par commune ;
- toutes les communes sont géocodées et nommées ;
- l'harmonisation SIRENE produit bien le nom officiel et non le libellé brut ;
- deux projets intercommunaux restent à la commune du porteur ;
- les dossiers exclus (DOSSIER_EXCLUSIONS) sont bien absents ;
- chaque libellé de mesure des CSV est couvert par le référentiel (DEMARCHE_SHORT)
  et chaque étiquette a une couleur dans index.html.

Prérequis : `python build_map.py --year all` exécuté au préalable.
"""

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
DATA = ROOT / 'data'

# Import DOSSIER_CORRECTIONS depuis build_map.py
sys.path.insert(0, str(ROOT))
from build_map import (DOSSIER_CORRECTIONS, DOSSIER_EXCLUSIONS, DEMARCHE_SHORT, YEARS_CONFIG,
                       REGION_PACA, COL_REGION, COL_DOSSIER, norm)

# Chargement unique des données
DATA_2023 = json.loads((DATA / 'paca_2023_map_data.json').read_text(encoding='utf-8'))
DATA_2024 = json.loads((DATA / 'paca_2024_map_data.json').read_text(encoding='utf-8'))
DATA_2025 = json.loads((DATA / 'paca_2025_map_data.json').read_text(encoding='utf-8'))
ALL_YEARS = [(2023, DATA_2023), (2024, DATA_2024), (2025, DATA_2025)]
CORRECTIONS_2023 = json.loads((DATA / 'corrections_2023.json').read_text(encoding='utf-8'))
SIRET_CACHE = json.loads((DATA / 'siret_cache.json').read_text(encoding='utf-8'))

BY_CODE_2023 = {c['code']: c for c in DATA_2023}
BY_CODE_2024 = {c['code']: c for c in DATA_2024}
BY_CODE_2025 = {c['code']: c for c in DATA_2025}


def _titles_by_dossier(csv_filename):
    """Lit le CSV et renvoie {dossier_id: titre_projet} pour les lignes PACA."""
    titles = {}
    with open(DATA / csv_filename, encoding='utf-8') as f:
        for row in csv.DictReader(f):
            if row.get(COL_REGION, '').strip() != REGION_PACA:
                continue
            d = row.get(COL_DOSSIER, '').strip()
            if d:
                titles[d] = (row.get('nom_du_projet') or '').strip()
    return titles


@pytest.mark.parametrize('year', [2023, 2024, 2025])
def test_dossier_corrections_applied(year):
    """Chaque entrée de DOSSIER_CORRECTIONS présente dans le CSV du millésime doit
    faire apparaître le projet sur la commune cible dans paca_{year}_map_data.json,
    avec la commune du fichier source conservée (commune_source)."""
    titles = _titles_by_dossier(f'fonds_vert_{year}_source.csv')
    by_code = {c['code']: c for c in dict(ALL_YEARS)[year]}
    failures = []
    for dossier_id, target_code in DOSSIER_CORRECTIONS.items():
        title = titles.get(dossier_id)
        if not title:
            # dossier hors millésime : ignoré (corrections propres à un millésime)
            continue
        commune = by_code.get(target_code)
        if commune is None:
            failures.append(f"{dossier_id}: commune cible {target_code} absente des données")
            continue
        matching = [p for p in commune['projets'] if p['nom'] == title]
        if not matching:
            failures.append(
                f"{dossier_id} -> {target_code}: titre '{title[:60]}...' non trouvé "
                f"sur la commune cible (commune contient {len(commune['projets'])} projets)"
            )
        elif not any(p.get('commune_source') for p in matching):  # homonymes possibles (ex. 18735327)
            failures.append(f"{dossier_id} -> {target_code}: commune_source absente (relocalisation non tracée)")
    assert not failures, "\n  ".join([f"{len(failures)} échec(s):"] + failures)


def test_corrections_2023_applied():
    """Chaque entrée de corrections_2023.json doit faire apparaître le projet
    sur la commune cible dans paca_2023_map_data.json."""
    titles = _titles_by_dossier('fonds_vert_2023_source.csv')
    failures = []
    for dossier_id, info in CORRECTIONS_2023.items():
        target_code = info['code_commune']
        title = titles.get(dossier_id)
        if not title:
            continue
        commune = BY_CODE_2023.get(target_code)
        if commune is None:
            failures.append(f"{dossier_id}: commune cible {target_code} absente")
            continue
        if not any(p['nom'] == title for p in commune['projets']):
            failures.append(
                f"{dossier_id} -> {target_code} ({info.get('commune','?')}): "
                f"titre '{title[:60]}...' non trouvé sur la commune cible"
            )
    assert not failures, "\n  ".join([f"{len(failures)} échec(s):"] + failures)


@pytest.mark.parametrize('year', [2023, 2024, 2025])
def test_totals_stable(year):
    """La somme des montants dans les données correspond à la somme PACA du CSV brut,
    hors dossiers exclus (aucun projet perdu ou dupliqué)."""
    total_csv = 0.0
    n_csv = 0
    with open(DATA / f'fonds_vert_{year}_source.csv', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            if row.get(COL_REGION, '').strip() != REGION_PACA:
                continue
            if row.get(COL_DOSSIER, '').strip() in DOSSIER_EXCLUSIONS:
                continue
            m = (row.get('montant_engage') or '0').replace('\xa0', '').replace(' ', '').replace(',', '.')
            try:
                total_csv += float(m or 0)
                n_csv += 1
            except ValueError:
                pass
    data = dict(ALL_YEARS)[year]
    total_data = sum(c['montant'] for c in data)
    n_data = sum(c['count'] for c in data)
    assert n_csv == n_data, f"Projets : CSV={n_csv}, data={n_data} (un projet perdu ou dupliqué)"
    assert abs(total_csv - total_data) < 1.0, (
        f"Montants : CSV={total_csv:.2f}€, data={total_data:.2f}€ "
        f"(écart {total_csv - total_data:.2f}€)"
    )


def test_geocoding_complete():
    """Toutes les communes finales doivent avoir une latitude et une longitude."""
    for year, data in ALL_YEARS:
        for c in data:
            assert 'lat' in c and isinstance(c['lat'], (int, float)), (
                f"[{year}] {c['code']} {c['commune']} : lat manquant"
            )
            assert 'lng' in c and isinstance(c['lng'], (int, float)), (
                f"[{year}] {c['code']} {c['commune']} : lng manquant"
            )


def test_no_invalid_commune_codes():
    """Tous les code_commune des fichiers de sortie doivent comporter 5 chiffres et préfixés
    par un département PACA (04/05/06/13/83/84)."""
    PACA = {'04', '05', '06', '13', '83', '84'}
    for year, data in ALL_YEARS:
        for c in data:
            code = c['code']
            assert len(code) == 5 and code.isdigit(), f"[{year}] code invalide : {code!r}"
            assert code[:2] in PACA, f"[{year}] {code} hors PACA"
            assert c['commune'] and c['commune'] != code, (
                f"[{year}] {code} : nom de commune vide ou égal au code ({c['commune']!r})"
            )


def test_sirene_harmonization_applied():
    """Pour les SIRENs présents dans siret_cache.json avec un nom officiel,
    le nom dans les données doit être le nom officiel (pas un libellé CSV brut)."""
    mismatches = []
    for year, data in ALL_YEARS:
        for c in data:
            for p in c['projets']:
                siren = p.get('siren', '')
                benef = p.get('beneficiaire', '')
                if not siren or siren not in SIRET_CACHE:
                    continue
                entry = SIRET_CACHE[siren]
                if entry.get('fallback'):
                    continue  # fallback CSV accepté
                nom_off = entry.get('nom', '')
                if nom_off and benef != nom_off:
                    mismatches.append(f"[{year}] SIREN {siren}: benef={benef!r} attendu={nom_off!r}")
    assert not mismatches, "\n  ".join([f"{len(mismatches)} bénéficiaire(s) non harmonisé(s):"] + mismatches[:5])


def test_cas_ambigus_au_porteur():
    """Deux projets proches d’une autre commune restent à la commune du porteur."""
    # Châteauvieux (05037) doit contenir "Sécurisation de la falaise de Lettret"
    chateauvieux = BY_CODE_2023.get('05037')
    assert chateauvieux is not None, "Châteauvieux (05037) absente des data 2023"
    assert any('Lettret' in p['nom'] for p in chateauvieux['projets']), (
        "Cas ambigu Châteauvieux/Lettret non conservé sur Châteauvieux"
    )
    # Banon (04018) doit contenir "POTEAUX INCENDIES"
    banon = BY_CODE_2024.get('04018')
    assert banon is not None, "Banon (04018) absente des data 2024"
    assert any('POTEAUX INCENDIES' in p['nom'] for p in banon['projets']), (
        "Cas ambigu Banon (4 poteaux incendie) non conservé sur Banon"
    )


def test_exclusions_absent():
    """Les dossiers de DOSSIER_EXCLUSIONS ne doivent apparaître dans aucun millésime."""
    for year in YEARS_CONFIG:
        titles = _titles_by_dossier(f'fonds_vert_{year}_source.csv')
        data = dict(ALL_YEARS)[year]
        for dossier_id in DOSSIER_EXCLUSIONS:
            title = titles.get(dossier_id)
            if not title:
                continue
            present = [c['code'] for c in data if any(p['nom'] == title for p in c['projets'])]
            assert not present, f"[{year}] dossier exclu {dossier_id} présent sur {present}"


def test_measure_referential_complete():
    """Chaque libellé de mesure rencontré dans les lignes PACA des CSV est couvert
    dans DEMARCHE_SHORT (sinon il apparaîtrait tronqué et hors filtres)."""
    unmapped = set()
    for year, cfg in YEARS_CONFIG.items():
        with open(cfg['csv_path'], encoding='utf-8') as f:
            for row in csv.DictReader(f):
                if row.get(COL_REGION, '').strip() != REGION_PACA:
                    continue
                raw = norm(row.get(cfg['col_demarche'], '') or '')
                if raw not in DEMARCHE_SHORT:
                    unmapped.add((year, raw))
    assert not unmapped, f"Libellés de mesure non mappés : {sorted(unmapped)}"


def test_measure_labels_have_colors():
    """Chaque étiquette de mesure présente dans les data a une couleur dans
    MESURE_COLORS (index.html) : sinon ses projets disparaissent dès qu'un filtre
    de mesure est actif."""
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m = re.search(r'const MESURE_COLORS=(\{.*?\});', html)
    assert m, "MESURE_COLORS introuvable dans index.html"
    colors = json.loads(m.group(1))
    labels = {p['demarche_short'] for _, data in ALL_YEARS for c in data for p in c['projets']}
    missing = sorted(labels - set(colors))
    assert not missing, f"Mesures sans couleur dans index.html : {missing}"


def test_marseille_arrondissements_merged():
    """Les arrondissements municipaux (13201-13216) sont rattachés à Marseille (13055) :
    une seule commune « Marseille » par millésime, pas de doublon de nom dans un département."""
    for year, data in ALL_YEARS:
        arr = [c['code'] for c in data if c['code'].startswith('132') and 13201 <= int(c['code']) <= 13216]
        assert not arr, f"[{year}] arrondissements non fusionnés : {arr}"
        # homonymes légitimes entre départements (Mirabeau 04/84, Vitrolles 13/84) : unicité par département
        names = [(c['commune'], c['code_dept']) for c in data]
        dupes = sorted({n for n in names if names.count(n) > 1})
        assert not dupes, f"[{year}] communes en double : {dupes}"


def test_geocode_cache_refreshed():
    """Chaque commune affichée vient du cache mis à jour depuis geo.api.gouv.fr (champ 'maj')."""
    cache = json.loads((DATA / 'geocode_cache.json').read_text(encoding='utf-8'))
    stale = sorted({c['code'] for _, data in ALL_YEARS for c in data if not cache.get(c['code'], {}).get('maj')})
    assert not stale, f"Communes non réalignées sur geo.api.gouv.fr : {stale} (lancer refresh_geocode_cache.py)"


def test_localisation_precision():
    """Chaque projet a une précision de localisation ; un projet porté par une commune
    (catégorie juridique 7210) est classé « dans la commune », sauf décision contraire du référentiel."""
    from build_map import DOSSIER_NON_LOCALISE, DOSSIER_TERRITORIAL
    bad = []
    for year, data in ALL_YEARS:
        for c in data:
            for p in c['projets']:
                if p.get('loc') not in ('commune', 'siege'):
                    bad.append(f"[{year}] {c['code']} {p['nom'][:40]} : loc={p.get('loc')!r}")
                nature = str(SIRET_CACHE.get(p.get('siren') or '', {}).get('nature') or '')
                if nature == '7210' and p.get('loc') != 'commune' and p['dossier'] not in DOSSIER_NON_LOCALISE | DOSSIER_TERRITORIAL:
                    bad.append(f"[{year}] {c['code']} porteur communal classé au siège : {p['beneficiaire']}")
    assert not bad, "\n  ".join([f"{len(bad)} anomalie(s):"] + bad[:10])


def test_decisions_referential_valid():
    """Le référentiel des décisions (data/decisions_localisation.csv) est cohérent : chaque
    dossier existe dans un CSV source PACA, chaque commune cible est un code PACA géocodé
    dont le nom correspond, chaque ligne a un indice, une justification et une version."""
    from build_map import DECISIONS
    cache = json.loads((DATA / 'geocode_cache.json').read_text(encoding='utf-8'))
    dossiers_paca = set()
    for year in YEARS_CONFIG:
        dossiers_paca |= set(_titles_by_dossier(f'fonds_vert_{year}_source.csv'))
    bad = []
    for d, r in DECISIONS.items():
        if d not in dossiers_paca:
            bad.append(f"{d} : absent des CSV sources PACA")
        if not (r['indice'] and r['justification'] and r['version']):
            bad.append(f"{d} : indice, justification ou version manquant")
        if r['action'] in ('relocaliser', 'confirmer'):
            code = r['code_commune']
            if not (len(code) == 5 and code[:2] in {'04', '05', '06', '13', '83', '84'}):
                bad.append(f"{d} : code commune invalide {code!r}")
            elif cache.get(code, {}).get('nom') != r['commune']:
                bad.append(f"{d} : {code} = {cache.get(code, {}).get('nom')!r} dans le cache, {r['commune']!r} dans le référentiel")
    assert not bad, "\n  ".join([f"{len(bad)} anomalie(s):"] + bad[:10])


def test_registre_complete():
    """Le registre de localisation contient une ligne pour chaque ligne PACA des CSV (exclus compris),
    avec une précision et un motif ; chaque relocalisation déplace effectivement le projet."""
    with open(DATA / 'registre_localisation.csv', encoding='utf-8') as f:
        reg = list(csv.DictReader(f))
    for year in YEARS_CONFIG:
        # lignes et non dossiers : le CSV 2023 contient 2 n° de dossier en double (11501927, 11595047)
        with open(DATA / f'fonds_vert_{year}_source.csv', encoding='utf-8') as f:
            n_csv = sum(1 for row in csv.DictReader(f) if row.get(COL_REGION, '').strip() == REGION_PACA)
        n_reg = sum(1 for r in reg if r['annee'] == str(year))
        assert n_csv == n_reg, f"[{year}] registre : {n_reg} lignes pour {n_csv} lignes PACA"
    bad = [r['dossier'] for r in reg if r['precision'] not in ('commune', 'siege', 'exclu') or not r['motif']]
    assert not bad, f"Lignes sans précision/motif : {bad[:10]}"
    moved = [r['dossier'] for r in reg if r['decision'] == 'relocaliser'
             and r['code_commune_source'] == r['code_commune_carte']]
    assert not moved, f"Relocalisations sans effet (commune source = commune carte) : {moved}"


def test_dossier_ventile_ligne_localisee_preservee():
    """Dossier 2023 ventilé (11501927 : ligne NULL 1,6 M€ + ligne Taradeau 150 k€) : la correction
    place la ligne sans commune à Draguignan mais laisse la ligne de Taradeau à Taradeau."""
    with open(DATA / 'registre_localisation.csv', encoding='utf-8') as f:
        lignes = {(r['code_commune_source'], r['code_commune_carte']) for r in csv.DictReader(f)
                  if r['annee'] == '2023' and r['dossier'] == '11501927'}
    assert lignes == {('NULL', '83050'), ('83134', '83134')}, lignes


def test_motifs_synchronises_avec_index():
    """Les libellés des motifs de localisation affichés/exportés par index.html sont ceux de build_map.MOTIFS."""
    from build_map import MOTIFS
    html = (ROOT / 'index.html').read_text(encoding='utf-8')
    m = re.search(r'const MOTIFS=(\{.*?\});', html)
    assert m, "MOTIFS introuvable dans index.html"
    assert dict(re.findall(r'(\w+):"(.*?)"', m.group(1))) == MOTIFS


def test_territorial_non_precis():
    """Un projet classé « territorial » dans le référentiel est toujours en localisation non précise,
    même si la source le place hors du siège de son porteur."""
    from build_map import DOSSIER_TERRITORIAL
    with open(DATA / 'registre_localisation.csv', encoding='utf-8') as f:
        bad = [r['dossier'] for r in csv.DictReader(f)
               if r['dossier'] in DOSSIER_TERRITORIAL and r['precision'] != 'siege']
    assert DOSSIER_TERRITORIAL and not bad, f"Projets territoriaux classés localisés : {bad}"


def test_aucune_personne_physique_publiee():
    """Aucune donnée d'identité d'une personne physique (catégorie juridique 1xxx) n'est publiée :
    ni dans le cache Sirene versionné, ni comme porteur dans les données de la carte."""
    physiques = {s for s, v in SIRET_CACHE.items() if str(v.get('nature') or '').startswith('1')}
    assert all(not SIRET_CACHE[s].get('nom') for s in physiques), "dénomination de personne physique dans le cache"
    bad = [(y, p['dossier']) for y, data in ALL_YEARS for c in data for p in c['projets'] if p.get('siren') in physiques]
    assert not bad, f"porteurs personnes physiques publiés : {bad}"


def test_aucun_siren_hors_du_cache_sirene():
    """Un SIREN absent du cache (personne physique non conservée) n'est publié ni sur la carte, ni dans le registre."""
    assert not [s for s, v in SIRET_CACHE.items() if v.get('personne_physique')]
    with open(DATA / 'registre_localisation.csv', encoding='utf-8') as f:
        bad = [r['dossier'] for r in csv.DictReader(f) if r['siren'] and r['precision'] != 'exclu' and r['siren'] not in SIRET_CACHE]
    bad += [p['dossier'] for _, data in ALL_YEARS for c in data for p in c['projets'] if p['siren'] and p['siren'] not in SIRET_CACHE]
    assert not bad, bad


def test_motif_conforme_a_l_indice():
    """Le motif « intitulé ou résumé » n'est affiché que si la décision repose sur l'un des deux."""
    with open(DATA / 'registre_localisation.csv', encoding='utf-8') as f:
        bad = [(r['dossier'], r['indice']) for r in csv.DictReader(f)
               if 'intitulé' in r['motif'] and r['indice'] and not r['indice'].startswith(('titre', 'résumé'))]
    assert not bad, bad


@pytest.mark.parametrize('year', [2023, 2024, 2025])
def test_fichiers_sources_limites_a_la_region(year):
    """Ni les fichiers nationaux ni les résumés de projets, qui peuvent nommer des personnes, ne sont recopiés."""
    from build_map import COL_REGION, REGION_PACA
    with open(DATA / f'fonds_vert_{year}_source.csv', encoding='utf-8') as f:
        lignes = list(csv.DictReader(f))
    assert {r[COL_REGION] for r in lignes} == {REGION_PACA}
    assert 'resume_du_projet' not in lignes[0]


@pytest.mark.parametrize('fichier', ['decisions_localisation.csv', 'registre_localisation.csv'])
def test_colonnes_csv_alignees(fichier):
    """Une virgule dans un champ sans guillemets décalerait les colonnes : autant de champs que d'en-têtes, version « vX.Y »."""
    with open(DATA / fichier, encoding='utf-8', newline='') as f:
        entete, *lignes = list(csv.reader(f))
    v = entete.index('version')
    bad = [r[:2] for r in lignes if len(r) != len(entete) or not re.fullmatch(r'(v\d+\.\d+)?', r[v])]
    assert not bad, bad
