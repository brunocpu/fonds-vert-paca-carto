"""Lance les tests de la logique de la carte (tests/logique.test.js) avec Node.

Couvre notamment la recherche par nom de commune, la normalisation sans accents, l'échelle fixe des
cercles et le référentiel des communes. Le test Node est ignoré si Node.js est absent.
"""
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


@pytest.mark.skipif(shutil.which('node') is None, reason='node non installé')
def test_logique_carte():
    r = subprocess.run(['node', str(ROOT / 'tests' / 'logique.test.js')], capture_output=True, text=True,
                       encoding='utf-8', cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr


def test_data_js_constantes_uniques():
    """data.js contient chaque constante une seule fois (la régénération ne duplique aucune constante)."""
    s = (ROOT / 'data.js').read_text(encoding='utf-8')
    for k in ('DATA_2023', 'DATA_2024', 'DATA_2025', 'DEPTS_GEOJSON', 'COMMUNES_PACA', 'EPCI_NOMS', 'FRR_PACA', 'META'):
        assert s.count(f'const {k} =') == 1, k
