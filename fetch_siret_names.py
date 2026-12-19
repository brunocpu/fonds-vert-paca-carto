"""
Récupère la dénomination officielle (répertoire Sirene) de chaque bénéficiaire du Fonds vert en PACA (2023–2025).

Source : API publique recherche-entreprises.api.gouv.fr (sans clé d’accès).
Cache : data/siret_cache.json (clé = SIREN 9 chiffres).

Usage : python fetch_siret_names.py
"""
import csv, json, time, urllib.request
from pathlib import Path

PACA_REGION = "Provence-Alpes-Côte d'Azur"
CACHE_PATH = Path('data/siret_cache.json')
API = "https://recherche-entreprises.api.gouv.fr/search?q={}&page=1&per_page=1"

def collect_sirens():
    sirens = {}  # siren -> libellé observé (un parmi d'autres)
    # 2023
    with open('data/fonds_vert_2023_source.csv', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            if r.get('nom_region','').strip() != PACA_REGION: continue
            s = (r.get('siren') or '').strip()
            if s.isdigit() and len(s) < 9:
                s = s.zfill(9)  # zéros de tête perdus dans la source
            b = (r.get('nom_beneficiaire_principal') or '').strip()
            if s and len(s) == 9 and s.isdigit():
                sirens.setdefault(s, b)
    # 2024 et 2025 (même schéma : SIRET 14 chiffres)
    for year in (2024, 2025):
        with open(f'data/fonds_vert_{year}_source.csv', encoding='utf-8') as f:
            for r in csv.DictReader(f):
                if r.get('nom_region','').strip() != PACA_REGION: continue
                siret = (r.get('siret_beneficiaire') or '').strip()
                b = (r.get('raison_sociale_beneficiaire') or '').strip()
                if siret and len(siret) >= 9 and siret[:9].isdigit():
                    sirens.setdefault(siret[:9], b)
    return sirens

def fetch_one(siren):
    url = API.format(siren)
    req = urllib.request.Request(url, headers={'User-Agent': 'FondsVert-PACA/2.0'})
    try:
        resp = urllib.request.urlopen(req, timeout=10)
        data = json.loads(resp.read())
        if data.get('results'):
            r = data['results'][0]
            return {
                'nom': r.get('nom_raison_sociale') or r.get('nom_complet') or '',
                'sigle': r.get('sigle'),
                'nature': r.get('nature_juridique'),
                # commune du siège : sert à savoir si la source a placé le projet ailleurs qu'au siège
                'commune_siege': (r.get('siege') or {}).get('commune'),
            }
    except Exception as e:
        return {'_error': str(e)}
    return None

def main():
    cache = {}
    if CACHE_PATH.exists():
        cache = json.loads(CACHE_PATH.read_text(encoding='utf-8'))
        print(f"Cache existant : {len(cache)} entrées")

    sirens = collect_sirens()
    print(f"SIREN distincts en PACA : {len(sirens)}")

    todo = [s for s in sirens if s not in cache or cache[s].get('_error')
            or (not cache[s].get('fallback') and 'commune_siege' not in cache[s])]
    print(f"À interroger : {len(todo)}\n")

    for i, s in enumerate(todo, 1):
        res = fetch_one(s)
        if res is None:
            cache[s] = {'nom': sirens[s], 'fallback': True}
            print(f"  [{i}/{len(todo)}] {s} -> absent de l’API, libellé du CSV conservé : {sirens[s]!r}")
        elif res.get('_error'):
            print(f"  [{i}/{len(todo)}] {s} -> ERREUR : {res['_error']}")
            cache[s] = {'nom': sirens[s], 'fallback': True, '_error': res['_error']}
        elif str(res.get('nature') or '').startswith('1'):
            # Personne physique (entrepreneur individuel) : rien n'est conservé dans
            # le cache publié, pas même le SIREN (build_map.py ne publie pas un SIREN absent du cache).
            cache.pop(s, None)
            print(f"  [{i}/{len(todo)}] personne physique : non conservée")
        else:
            cache[s] = res
            csv_name = sirens[s]
            if res['nom'] != csv_name:
                print(f"  [{i}/{len(todo)}] {s} : {csv_name!r} -> {res['nom']!r}")
        if i % 50 == 0:
            CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding='utf-8')
        time.sleep(0.15)

    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"\nCache sauvegardé : {CACHE_PATH}")
    print(f"Total SIRENs résolus : {sum(1 for v in cache.values() if not v.get('fallback'))}/{len(cache)}")

if __name__ == '__main__':
    main()
