"""
Génère data.js : DATA_2025/2024/2023, DEPTS_GEOJSON, COMMUNES_PACA, EPCI_NOMS, FRR_PACA, META.

Entrées :
  - data/paca_{annee}_map_data.json et data/registre_localisation.csv (build_map.py) ;
  - data/communes_paca.json (fetch_communes_paca.py) ;
  - data/departements_paca.geojson (contour des six départements) ;
  - data/frr_paca.json (zonage France ruralités revitalisation, fetch_frr.py).

Le résultat ne dépend que de ces fichiers (aucune date du jour) : deux exécutions successives
produisent un data.js identique, ce que vérifie l'intégration continue.

Usage : python generate_combined_data_js.py
"""
import csv
import json
import sys

from build_map import REGISTRE_FILE, ROOT, YEARS_CONFIG, write_atomic

VERSION = '2.0'
DATE_VERSION = '2026-12-19'  # date de la version, affichée dans « Sources et méthode »
YEARS = sorted(YEARS_CONFIG)
OUT = ROOT / 'data.js'


def load_json(rel):
    return json.loads((ROOT / rel).read_text(encoding='utf-8'))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    datasets = {y: load_json(f'data/paca_{y}_map_data.json') for y in YEARS}
    communes = load_json('data/communes_paca.json')
    depts_geojson = load_json('data/departements_paca.geojson')
    frr = load_json('data/frr_paca.json')
    with open(REGISTRE_FILE, encoding='utf-8') as f:
        exclusions = [{'annee': int(r['annee']), 'dossier': r['dossier'], 'montant': float(r['montant'])}
                      for r in csv.DictReader(f) if r['precision'] == 'exclu']

    def js(obj):
        return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))

    parts = [f'const DATA_{y} = {json.dumps(datasets[y], ensure_ascii=False)};\n' for y in reversed(YEARS)]
    # DATA pointe vers le millésime le plus récent ; index.html le remplace par le cumul à l'ouverture
    parts.append(f'let DATA = DATA_{max(YEARS)};\n')
    parts.append(f'const DEPTS_GEOJSON = {json.dumps(depts_geojson, ensure_ascii=False)};\n')
    # Référentiel des communes de PACA : [code, nom, dept, population, lat, lng, epci]
    parts.append('const COMMUNES_PACA = ' + js([[k, v['nom'], v['dept'], v['population'], v['lat'], v['lng'], v['epci']]
                                                for k, v in sorted(communes['communes'].items())]) + ';\n')
    parts.append('const EPCI_NOMS = ' + js({v['epci']: v['epci_nom'] for v in communes['communes'].values() if v['epci']}) + ';\n')
    # Zonage France ruralités revitalisation (fetch_frr.py) : code commune → catégorie (FRR_PLUS, FRR, FRR_BENEF…)
    parts.append('const FRR_PACA = ' + js(frr['communes']) + ';\n')
    # Métadonnées affichées dans l'interface (« Sources et méthode », exclusions)
    meta = {
        'version': VERSION, 'date_version': DATE_VERSION,
        'publication': {str(y): YEARS_CONFIG[y]['publication'] for y in YEARS},
        'population_releve': communes['maj'],
        'frr': {'date_situation': frr['source']['date_situation'], 'page': frr['source']['page']},
        'exclusions': exclusions,
    }
    parts.append('const META = ' + json.dumps(meta, ensure_ascii=False) + ';\n')
    write_atomic(OUT, ''.join(parts))

    print(f"data.js généré : {OUT.stat().st_size / 1024:.0f} Ko (version {VERSION} du {DATE_VERSION})")
    for y in YEARS:
        print(f"  DATA_{y} : {len(datasets[y])} communes")
    print(f"  COMMUNES_PACA : {len(communes['communes'])} communes ; exclusions : {len(exclusions)}")


if __name__ == '__main__':
    main()
