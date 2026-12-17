"""Générateur de la vitrine : vitrine.toml + contenu/ + images/ + demos/ → _site/ (HTML/CSS ; JS seulement dans demos/).

Usage : python3 -m vitrine.generer [sortie]   (par défaut : _site)
Tous les liens sont relatifs : le site marche sous https://<compte>.github.io/<dépôt>/.
"""
import hashlib
import html
import re
import shutil
import sys
import tomllib
from datetime import date
from email.utils import format_datetime
from pathlib import Path

from vitrine.markdown import rendre

# --- Confidentialité -------------------------------------------------------
_FUITES = {
    "e-mail": re.compile(r"[\w.+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b"),
    "IBAN": re.compile(r"\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){3,7}\b"),
    "téléphone": re.compile(r"(?:\+32\s?|\b0)4\d{2}(?:[\s./]?\d{2}){3}\b"),
    "jeton GitHub": re.compile(r"\b(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}"),
    "clé API": re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{10,}"),
}


# Mots interdits (nom de famille…) stockés en empreinte SHA-256 : le dépôt est public, la liste ne doit pas se lire.
MOTS_INTERDITS = {"ef94814c0bb166ebb20339d63de73a69c89488a04ed28d8cbab3881a83c9828a"}


def _empreinte(mot: str) -> str:
    return hashlib.sha256(mot.lower().encode()).hexdigest()


def confidentialite(texte: str, mots_interdits=None) -> list[str]:
    """Liste des fuites trouvées (vide = rien de privé)."""
    interdits = MOTS_INTERDITS if mots_interdits is None else mots_interdits
    fuites = [f"{nom} : {m.group(0)[:12]}…" for nom, motif in _FUITES.items() for m in motif.finditer(texte)]
    fuites += [f"mot interdit : {mot[:3]}…" for mot in re.findall(r"[\w-]+", texte) if _empreinte(mot) in interdits]
    return fuites


def _date(iso: str):
    from datetime import datetime, timezone
    return datetime.combine(date.fromisoformat(iso), datetime.min.time(), tzinfo=timezone.utc)


_MOIS = {"fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
                "novembre", "décembre"],
         "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                "November", "December"]}


def _mois(iso: str, lang: str) -> str:
    d = date.fromisoformat(iso)
    return f"{_MOIS[lang][d.month - 1]} {d.year}"


# --- Gabarit ---------------------------------------------------------------
def esc(t: str) -> str:
    return html.escape(t, quote=True)


def page(*, lang, racine, titre, corps, jumelle, textes, titre_site, chemin):
    autre = "en" if lang == "fr" else "fr"
    libelle_autre = "English" if autre == "en" else "Français"
    rl = racine[3:] if lang == "en" else racine  # racine de la langue (FR : site, EN : en/)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titre)}</title>
<meta name="description" content="{esc(textes['accroche'])}">
<link rel="icon" href="{racine}images/icone.svg" type="image/svg+xml">
<link rel="stylesheet" href="{racine}style.css">
<link rel="canonical" href="{textes['url']}{'en/' if lang == 'en' else ''}{chemin}">
<link rel="alternate" hreflang="fr" href="{textes['url']}{chemin}">
<link rel="alternate" hreflang="en" href="{textes['url']}en/{chemin}">
<link rel="alternate" type="application/rss+xml" href="{rl}feed.xml" title="RSS">
</head>
<body>
<header class="haut">
<a class="marque" href="{rl}index.html">{esc(titre_site)}</a>
<nav>
<a href="{rl}ia.html">{esc(textes['ia'])}</a>
<a href="{rl}cv.html">{esc(textes['cv'])}</a>
<a class="langue" lang="{autre}" hreflang="{autre}" href="{jumelle}">{libelle_autre}</a>
</nav>
</header>
<main>
{corps}
</main>
<footer>
<p>{esc(textes['pied'])}</p>
<p><a href="{esc(textes['depot'])}">{esc(textes['code'])}</a></p>
</footer>
</body>
</html>
"""


def _etiquettes(techniques):
    return '<ul class="etiquettes">' + "".join(f"<li>{esc(t)}</li>" for t in techniques) + "</ul>"


def construire(racine: Path, sortie: Path) -> list[Path]:
    racine, sortie = Path(racine), Path(sortie)
    conf = tomllib.loads((racine / "vitrine.toml").read_text(encoding="utf-8"))
    site, projets = conf["site"], conf["projets"]
    if sortie.exists():
        shutil.rmtree(sortie)
    sortie.mkdir(parents=True)
    shutil.copy(racine / "style.css", sortie / "style.css")
    shutil.copytree(racine / "images", sortie / "images")
    if (racine / "demos").exists():
        shutil.copytree(racine / "demos", sortie / "demos")
    (sortie / ".nojekyll").write_text("")

    ecrits = []

    def ecrire(chemin: str, contenu: str):
        f = sortie / chemin
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(contenu, encoding="utf-8")
        ecrits.append(f)

    for lang in site["langues"]:
        t = dict(site[lang], depot=site["depot"], url=site["url"])
        base = "" if lang == "fr" else "en/"  # dossier de la langue
        vers_racine = "" if lang == "fr" else "../"  # de l'accueil vers la racine du site
        autre_base = "en/" if lang == "fr" else ""

        def jumelle(chemin_relatif, profondeur):
            """Lien vers la même page dans l'autre langue, depuis une page à `profondeur` dossiers sous la langue."""
            remonter = "../" * (profondeur + (0 if lang == "fr" else 1))
            return f"{remonter}{autre_base}{chemin_relatif}"

        # Accueil
        cartes = []
        for p in projets:
            tp = p[lang]
            img = ""
            if p.get("image"):
                img = f'<img src="{vers_racine}{esc(p["image"])}" alt="{esc(tp["alt"])}" loading="lazy">'
            cartes.append(f"""<li class="carte">
<a href="projets/{esc(p['slug'])}.html">{img}<h3>{esc(tp['titre'])}</h3></a>
<p>{esc(tp['resume'])}</p>
{_etiquettes(p['techniques'])}
</li>""")
        corps = f"""<section class="intro">
<h1>{esc(t['titre'])}</h1>
<p>{esc(t['accroche'])}</p>
</section>
<section>
<h2>{esc(t['projets'])}</h2>
<ul class="cartes">
{chr(10).join(cartes)}
</ul>
</section>
<section class="ia-lien"><a href="ia.html">{esc(t['ia'])} →</a></section>"""
        ecrire(f"{base}index.html", page(lang=lang, racine=vers_racine, titre=t["titre"], corps=corps,
                                          jumelle=jumelle("index.html", 0), chemin="index.html", textes=t, titre_site=t["titre"]))

        # Comment je travaille avec l'IA
        md = (racine / "contenu" / lang / "ia.md").read_text(encoding="utf-8")
        corps = f'<article><h1>{esc(t["ia"])}</h1>\n{rendre(md)}\n<p><a href="index.html">{esc(t["retour"])}</a></p></article>'
        ecrire(f"{base}ia.html", page(lang=lang, racine=vers_racine, titre=f"{t['ia']} — {t['titre']}", corps=corps,
                                       jumelle=jumelle("ia.html", 0), chemin="ia.html", textes=t, titre_site=t["titre"]))

        # Une page par projet
        for p in projets:
            tp = p[lang]
            md = (racine / "contenu" / lang / "projets" / f"{p['slug']}.md").read_text(encoding="utf-8")
            demo = ""
            if p.get("demo"):
                demo = (f'<p class="demo"><a class="bouton" href="../{vers_racine}{esc(p["demo"])}">{esc(t["demo"])}</a>'
                        f'<br><small>{esc(t["demo_note"])}</small></p>')
            corps = f"""<article>
<p><a href="../index.html">{esc(t['retour'])}</a></p>
<h1>{esc(tp['titre'])}</h1>
<p class="resume">{esc(tp['resume'])}</p>
{_etiquettes(p['techniques'])}
{demo}
{rendre(md)}
<p><a href="../index.html">{esc(t['retour'])}</a></p>
</article>"""
            ecrire(f"{base}projets/{p['slug']}.html",
                   page(lang=lang, racine="../" + vers_racine, titre=f"{tp['titre']} — {t['titre']}", corps=corps,
                        jumelle=jumelle(f"projets/{p['slug']}.html", 1), chemin=f"projets/{p['slug']}.html", textes=t, titre_site=t["titre"]))

        # CV imprimable, depuis les mêmes données
        cv = conf.get("cv", {}).get(lang, {})
        techniques = sorted({x for p in projets for x in p["techniques"]}, key=str.lower)
        lignes_projets = "".join(
            f'<li><strong><a href="projets/{esc(p["slug"])}.html">{esc(p[lang]["titre"])}</a></strong>'
            f' <span class="date">({esc(_mois(p["date"], lang))})</span><br>{esc(p[lang]["resume"])}</li>'
            for p in projets)
        sections = "".join(f"<h2>{esc(sec['titre'])}</h2>\n{rendre(sec['texte'])}" for sec in cv.get("sections", []))
        corps = f"""<article class="cv">
<h1>{esc(t['titre'])}</h1>
<p class="resume">{esc(t['accroche'])}</p>
<p class="pas-imprime"><small>{esc(t['cv_imprimer'])}</small></p>
<h2>{esc(t['projets'])}</h2>
<ul>{lignes_projets}</ul>
<h2>{esc(t['techniques'])}</h2>
{_etiquettes(techniques)}
{sections}
<p class="impression-seulement"><small>{esc(site['url'])}</small></p>
</article>"""
        ecrire(f"{base}cv.html", page(lang=lang, racine=vers_racine, titre=f"CV — {t['titre']}", corps=corps,
                                       jumelle=jumelle("cv.html", 0), chemin="cv.html", textes=t, titre_site=t["titre"]))

        # Flux RSS : un article par projet, liens absolus (exigés par RSS)
        url_langue = site["url"] + base
        articles = "".join(f"""
<item>
<title>{esc(p[lang]['titre'])}</title>
<link>{url_langue}projets/{p['slug']}.html</link>
<guid isPermaLink="true">{url_langue}projets/{p['slug']}.html</guid>
<pubDate>{format_datetime(_date(p['date']))}</pubDate>
<description>{esc(p[lang]['resume'])}</description>
</item>""" for p in sorted(projets, key=lambda p: p["date"], reverse=True))
        ecrire(f"{base}feed.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
<channel>
<title>{esc(t['titre'])}</title>
<link>{url_langue}</link>
<description>{esc(t['accroche'])}</description>
<language>{lang}</language>{articles}
</channel>
</rss>
""")

    copies = [f for d in ("demos",) for f in (sortie / d).rglob("*") if f.is_file()] if (sortie / "demos").exists() else []
    fuites = [f"{f.relative_to(sortie)} → {x}" for f in ecrits + copies for x in confidentialite(f.read_text(encoding="utf-8"))]
    if fuites:
        raise SystemExit("Données privées dans le site, construction refusée :\n" + "\n".join(fuites))
    return ecrits


if __name__ == "__main__":
    racine = Path(__file__).resolve().parent.parent
    sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else racine / "_site"
    pages = construire(racine, sortie)
    print(f"{len(pages)} pages → {sortie}")
