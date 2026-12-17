"""Parcours /atelier:verif : accueil → un projet → page IA → anglais."""
def parcours(page, theme, capture):
    capture("accueil-bas") if page.evaluate("window.scrollTo(0, document.body.scrollHeight)") is None else None
    page.click("text=La Tournée")
    capture("projet-tournee")
    page.goto(page.url.replace("tournee.html", "majordome.html"))
    page.evaluate("window.scrollTo(0, 900)")
    capture("projet-majordome")
    page.click("nav >> text=English")
    capture("en-majordome")
    page.click("nav >> text=How I work with AI")
    capture("en-ia")
