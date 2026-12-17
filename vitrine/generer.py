"""Générateur de la vitrine : vitrine.toml + contenu/ + images/ → _site/ (HTML/CSS, sans JS).

Usage : python3 -m vitrine.generer [sortie]   (par défaut : _site)
Tous les liens sont relatifs : le site marche sous https://<compte>.github.io/<dépôt>/.
"""
import hashlib
import html
import re
import shutil
import sys
import tomllib
from pathlib import Path

from vitrine.markdown import rendre

# --- Confidentialité -------------------------------------------------------
_FUITES = {
    "e-mail": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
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


# --- Gabarit ---------------------------------------------------------------
def esc(t: str) -> str:
    return html.escape(t, quote=True)


def page(*, lang, racine, titre, corps, jumelle, textes, titre_site):
    autre = "en" if lang == "fr" else "fr"
    libelle_autre = "English" if autre == "en" else "Français"
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titre)}</title>
<meta name="description" content="{esc(textes['accroche'])}">
<link rel="icon" href="{racine}images/icone.svg" type="image/svg+xml">
<link rel="stylesheet" href="{racine}style.css">
<link rel="alternate" hreflang="{autre}" href="{jumelle}">
</head>
<body>
<header class="haut">
<a class="marque" href="{racine}{'en/' if lang == 'en' else ''}index.html">{esc(titre_site)}</a>
<nav>
<a href="{racine}{'en/' if lang == 'en' else ''}ia.html">{esc(textes['ia'])}</a>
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
    (sortie / ".nojekyll").write_text("")

    ecrits = []

    def ecrire(chemin: str, contenu: str):
        f = sortie / chemin
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(contenu, encoding="utf-8")
        ecrits.append(f)

    for lang in site["langues"]:
        t = dict(site[lang], depot=site["depot"])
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
                                          jumelle=jumelle("index.html", 0), textes=t, titre_site=t["titre"]))

        # Comment je travaille avec l'IA
        md = (racine / "contenu" / lang / "ia.md").read_text(encoding="utf-8")
        corps = f'<article><h1>{esc(t["ia"])}</h1>\n{rendre(md)}\n<p><a href="index.html">{esc(t["retour"])}</a></p></article>'
        ecrire(f"{base}ia.html", page(lang=lang, racine=vers_racine, titre=f"{t['ia']} — {t['titre']}", corps=corps,
                                       jumelle=jumelle("ia.html", 0), textes=t, titre_site=t["titre"]))

        # Une page par projet
        for p in projets:
            tp = p[lang]
            md = (racine / "contenu" / lang / "projets" / f"{p['slug']}.md").read_text(encoding="utf-8")
            corps = f"""<article>
<p><a href="../index.html">{esc(t['retour'])}</a></p>
<h1>{esc(tp['titre'])}</h1>
<p class="resume">{esc(tp['resume'])}</p>
{_etiquettes(p['techniques'])}
{rendre(md)}
<p><a href="../index.html">{esc(t['retour'])}</a></p>
</article>"""
            ecrire(f"{base}projets/{p['slug']}.html",
                   page(lang=lang, racine="../" + vers_racine, titre=f"{tp['titre']} — {t['titre']}", corps=corps,
                        jumelle=jumelle(f"projets/{p['slug']}.html", 1), textes=t, titre_site=t["titre"]))

    fuites = [f"{f.relative_to(sortie)} → {x}" for f in ecrits for x in confidentialite(f.read_text(encoding="utf-8"))]
    if fuites:
        raise SystemExit("Données privées dans le site, construction refusée :\n" + "\n".join(fuites))
    return ecrits


if __name__ == "__main__":
    racine = Path(__file__).resolve().parent.parent
    sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else racine / "_site"
    pages = construire(racine, sortie)
    print(f"{len(pages)} pages → {sortie}")
