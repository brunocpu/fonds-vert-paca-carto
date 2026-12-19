"""
Contour des six départements de la région, pour le fond de la carte.

Source : IGN, ADMIN EXPRESS COG CARTO PE (Licence Ouverte 2.0), service WFS de la Géoplateforme.
Sortie : data/departements_paca.geojson (nom et code de chaque département, coordonnées arrondies à 4 décimales).

Usage : python fetch_departements.py
"""
import json
import urllib.parse
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent / 'data' / 'departements_paca.geojson'
URL = 'https://data.geopf.fr/wfs/ows?' + urllib.parse.urlencode({
    'SERVICE': 'WFS', 'VERSION': '2.0.0', 'REQUEST': 'GetFeature',
    'TYPENAMES': 'ADMINEXPRESS-COG-CARTO-PE.LATEST:departement',
    'OUTPUTFORMAT': 'application/json', 'SRSNAME': 'EPSG:4326',
    'CQL_FILTER': "code_insee_de_la_region='93'",
})
PACA_DEPTS = ['04', '05', '06', '13', '83', '84']


def arrondir(c):
    return round(c, 4) if isinstance(c, (int, float)) else [arrondir(x) for x in c]


def convertir(source):
    features = [{'type': 'Feature',
                 'properties': {'code': f['properties']['code_insee'], 'nom': f['properties']['nom_officiel']},
                 'geometry': {'type': f['geometry']['type'], 'coordinates': arrondir(f['geometry']['coordinates'])}}
                for f in sorted(source['features'], key=lambda f: f['properties']['code_insee'])]
    codes = [f['properties']['code'] for f in features]
    if codes != PACA_DEPTS:
        raise ValueError(f"Départements inattendus : {codes}")
    return {'type': 'FeatureCollection', 'features': features}


def main():
    req = urllib.request.Request(URL, headers={'User-Agent': 'FondsVert-PACA/2.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        contours = convertir(json.loads(r.read()))
    OUT.write_text(json.dumps(contours, ensure_ascii=False, separators=(',', ':')), encoding='utf-8', newline='\n')
    print(f"{OUT.name} : {len(contours['features'])} départements, {OUT.stat().st_size / 1024:.0f} Ko")


if __name__ == '__main__':
    main()
