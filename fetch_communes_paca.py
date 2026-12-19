"""
Référentiel des communes de PACA (geo.api.gouv.fr) : nom, département, population
municipale, centre, intercommunalité (EPCI : code SIREN et nom), ainsi que les départements
couverts par chaque intercommunalité, y compris hors de la région.

Sert à la carte pour :
  - relier une commune aux projets portés par son intercommunalité (SIREN du porteur = code EPCI) ;
  - afficher les communes sans projet localisé ;
  - ventiler les subventions par strate de population ;
  - calculer la population des départements ;
  - déterminer le département de réalisation des projets non localisés portés par une
    intercommunalité (certain si toutes ses communes relèvent d’un même département) ;
  - proposer toutes les communes dans la recherche.

Usage :
    python fetch_communes_paca.py           →  data/communes_paca.json (référentiel complet)
    python fetch_communes_paca.py --epcis   →  actualise les seuls périmètres des intercommunalités
"""
import argparse
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'data' / 'communes_paca.json'
PACA_DEPTS = ['04', '05', '06', '13', '83', '84']
API = "https://geo.api.gouv.fr/departements/{}/communes?fields=code,nom,population,centre,codeEpci,epci"
API_EPCI = "https://geo.api.gouv.fr/epcis/{}/communes?fields=codeDepartement"


def get_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'FondsVert-PACA/2.0'})
    return json.loads(urllib.request.urlopen(req, timeout=30).read())


def fetch_communes():
    communes = {}
    for d in PACA_DEPTS:
        for c in get_json(API.format(d)):
            lng, lat = c['centre']['coordinates']  # GeoJSON [lng, lat]
            epci = c.get('epci') or {}
            communes[c['code']] = {
                'nom': c['nom'], 'dept': d, 'population': c.get('population'),
                'lat': lat, 'lng': lng,
                'epci': c.get('codeEpci') or '', 'epci_nom': epci.get('nom', ''),
            }
    return communes


def fetch_epcis(communes):
    """Départements couverts par chaque intercommunalité de la région, communes hors région comprises
    (par exemple, le Grand Avignon s’étend sur le Vaucluse et le Gard)."""
    epcis = {}
    for code in sorted({c['epci'] for c in communes.values() if c['epci']}):
        depts = sorted({x['codeDepartement'] for x in get_json(API_EPCI.format(code))})
        if not depts:
            raise RuntimeError(f"Périmètre vide renvoyé par geo.api.gouv.fr pour l’intercommunalité {code}")
        nom = next(c['epci_nom'] for c in communes.values() if c['epci'] == code)
        epcis[code] = {'nom': nom, 'depts': depts}
    return epcis


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description='Référentiel des communes et intercommunalités de PACA')
    parser.add_argument('--epcis', action='store_true',
                        help='actualise les seuls périmètres des intercommunalités (communes et populations inchangées)')
    args = parser.parse_args()

    if args.epcis:
        ref = json.loads(OUT.read_text(encoding='utf-8'))
    else:
        ref = {'maj': date.today().isoformat(), 'source': 'geo.api.gouv.fr', 'communes': fetch_communes()}
    ref['epcis'] = fetch_epcis(ref['communes'])
    ref['maj_epcis'] = date.today().isoformat()

    tmp = OUT.with_suffix('.tmp')
    tmp.write_text(json.dumps(ref, ensure_ascii=False), encoding='utf-8', newline='\n')
    tmp.replace(OUT)
    communes, epcis = ref['communes'], ref['epcis']
    multi = sorted(v['nom'] for v in epcis.values() if len(v['depts']) > 1)
    print(f"{len(communes)} communes, {len(epcis)} intercommunalités → {OUT.relative_to(ROOT)}")
    print(f"  {len(multi)} intercommunalités couvrant plusieurs départements : {', '.join(multi)}")


if __name__ == '__main__':
    main()
