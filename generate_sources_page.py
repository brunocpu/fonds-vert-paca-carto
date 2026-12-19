"""
Génère sources.html (« Sources et licences ») : données, services et bibliothèques utilisés par la carte.
Bibliothèque standard uniquement ; les entrées sont les constantes ci-dessous. Sortie déterministe : aucune date du jour.

Usage : python generate_sources_page.py [--sortie FICHIER]
"""
import argparse
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Données de la carte : (nom, lien, description, version utilisée, licence, lien de la licence)
LO = ('Licence Ouverte 2.0 (Etalab)', 'https://www.data.gouv.fr/pages/legal/licences/etalab-2.0')
DONNEES = [
    ('Fonds vert : liste des projets subventionnés', 'https://www.data.gouv.fr/datasets/fonds-vert-liste-des-projets-subventionnes',
     'Ministère de la Transition écologique, data.gouv.fr. Projets et montants de subventions engagées (programme 380), millésimes 2023, 2024 et 2025.',
     'Fichiers publiés le 31 juillet 2024, le 31 juillet 2025 et le 22 juin 2026', *LO),
    ('Croisement des dispositifs de politique publique de l’ANCT', 'https://www.data.gouv.fr/datasets/617322c7c8e7b27041570e71',
     'Agence nationale de la cohésion des territoires, data.gouv.fr. Programmes territoriaux par commune.',
     'Extrait versionné dans le dépôt (programmes_anct.js)', *LO),
    ('Zonage France ruralités revitalisation (FRR)', 'https://www.collectivites-locales.gouv.fr/cohesion-territoriale/france-ruralites-revitalisation',
     'Direction générale des collectivités locales. Liste des communes classées FRR et FRR+.',
     'Situation au 10 juillet 2025',
     'Information publique du ministère (réutilisation libre : art. L321-1 et suivants du CRPA)',
     'https://www.legifrance.gouv.fr/codes/section_lc/LEGITEXT000031366350/LEGISCTA000031367352/'),
    ('API Découpage administratif (geo.api.gouv.fr)', 'https://geo.api.gouv.fr',
     'Etalab et Insee. Communes, géocodage, population municipale, intercommunalités.',
     'Relevé du 27 septembre 2026', 'Voir les conditions du service', 'https://geo.api.gouv.fr'),
    ('Contour des départements : ADMIN EXPRESS COG CARTO PE', 'https://www.data.gouv.fr/datasets/admin-express-admin-express-cog-admin-express-cog-carto-admin-express-cog-carto-pe-admin-express-cog-carto-plus-pe',
     'Institut national de l’information géographique et forestière (IGN), service data.geopf.fr. Limites des six départements, coordonnées arrondies.',
     'Relevé du 19 décembre 2026', *LO),
    ('Répertoire Sirene, via l’API Recherche d’entreprises', 'https://recherche-entreprises.api.gouv.fr',
     'Insee et direction interministérielle du numérique. Dénomination et commune du siège des porteurs de projet.',
     'Extrait versionné dans le dépôt (data/siret_cache.json)', 'Voir les conditions du service', 'https://recherche-entreprises.api.gouv.fr'),
    ('Fond de carte OpenStreetMap', 'https://www.openstreetmap.org',
     'Tuiles « standard » servies par la fondation OpenStreetMap (tile.openstreetmap.org), atténuées par la carte. '
     'Attribution affichée sur la carte : © les contributeurs d’OpenStreetMap.', 'Service en ligne',
     'Données ODbL 1.0 © contributeurs OpenStreetMap', 'https://www.openstreetmap.org/copyright'),
    ('Leaflet 1.9.4', 'https://leafletjs.com',
     'Bibliothèque cartographique, chargée depuis unpkg.com (avec contrôle d’intégrité).', '1.9.4',
     'Licence BSD 2-Clause', 'https://github.com/Leaflet/Leaflet/blob/main/LICENSE'),
]
POLITIQUE_TUILES = 'https://operations.osmfoundation.org/policies/tiles/'

CSS = """:root{--accent:#0B4F6C;--on-accent:#fff;--accent-light:#E6F0F4;--text:#1a1a1a;--text-2:#595959;--border:#d9d9d9;--bg:#f4f5f6;--surface:#fff;--th:#E6F0F4;--note-bg:#FFF8E1;--note-bd:#f0d68a;--note-tx:#5D4037;--radius:6px}
@media (prefers-color-scheme:dark){:root{--accent:#7FC4E3;--on-accent:#0b1a22;--accent-light:#1d2a31;--text:#e8eaed;--text-2:#a9b0b7;--border:#3a3f44;--bg:#121416;--surface:#1b1e21;--th:#242b30;--note-bg:#2e2815;--note-bd:#5c4f1f;--note-tx:#f1dca8}}
*,*::before,*::after{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;background:var(--bg);color:var(--text);line-height:1.6;font-size:16px}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.skip-link{position:absolute;top:-100px;left:8px;background:var(--accent);color:var(--on-accent);padding:8px 16px;font-weight:600;text-decoration:none}
.skip-link:focus{top:0}
header{background:var(--surface);border-bottom:1px solid var(--border);padding:12px 16px}
header .in,main,footer .in{max-width:760px;margin:0 auto}
header a{font-weight:600}
.notice{background:var(--note-bg);border-bottom:1px solid var(--note-bd);color:var(--note-tx);padding:6px 16px;font-size:14px;text-align:center}
main{padding:24px 16px 40px}
h1{font-size:26px;line-height:1.25;margin-bottom:8px;color:var(--accent)}
h2{font-size:18px;margin:28px 0 8px}
p,ul{margin-bottom:12px}
ul{padding-left:22px}
li{margin-bottom:6px}
a{color:var(--accent);overflow-wrap:anywhere}
.maj{color:var(--text-2);font-size:14px}
footer{border-top:1px solid var(--border);background:var(--surface);padding:14px 16px;font-size:14px}"""

CSS_PAGE = """.tw{overflow-x:auto;margin-bottom:12px;border:1px solid var(--border);border-radius:var(--radius);background:var(--surface)}
table{border-collapse:collapse;width:100%;min-width:560px;font-size:14px}
caption{text-align:left;padding:8px 10px;font-weight:600;color:var(--text-2)}
th,td{padding:7px 10px;border-top:1px solid var(--border);text-align:left;vertical-align:top}
thead th{background:var(--th)}
td.n,th.n{text-align:right;white-space:nowrap}
.dom{color:var(--text-2);font-size:13px;display:block}"""


def e(s):
    return html.escape(str(s or '').strip(), quote=True)


def lien(url, texte):
    return f'<a href="{e(url)}">{e(texte)}</a>'


def partie_donnees():
    lignes = [f'<tr><th scope="row">{lien(url, nom)}</th><td>{e(desc)}</td><td>{e(version)}</td><td>{lien(lic_url, lic)}</td></tr>'
              for nom, url, desc, version, lic, lic_url in DONNEES]
    return ('<h2 id="donnees">Données de la carte</h2>\n'
            '<p>La carte repose sur les jeux de données et services ci-dessous. Les polices sont celles du système de '
            'l’utilisateur : aucune police n’est chargée depuis un service tiers.</p>\n'
            '<div class="tw" role="region" aria-label="Données de la carte, tableau défilant" tabindex="0"><table>\n'
            '<caption>Données, services et bibliothèques utilisés par la carte</caption>\n'
            '<thead><tr><th scope="col">Ressource</th><th scope="col">Usage</th><th scope="col">Version utilisée</th><th scope="col">Licence</th></tr></thead>\n<tbody>\n'
            + '\n'.join(lignes) +
            f'\n</tbody></table></div>\n<p>Les tuiles du fond de carte sont servies selon la {lien(POLITIQUE_TUILES, "politique d’usage des tuiles d’OpenStreetMap")}.</p>')


def page(corps):
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="color-scheme" content="light dark">
<title>Sources et licences — Fonds vert en Provence-Alpes-Côte d’Azur, carte non officielle</title>
<meta name="description" content="Données et licences de la carte non officielle des subventions du Fonds vert en Provence-Alpes-Côte d’Azur.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='14' fill='%230B4F6C'/%3E%3Ccircle cx='16' cy='16' r='6' fill='%23fff'/%3E%3C/svg%3E">
<style>
{CSS}
{CSS_PAGE}
</style>
</head>
<body>
<a class="skip-link" href="#contenu">Aller au contenu</a>
<header><div class="in"><a href="index.html">← Retour à la carte</a></div></header>
<div class="notice" role="note"><strong>Site non officiel</strong></div>
<main id="contenu">
<h1>Sources et licences</h1>
{corps}
</main>
<footer><div class="in"><a href="index.html">← Retour à la carte</a> · <a href="mentions-legales.html">Mentions légales</a> · <a href="donnees-personnelles.html">Données personnelles</a> · <a href="https://github.com/brunocpu/fonds-vert-paca-carto">Code source</a></div></footer>
</body>
</html>
"""


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--sortie', default=str(ROOT / 'sources.html'))
    a = ap.parse_args(argv)
    Path(a.sortie).write_text(page(partie_donnees()), encoding='utf-8', newline='\n')
    print(f"{a.sortie} généré")


if __name__ == '__main__':
    main()
