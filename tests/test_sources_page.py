"""Page sources.html : contenu, accessibilité et génération déterministe."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import generate_sources_page as g  # noqa: E402


@pytest.fixture
def page(tmp_path):
    sortie = tmp_path / 's.html'
    g.main(['--sortie', str(sortie)])
    return sortie.read_text(encoding='utf-8')


def test_donnees_de_la_carte(page):
    assert page.count('<h1>') == 1 and page.count('<caption>') == 1
    for mot in ('Données de la carte</h2>', 'Licence Ouverte', 'ODbL', 'BSD 2-Clause', 'tile.openstreetmap.org',
                'contributeurs d’OpenStreetMap', 'operations.osmfoundation.org'):
        assert mot in page, mot


def test_mode_sombre_et_accessibilite(page):
    assert '<html lang="fr">' in page and 'scope="col"' in page and 'scope="row"' in page
    assert 'prefers-color-scheme:dark' in page and 'name="color-scheme"' in page
    assert ':focus-visible' in page and 'overflow-x:auto' in page and 'class="skip-link"' in page
    assert 'href="index.html"' in page and 'href="mentions-legales.html"' in page and 'href="donnees-personnelles.html"' in page
    assert not re.search(r'<(script|link)[^>]+(src|href)="https?://', page)


def test_page_publiee_a_jour(page):
    """sources.html est le résultat exact du générateur."""
    assert (ROOT / 'sources.html').read_text(encoding='utf-8') == page
