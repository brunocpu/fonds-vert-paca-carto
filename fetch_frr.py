"""
Zonage France ruralités revitalisation (FRR) des communes de PACA → data/frr_paca.json.

Source : « Liste des communes zonées FRR et FRR+ » publiée par la direction générale des collectivités
locales (DGCL) sur collectivites-locales.gouv.fr (classeur XLSX national, une ligne par commune).
Le classeur est lu avec la bibliothèque standard
(zipfile + XML), sans dépendance externe.

Catégories retenues (communes « Non classée » omises) :
  FRR_PLUS           FRR+ (arrêté du 9 juillet 2025, effet au 1er janvier 2025)
  FRR                FRR socle (arrêté du 19 juin 2024 modifié)
  FRR_BENEF          commune « bénéficiaire » (anciennes ZRR ; régime prorogé au 31 décembre 2029)
  FRR_BENEF_PARTIEL, FRR_PARTIEL : cas de classement partiel (aucun en PACA à la date de la liste)

Usage :
    python fetch_frr.py                      # télécharge la liste DGCL
    python fetch_frr.py chemin/liste.xlsx    # ou lit un classeur déjà téléchargé
"""
import hashlib
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from datetime import date
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'data' / 'frr_paca.json'
URL = ("https://www.collectivites-locales.gouv.fr/files/files/3.%20Animer%20les%20territoires/"
       "5.%20La%20coh%C3%A9sion%20territoriale%20et%20l'am%C3%A9nagement%20du%20territoire/"
       "Liste%20communes%20FRR_juillet2025.xlsx")
PAGE = 'https://www.collectivites-locales.gouv.fr/cohesion-territoriale/france-ruralites-revitalisation'
DATE_SITUATION = '2025-07-10'  # « Classement FRR et FRR+ au 10 juillet 2025 » (en-tête de la 4e colonne)
PACA_DEPTS = ('04', '05', '06', '13', '83', '84')
CATEGORIES = {
    'FRR+': 'FRR_PLUS',
    'FRR socle': 'FRR',
    'FRR bénéficiaire': 'FRR_BENEF',
    'FRR bénéficiaire partiellement': 'FRR_BENEF_PARTIEL',
    'Classée FRR partiellement': 'FRR_PARTIEL',
    'Non classée': None,
}
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}


def read_xlsx_rows(data):
    """Lignes de la première feuille d'un classeur XLSX (valeurs texte), sans dépendance externe."""
    with zipfile.ZipFile(BytesIO(data)) as z:
        shared = [''.join(t.text or '' for t in si.iter('{%s}t' % NS['m']))
                  for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', NS)]
        sheet = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
    for row in sheet.find('m:sheetData', NS).findall('m:row', NS):
        cells = {}
        for c in row.findall('m:c', NS):
            col = re.match(r'[A-Z]+', c.get('r')).group()
            v = c.find('m:v', NS)
            if c.get('t') == 's' and v is not None:
                cells[col] = shared[int(v.text)]
            elif c.get('t') == 'inlineStr':
                cells[col] = ''.join(t.text or '' for t in c.iter('{%s}t' % NS['m']))
            else:
                cells[col] = v.text if v is not None else ''
        yield [cells.get(k, '') for k in 'ABCD']


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) > 1:
        data = Path(sys.argv[1]).read_bytes()
    else:
        req = urllib.request.Request(URL, headers={'User-Agent': 'FondsVert-PACA/2.0'})
        data = urllib.request.urlopen(req, timeout=60).read()
    rows = read_xlsx_rows(data)
    header = next(rows)
    if header[0] != 'Code_insee' or not header[3].startswith('Classement FRR'):
        raise ValueError(f"En-tête inattendu dans la liste DGCL : {header}")
    communes, total = {}, 0
    for code, dept, _nom, classement in rows:
        if not code:
            continue
        total += 1
        if classement not in CATEGORIES:
            raise ValueError(f"Catégorie inconnue {classement!r} (commune {code})")
        if dept in PACA_DEPTS and CATEGORIES[classement]:
            communes[code] = CATEGORIES[classement]
    ref = json.loads((ROOT / 'data' / 'communes_paca.json').read_text(encoding='utf-8'))['communes']
    inconnues = sorted(set(communes) - set(ref))
    if inconnues:
        raise ValueError(f"Codes FRR absents du référentiel des communes : {inconnues}")

    out = {
        'source': {
            'titre': 'Liste des communes zonées FRR et FRR+',
            'producteur': 'Direction générale des collectivités locales (DGCL)',
            'page': PAGE, 'url': URL, 'licence': 'Information publique, réutilisable (CRPA, art. L321-1 et suivants)',
            'colonne_classement': header[3], 'date_situation': DATE_SITUATION,
            'communes_france': total, 'sha256': hashlib.sha256(data).hexdigest(),
            'extrait_le': date.today().isoformat(),
            'textes': [
                'Loi n° 2023-1322 du 29 décembre 2023 de finances pour 2024, art. 73 (CGI, art. 44 quindecies A)',
                'Arrêté du 19 juin 2024 constatant le classement de communes en zone FRR, modifié par l’arrêté du 14 avril 2025',
                'Loi n° 2025-127 du 14 février 2025 de finances pour 2025, art. 99 (communes « bénéficiaires », FRR+)',
                'Arrêté du 9 juillet 2025 constatant le classement en zone FRR « plus » (effet au 1er janvier 2025)',
                'Loi n° 2026-103 du 19 février 2026 de finances pour 2026, art. 48 (régime des communes « bénéficiaires » prorogé au 31 décembre 2029)',
            ],
        },
        'categories': {v: k for k, v in CATEGORIES.items() if v},
        'communes': dict(sorted(communes.items())),
    }
    tmp = OUT.with_suffix('.tmp')
    tmp.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    tmp.replace(OUT)
    par_cat = {}
    for c in communes.values():
        par_cat[c] = par_cat.get(c, 0) + 1
    print(f"{len(communes)} communes zonées en PACA (sur {len(ref)}) → {OUT.relative_to(ROOT)} : {par_cat}")


if __name__ == '__main__':
    main()
