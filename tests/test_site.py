"""Conformité du site statique : mentions, attribution des sources, liens (sans réseau)."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ('mentions-legales.html', 'donnees-personnelles.html', 'sources.html')
PAGES_LEGALES = PAGES[:2]


def lire(nom):
    return (ROOT / nom).read_text(encoding='utf-8')


def test_index_lie_les_pages_juridiques():
    h = lire('index.html')
    for nom in PAGES:
        assert f'href="{nom}"' in h


def test_liens_visibles_sur_mobile():
    # hors des blocs .long, masqués sur mobile
    longs = re.findall(r'<span class="long">.*?</span>', lire('index.html'))
    assert not any(nom in s for s in longs for nom in PAGES)


def test_pages_juridiques_structure():
    for nom in PAGES_LEGALES:
        h = lire(nom)
        assert '<html lang="fr">' in h
        assert 'href="index.html"' in h
        assert not re.search(r'<(script|link)[^>]+(src|href)="https?://', h)


def test_pages_legales_lient_sources_et_ont_un_mode_sombre():
    for nom in PAGES_LEGALES:
        h = lire(nom)
        assert 'href="sources.html"' in h
        assert 'prefers-color-scheme:dark' in h


def test_sources_html():
    assert 'Données de la carte' in lire('sources.html')


def test_clic_dans_une_fenetre_traite_une_seule_fois():
    """Un seul écouteur de clic : avec deux, « Afficher les N autres projets » basculerait deux fois."""
    h = lire('index.html')
    assert h.count("addEventListener('click',onAction)") == 1
    assert 'onclick=onAction' not in h


def test_fermeture_de_fenetre_ne_vole_pas_le_focus():
    """La fermeture d'une fenêtre par un nouveau rendu n'interrompt pas la saisie dans la recherche."""
    corps = lire('index.html').split('function focusBack(el){')[1].split('\n}')[0]
    assert corps.index('document.activeElement') < corps.index('.focus()')


def test_mentions_legales():
    h = lire('mentions-legales.html')
    assert 'GitHub, Inc.' in h
    assert 'non professionnel' in h
    assert 'github.com/brunocpu/fonds-vert-paca-carto/issues' in h


def test_styles_accolades_equilibrees():
    """Une accolade en trop fermerait le bloc mobile avant la fin de ses règles."""
    for nom in (*PAGES, 'index.html'):
        for css in re.findall(r'<style>(.*?)</style>', lire(nom), re.S):
            css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
            niveau = 0
            for c in re.findall('[{}]', css):
                niveau += 1 if c == '{' else -1
                assert niveau >= 0, nom
            assert niveau == 0, nom
