"""
Met à jour data/geocode_cache.json depuis geo.api.gouv.fr (centre, population, nom officiels).

Chaque entrée est remplacée par les valeurs de l'API (une requête par département) et datée (champ 'maj'). Les arrondissements municipaux (13201-13216) sont
retirés : build_map.py les rattache à Marseille (13055).

Usage : python refresh_geocode_cache.py
"""
import json, sys, urllib.request
from datetime import date
from pathlib import Path

CACHE_PATH = Path('data/geocode_cache.json')
PACA_DEPTS = ['04', '05', '06', '13', '83', '84']
API = "https://geo.api.gouv.fr/departements/{}/communes?fields=code,nom,centre,population"


def fetch_dept(dept):
    req = urllib.request.Request(API.format(dept), headers={'User-Agent': 'FondsVert-PACA/2.0'})
    return json.loads(urllib.request.urlopen(req, timeout=20).read())


def main():
    cache = json.loads(CACHE_PATH.read_text(encoding='utf-8'))
    official = {}
    for d in PACA_DEPTS:
        for c in fetch_dept(d):
            official[c['code']] = c
    today = date.today().isoformat()
    refreshed, changed, removed, missing = 0, [], [], []
    for code in list(cache):
        if code.startswith('132') and 13201 <= int(code) <= 13216:
            removed.append(code)
            del cache[code]
            continue
        c = official.get(code)
        if not c or not c.get('centre'):
            missing.append(code)
            continue
        lng, lat = c['centre']['coordinates']  # GeoJSON [lng, lat]
        new = {'lat': lat, 'lng': lng, 'population': c.get('population'), 'nom': c['nom'], 'maj': today}
        old = cache[code]
        if (abs(old.get('lat', 0) - lat) > 0.01 or abs(old.get('lng', 0) - lng) > 0.01
                or old.get('population') != new['population'] or old.get('nom') != new['nom']):
            changed.append(code)
        cache[code] = new
        refreshed += 1
    CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False), encoding='utf-8')
    print(f"Entrées rafraîchies : {refreshed} (dont {len(changed)} modifiées)")
    print(f"Arrondissements retirés : {removed}")
    if missing:
        print(f"Codes absents de l'API (non modifiés) : {missing}")
        sys.exit(1)


if __name__ == '__main__':
    main()
