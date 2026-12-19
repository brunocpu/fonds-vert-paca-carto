"""
Prépare les fichiers sources versionnés : extrait des fichiers nationaux du Fonds vert les seules lignes de
Provence-Alpes-Côte d’Azur.

Les fichiers nationaux ne sont pas recopiés dans le dépôt, et la colonne des résumés est retirée : ce texte libre peut
contenir des noms de personnes et aucun script ne l'utilise. Un SIREN vide dans l'extrait déjà versionné
le reste.

Sorties : data/fonds_vert_{annee}_source.csv (lignes de la région, sans les résumés).

Usage : python extraire_sources.py                  # télécharge les fichiers nationaux dans un dossier temporaire
        python extraire_sources.py --depuis DOSSIER # lit DOSSIER/fonds_vert_{annee}_source.csv
"""
import argparse
import csv
import io
import sys
import tempfile
import urllib.request
from pathlib import Path

from build_map import COL_DOSSIER, COL_REGION, REGION_PACA, YEARS_CONFIG, write_atomic

COLONNES_RETIREES = {'resume_du_projet'}
COLONNES_SIREN = ('siren', 'siret_beneficiaire')


def dossiers_sans_siren(extrait):
    """Dossiers dont le SIREN est vide dans l'extrait versionné."""
    if not extrait.exists():
        return set()
    with open(extrait, encoding='utf-8', newline='') as f:
        return {r[COL_DOSSIER].strip() for r in csv.DictReader(f)
                if not any((r.get(c) or '').strip() for c in COLONNES_SIREN)}


def extraire(chemin, sans_siren=()):
    """Texte CSV des lignes de la région, à partir d'un fichier national."""
    with open(chemin, encoding='utf-8', newline='') as f:
        lecteur = csv.DictReader(f)
        colonnes, lignes = lecteur.fieldnames, list(lecteur)
    if COL_REGION not in colonnes:
        raise ValueError(f"{chemin} : colonne {COL_REGION} absente ; en-tête lu : {colonnes}")
    paca = [r for r in lignes if r[COL_REGION].strip() == REGION_PACA]
    if not paca:
        raise ValueError(f"{chemin} : aucune ligne pour {REGION_PACA}")
    for r in paca:
        if r[COL_DOSSIER].strip() in sans_siren:
            r.update({c: '' for c in COLONNES_SIREN if c in r})
    sortie = io.StringIO()
    w = csv.DictWriter(sortie, fieldnames=[c for c in colonnes if c not in COLONNES_RETIREES], extrasaction='ignore',
                       lineterminator='\n')
    w.writeheader()
    w.writerows(paca)
    return sortie.getvalue()


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description='Extrait les lignes de la région des fichiers nationaux du Fonds vert.')
    ap.add_argument('--depuis', help='dossier contenant les fichiers nationaux déjà téléchargés')
    a = ap.parse_args(argv)
    with tempfile.TemporaryDirectory() as tmp:
        for annee, cfg in sorted(YEARS_CONFIG.items()):
            source = Path(a.depuis or tmp) / cfg['csv_path'].name
            if not a.depuis:
                urllib.request.urlretrieve(cfg['csv_url'], source)
            texte = extraire(source, dossiers_sans_siren(cfg['csv_path']))
            write_atomic(cfg['csv_path'], texte)
            print(f"{cfg['csv_path'].name} : {cfg['csv_path'].stat().st_size / 1024:.0f} Ko")


if __name__ == '__main__':
    main()
