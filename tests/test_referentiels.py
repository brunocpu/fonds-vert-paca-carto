"""Tests des référentiels territoriaux et de la robustesse du pipeline (v2.0).

- zonage France ruralités revitalisation (data/frr_paca.json, fetch_frr.py) et filtre de l'interface ;
- département de réalisation « certain » des projets non localisés (indicateur par habitant) ;
- chiffres statiques de l'aperçu social (og:description) cohérents avec les données ;
- contrôles du pipeline : en-têtes des fichiers sources, montants illisibles.
"""
import csv
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
DATA = ROOT / 'data'
sys.path.insert(0, str(ROOT))
from build_map import (EPCIS, NATURES_DEPARTEMENTALES, check_columns, departement_certain,  # noqa: E402
                       parse_montant)

FRR = json.loads((DATA / 'frr_paca.json').read_text(encoding='utf-8'))
COMMUNES = json.loads((DATA / 'communes_paca.json').read_text(encoding='utf-8'))['communes']
SIRET_CACHE = json.loads((DATA / 'siret_cache.json').read_text(encoding='utf-8'))
YEARS = {y: json.loads((DATA / f'paca_{y}_map_data.json').read_text(encoding='utf-8')) for y in (2023, 2024, 2025)}
HTML = (ROOT / 'index.html').read_text(encoding='utf-8')


# ---------- Zonage FRR ----------

def test_frr_referentiel():
    """Liste DGCL au 10 juillet 2025 : 89 FRR+, 405 FRR socle, 34 communes « bénéficiaires » en PACA,
    toutes présentes dans le référentiel des communes."""
    c = FRR['communes']
    assert set(c) <= set(COMMUNES)
    comptes = {k: list(c.values()).count(k) for k in set(c.values())}
    assert comptes == {'FRR_PLUS': 89, 'FRR': 405, 'FRR_BENEF': 34}
    assert all(c.get(k) for k, v in COMMUNES.items() if v['dept'] == '04'), "les Alpes-de-Haute-Provence sont entièrement zonées"
    assert '05061' not in c, "Gap n'est pas classée"
    assert FRR['source']['date_situation'] == '2025-07-10'


def test_frr_remplace_zrr():
    """Le filtre « ZRR (classement 2021) » est remplacé par FRR et FRR+ ; plus aucune trace de ZRR dans les données."""
    prog = (ROOT / 'programmes_anct.js').read_text(encoding='utf-8')
    assert '"ZRR"' not in prog
    m = re.search(r"const PROG_LIST=(\[.*?\]);", HTML)
    assert m and "'FRR'" in m.group(1) and "'FRRP'" in m.group(1) and 'ZRR' not in m.group(1)
    data_js = (ROOT / 'data.js').read_text(encoding='utf-8')
    frr_js = json.loads(re.search(r'const FRR_PACA = (\{.*?\});\n', data_js).group(1))
    assert frr_js == FRR['communes'], "data.js à régénérer (generate_combined_data_js.py)"


# ---------- Département de réalisation certain ----------

def test_perimetre_des_intercommunalites():
    """Chaque intercommunalité de la région a son périmètre, communes hors région comprises
    (Grand Avignon : Gard et Vaucluse ; Métropole Aix-Marseille-Provence : 13, 83 et 84)."""
    assert set(EPCIS) == {v['epci'] for v in COMMUNES.values() if v['epci']}
    assert EPCIS['248400251']['depts'] == ['30', '84']
    assert EPCIS['200054807']['depts'] == ['13', '83', '84']


def test_departement_certain():
    """dept_certain ne marque que des projets non localisés, portés par un département, un SDIS ou une
    intercommunalité située dans un seul département, qui est celui du cercle."""
    n = 0
    for y, data in YEARS.items():
        for d in data:
            for p in d['projets']:
                if not p.get('dept_certain'):
                    continue
                n += 1
                assert p['loc'] == 'siege', (y, p['dossier'])
                s = p['siren']
                if s in EPCIS:
                    assert EPCIS[s]['depts'] == [d['code_dept']], (y, p['dossier'])
                else:
                    info = SIRET_CACHE[s]
                    assert info['nature'] in NATURES_DEPARTEMENTALES and info['commune_siege'][:2] == d['code_dept'], (y, p['dossier'])
    assert n > 0
    assert departement_certain('200054807', '7344', '13055') is None  # métropole à cheval sur trois départements
    assert departement_certain('999999999', '7230', '13055') is None  # région


# ---------- Interface ----------

def test_apercu_social_coherent():
    """Les chiffres statiques de og:description (non calculables par les robots) correspondent aux données."""
    m = re.search(r'<meta property="og:description" content="De 2023 à 2025, ([\d ]+) projets et ([\d,]+) M€', HTML)
    assert m, "og:description introuvable ou reformulée"
    dossiers = {p['dossier'] for data in YEARS.values() for d in data for p in d['projets']}
    total = sum(p['montant'] for data in YEARS.values() for d in data for p in d['projets'])
    assert int(m.group(1).replace(' ', '')) == len(dossiers)
    assert m.group(2) == f"{total / 1e6:.1f}".replace('.', ',')


def test_palette_distincte():
    """Chaque mesure a sa propre couleur (aucune teinte partagée entre deux mesures)."""
    colors = json.loads(re.search(r'const MESURE_COLORS=(\{.*?\});', HTML).group(1))
    assert len(set(colors.values())) == len(colors)


# ---------- Robustesse du pipeline ----------

def test_colonne_absente_detectee(tmp_path):
    f = tmp_path / 'source.csv'
    f.write_text('nom_region,code_commune\nX,04001\n', encoding='utf-8')
    with pytest.raises(ValueError, match='montant_engage'):
        check_columns(f, ['nom_region', 'code_commune', 'montant_engage'])


def test_montant_illisible_detecte():
    assert parse_montant('12 345,50') == 12345.5
    assert parse_montant('') == 0.0
    with pytest.raises(ValueError, match='dossier 42'):
        parse_montant('douze', '42')


def test_registre_fins_de_ligne_lf():
    """Registre écrit en LF (identique sous Windows et sous Linux, ce que vérifie l'intégration continue)."""
    assert b'\r\n' not in (DATA / 'registre_localisation.csv').read_bytes()


# ---------- Décisions de localisation ----------

REGISTRE = list(csv.DictReader(open(DATA / 'registre_localisation.csv', encoding='utf-8')))


def _lignes(dossier):
    return [r for r in REGISTRE if r['dossier'] == dossier]


def test_decisions_appliquees_selon_leur_action():
    """Chaque décision produit la précision attendue : « territorial » et « non_localise » → non localisé ;
    « relocaliser » et « confirmer » → localisé (sauf ligne 2023 sans commune rattachée à un siège)."""
    from build_map import DECISIONS
    bad = []
    for d, dec in DECISIONS.items():
        for r in _lignes(d):
            if r['precision'] == 'exclu':
                continue
            attendu = {'territorial': 'siege', 'non_localise': 'siege', 'relocaliser': 'commune', 'confirmer': 'commune'}.get(dec['action'])
            if attendu and r['precision'] != attendu and not r['motif'].startswith('Commune non renseignée'):
                bad.append((d, dec['action'], r['precision'], r['motif']))
    assert not bad, bad[:10]


@pytest.mark.parametrize('dossier,carte,precision', [
    ('19905814', '83150', 'commune'),   # Vinon-sur-Verdon, cité par l'intitulé
    ('17029299', '13001', 'siege'),     # aucun lieu cité : siège du porteur
    ('13532353', '05118', 'commune'),   # maison forestière du Brusq : Val Buëch-Méouge et non Aix-en-Provence
    ('16528624', '05087', 'commune'),   # aire du Boutariq : Montmaur et non Veynes
    ('17198257', '06123', 'commune'),   # square Bènes : Saint-Laurent-du-Var et non Nice
    ('11674030', '04201', 'commune'),   # Saumane (04) et non Saumane-de-Vaucluse
    ('13259301', '04070', 'siege'),     # SIREN complété par des zéros de tête, siège du porteur
])
def test_arbitrages_ponctuels(dossier, carte, precision):
    lignes = _lignes(dossier)
    assert lignes and all(r['code_commune_carte'] == carte and r['precision'] == precision for r in lignes), lignes


def test_siren_complete_a_neuf_chiffres():
    assert {r['siren'] for r in _lignes('13259301')} == {'006650089'}


def test_projet_multisites_place_sur_sa_commune():
    """Projet multi-sites (décision « territorial ») : cercle placé sur la commune choisie, projet non localisé ;
    la commune du fichier source reste tracée. Covoiturage Toulon–Cuers : Toulon, et non Marseille (siège de la Région)."""
    lignes = _lignes('11816713')
    assert lignes and all(r['code_commune_carte'] == '83137' and r['precision'] == 'siege' for r in lignes), lignes
    assert all(r['code_commune_source'] == '13055' for r in lignes)
