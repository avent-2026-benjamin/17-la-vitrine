import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from vitrine.generer import construire, confidentialite

RACINE = Path(__file__).resolve().parent.parent


class Liens(HTMLParser):
    def __init__(self):
        super().__init__()
        self.liens, self.images, self.html_lang, self.meta = [], [], None, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.html_lang = a.get("lang")
        if tag == "a" and "href" in a:
            self.liens.append(a["href"])
        if tag == "link" and "href" in a:
            self.liens.append(a["href"])
        if tag == "img":
            self.images.append(a)
        if tag == "meta":
            self.meta.append(a)


def analyser(fichier):
    p = Liens()
    p.feed(fichier.read_text(encoding="utf-8"))
    return p


class TestSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.sortie = Path(cls.tmp.name) / "_site"
        construire(RACINE, cls.sortie)
        cls.pages = sorted(cls.sortie.rglob("*.html"))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_pages_attendues(self):
        for chemin in ["index.html", "ia.html", "en/index.html", "en/ia.html"]:
            self.assertTrue((self.sortie / chemin).exists(), chemin)
        projets_fr = list((self.sortie / "projets").glob("*.html"))
        projets_en = list((self.sortie / "en" / "projets").glob("*.html"))
        self.assertGreaterEqual(len(projets_fr), 3)
        self.assertEqual(len(projets_fr), len(projets_en))

    def test_aucun_lien_absolu_interne(self):
        # Sous https://<compte>.github.io/vitrine/, un lien "/x" sortirait du site.
        for page in self.pages:
            for lien in analyser(page).liens:
                self.assertFalse(lien.startswith("/"), f"{page.name}: {lien}")

    def test_tous_les_liens_internes_existent(self):
        for page in self.pages:
            p = analyser(page)
            cibles = p.liens + [i["src"] for i in p.images]
            for lien in cibles:
                if re.match(r"^(https?:|mailto:|#)", lien):
                    continue
                cible = (page.parent / lien.split("#")[0]).resolve()
                if lien.endswith("/") or lien in ("", "."):
                    cible = cible / "index.html"
                self.assertTrue(cible.exists(), f"{page.relative_to(self.sortie)} → {lien}")

    def test_images_avec_texte_alternatif(self):
        for page in self.pages:
            for img in analyser(page).images:
                self.assertTrue(img.get("alt", "").strip(), f"{page.name}: {img.get('src')}")

    def test_langue_et_viewport(self):
        for page in self.pages:
            p = analyser(page)
            attendu = "en" if "en" in page.relative_to(self.sortie).parts[:1] else "fr"
            self.assertEqual(p.html_lang, attendu, page)
            self.assertTrue(any(m.get("name") == "viewport" for m in p.meta), page)

    def test_bascule_de_langue_vers_la_page_jumelle(self):
        html = (self.sortie / "projets").glob("*.html").__next__()
        jumelle = self.sortie / "en" / "projets" / html.name
        self.assertIn(f'hreflang="en" href="../en/projets/{html.name}"', html.read_text(encoding="utf-8"))
        self.assertIn(f'hreflang="fr" href="../../projets/{html.name}"', jumelle.read_text(encoding="utf-8"))

    def test_pas_de_javascript(self):
        # Spécification V2 : seules les démos jouables (demos/) ont du JavaScript.
        for page in self.pages:
            if "demos" in page.relative_to(self.sortie).parts:
                continue
            self.assertNotIn("<script", page.read_text(encoding="utf-8"), page)

    def test_site_leger(self):
        total = sum(f.stat().st_size for f in self.sortie.rglob("*") if f.is_file())
        self.assertLess(total, 3_000_000)
        for f in self.sortie.rglob("*"):
            if f.is_file():
                self.assertLess(f.stat().st_size, 400_000, f.name)

    def test_aucune_donnee_privee_dans_le_site(self):
        for f in self.sortie.rglob("*"):
            if f.suffix in (".html", ".css", ".txt", ".xml"):
                self.assertEqual(confidentialite(f.read_text(encoding="utf-8")), [], f.name)


class TestConfidentialite(unittest.TestCase):
    def test_detecte_les_fuites(self):
        for texte in ["écris à moi@exemple.be", "BE68 5390 0754 7034", "appelle le 0475 12 34 56",
                      "+32 475 12 34 56", "jeton ghp_abcdefghijklmnopqrstuvwxyz0123456789",
                      "sk-ant-api03-abcdefghij"]:
            self.assertNotEqual(confidentialite(texte), [], texte)

    def test_mot_interdit_par_empreinte(self):
        import hashlib
        interdits = {hashlib.sha256(b"zorglub").hexdigest()}
        self.assertNotEqual(confidentialite("Benjamin Zorglub", interdits), [])
        self.assertEqual(confidentialite("Benjamin", interdits), [])

    def test_url_de_police_n_est_pas_un_email(self):
        self.assertEqual(confidentialite("family=Plex:opsz,wght@12..96,600"), [])

    def test_laisse_passer_le_texte_normal(self):
        self.assertEqual(confidentialite("Benjamin, développeur en Belgique. 3-opt, 52 villes, 2026-12-17."), [])


if __name__ == "__main__":
    unittest.main()


class TestPistesV2(unittest.TestCase):
    """V2 : démo jouable, CV imprimable, flux RSS."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.sortie = Path(cls.tmp.name) / "_site"
        construire(RACINE, cls.sortie)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_demo_tournee_publiee_et_liee(self):
        self.assertTrue((self.sortie / "demos" / "tournee.html").exists())
        for page in ["projets/tournee.html", "en/projets/tournee.html"]:
            p = analyser(self.sortie / page)
            self.assertTrue(any(l.endswith("demos/tournee.html") for l in p.liens), page)

    def test_cv_imprimable_dans_les_deux_langues(self):
        for page, accueil in [("cv.html", "index.html"), ("en/cv.html", "en/index.html")]:
            html = (self.sortie / page).read_text(encoding="utf-8")
            self.assertIn("@media print", (self.sortie / "style.css").read_text(encoding="utf-8"))
            for p in ["La Tournée", "Lecteur de Tickets", "Majordome"] if page == "cv.html" else ["The Round", "Receipt Reader", "Butler"]:
                self.assertIn(p, html, page)
            self.assertIn("cv.html", "".join(analyser(self.sortie / accueil).liens), accueil)

    def test_flux_rss_valide_avec_un_article_par_projet(self):
        import xml.etree.ElementTree as ET
        for flux, base in [("feed.xml", ""), ("en/feed.xml", "en/")]:
            canal = ET.parse(self.sortie / flux).getroot().find("channel")
            articles = canal.findall("item")
            self.assertEqual(len(articles), 3, flux)
            for a in articles:
                lien = a.findtext("link")
                self.assertTrue(lien.startswith("https://"), lien)
                self.assertIn(f"/{base}projets/", lien)
                self.assertTrue(a.findtext("pubDate"))
                self.assertTrue(a.findtext("guid"))
            html = (self.sortie / base / "index.html").read_text(encoding="utf-8")
            self.assertIn('type="application/rss+xml" href="feed.xml"', html)
