"""Parseur Markdown maison, limité au sous-ensemble utilisé par la vitrine.

Blocs : titres (#), paragraphes, listes (- et 1.), blocs de code (```), citations (>).
En ligne : `code`, **gras**, *italique*, [lien](url), ![image](src).
Tout le texte est échappé : le Markdown ne peut pas injecter de HTML.
"""
import html
import re

_SCHEMAS_OK = ("http://", "https://", "mailto:", "#")


def _url_sure(url: str) -> str:
    url = url.strip()
    if ":" in url.split("/")[0] and not url.startswith(_SCHEMAS_OK):
        return "#"  # javascript:, data:… refusés
    return url


def _attr(texte: str) -> str:
    return html.escape(texte, quote=True)


_EN_LIGNE = re.compile(
    r"`(?P<code>[^`]+)`"
    r"|!\[(?P<alt>[^\]]*)\]\((?P<src>[^)\s]+)\)"
    r"|\[(?P<texte>[^\]]+)\]\((?P<href>[^)\s]+(?:\([^)]*\))?)\)"
    r"|\*\*(?P<gras>.+?)\*\*"
    r"|\*(?P<ital>[^*]+)\*"
)


def en_ligne(texte: str) -> str:
    morceaux, pos = [], 0
    for m in _EN_LIGNE.finditer(texte):
        morceaux.append(html.escape(texte[pos:m.start()], quote=False))
        if m["code"] is not None:
            morceaux.append(f"<code>{html.escape(m['code'], quote=False)}</code>")
        elif m["src"] is not None:
            morceaux.append(f'<img src="{_attr(_url_sure(m["src"]))}" alt="{_attr(m["alt"])}" loading="lazy">')
        elif m["href"] is not None:
            morceaux.append(f'<a href="{_attr(_url_sure(m["href"]))}">{en_ligne(m["texte"])}</a>')
        elif m["gras"] is not None:
            morceaux.append(f"<strong>{en_ligne(m['gras'])}</strong>")
        else:
            morceaux.append(f"<em>{en_ligne(m['ital'])}</em>")
        pos = m.end()
    morceaux.append(html.escape(texte[pos:], quote=False))
    return "".join(morceaux)


_TITRE = re.compile(r"^(#{1,6})\s+(.*)$")
_PUCE = re.compile(r"^[-*]\s+(.*)$")
_NUM = re.compile(r"^\d+[.)]\s+(.*)$")


def rendre(md: str) -> str:
    lignes = md.replace("\r\n", "\n").split("\n")
    blocs, i = [], 0
    while i < len(lignes):
        ligne = lignes[i]
        if not ligne.strip():
            i += 1
            continue
        if ligne.startswith("```"):
            langue = ligne[3:].strip()
            code = []
            i += 1
            while i < len(lignes) and not lignes[i].startswith("```"):
                code.append(lignes[i])
                i += 1
            i += 1  # fermeture
            classe = f' class="langue-{_attr(langue)}"' if langue else ""
            blocs.append(f"<pre><code{classe}>{html.escape(chr(10).join(code), quote=False)}</code></pre>")
            continue
        m = _TITRE.match(ligne)
        if m:
            n = len(m[1])
            blocs.append(f"<h{n}>{en_ligne(m[2].strip())}</h{n}>")
            i += 1
            continue
        for motif, balise in ((_PUCE, "ul"), (_NUM, "ol")):
            if motif.match(ligne):
                items = []
                while i < len(lignes) and motif.match(lignes[i]):
                    items.append(f"<li>{en_ligne(motif.match(lignes[i])[1])}</li>")
                    i += 1
                blocs.append(f"<{balise}>\n" + "\n".join(items) + f"\n</{balise}>")
                break
        else:
            if ligne.startswith(">"):
                cit = []
                while i < len(lignes) and lignes[i].startswith(">"):
                    cit.append(lignes[i][1:].lstrip())
                    i += 1
                blocs.append(f"<blockquote>{rendre(chr(10).join(cit))}</blockquote>")
                continue
            para = []
            while i < len(lignes) and lignes[i].strip() and not _est_debut_de_bloc(lignes[i]):
                para.append(lignes[i])
                i += 1
            blocs.append(f"<p>{en_ligne(chr(10).join(para))}</p>")
    return "\n".join(blocs)


def _est_debut_de_bloc(ligne: str) -> bool:
    return bool(ligne.startswith(("```", ">")) or _TITRE.match(ligne) or _PUCE.match(ligne) or _NUM.match(ligne))
