import unittest
from vitrine.markdown import rendre


class TestMarkdown(unittest.TestCase):
    def test_titres(self):
        self.assertEqual(rendre("# Un"), "<h1>Un</h1>")
        self.assertEqual(rendre("### Trois"), "<h3>Trois</h3>")

    def test_paragraphes_separes_par_ligne_vide(self):
        self.assertEqual(rendre("a\nb\n\nc"), "<p>a\nb</p>\n<p>c</p>")

    def test_gras_italique_code(self):
        self.assertEqual(rendre("**g** et *i* et `x<y`"),
                         "<p><strong>g</strong> et <em>i</em> et <code>x&lt;y</code></p>")

    def test_echappe_le_html(self):
        self.assertEqual(rendre("<script>alert(1)</script> & co"),
                         "<p>&lt;script&gt;alert(1)&lt;/script&gt; &amp; co</p>")

    def test_pas_de_mise_en_forme_dans_le_code(self):
        self.assertEqual(rendre("`**pas gras**`"), "<p><code>**pas gras**</code></p>")

    def test_lien(self):
        self.assertEqual(rendre("voir [la doc](https://ex.be/a?b=1&c=2)"),
                         '<p>voir <a href="https://ex.be/a?b=1&amp;c=2">la doc</a></p>')

    def test_lien_javascript_refuse(self):
        self.assertNotIn("javascript:", rendre("[x](javascript:alert(1))"))

    def test_image(self):
        self.assertEqual(rendre('![Une carte](images/c.png)'),
                         '<p><img src="images/c.png" alt="Une carte" loading="lazy"></p>')

    def test_liste_a_puces(self):
        self.assertEqual(rendre("- un\n- **deux**"), "<ul>\n<li>un</li>\n<li><strong>deux</strong></li>\n</ul>")

    def test_liste_numerotee(self):
        self.assertEqual(rendre("1. a\n2. b"), "<ol>\n<li>a</li>\n<li>b</li>\n</ol>")

    def test_bloc_de_code(self):
        self.assertEqual(rendre("```python\nx = '<a>'\n\ny\n```"),
                         '<pre><code class="langue-python">x = \'&lt;a&gt;\'\n\ny</code></pre>')

    def test_document_mixte(self):
        md = "## Titre\n\nTexte.\n\n- a\n- b\n\nFin."
        self.assertEqual(rendre(md), "<h2>Titre</h2>\n<p>Texte.</p>\n<ul>\n<li>a</li>\n<li>b</li>\n</ul>\n<p>Fin.</p>")

    def test_citation(self):
        self.assertEqual(rendre("> à retenir"), "<blockquote><p>à retenir</p></blockquote>")


if __name__ == "__main__":
    unittest.main()
