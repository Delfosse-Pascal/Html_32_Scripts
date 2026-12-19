# -*- coding: utf-8 -*-
"""Générateur du site « La Planche à tracer — 36 outils CSS, HTML et JavaScript ».

Relance (depuis n'importe où) :  python _site\\generer.py   [--sans-capture]
Requis : Python 3.12 + Pillow ; ffmpeg/ffprobe (PATH ou emplacement connu) ; Node 22+ et Chrome (captures des outils et apercu.jpg ; facultatifs).

Le tiroir contient 36 outils Web autonomes rangés dans 32_Scripts/<outil>/ (une page d'entrée .html + favicon, polices locales,
notifications.js), déjà en français, et un dossier musique/ de 9 MP3. Ce générateur construit le PORTAIL : accueil (constellation,
cases, copeaux), une fiche par outil (capture, mode d'emploi, état hors-ligne mesuré, ▶ Lancer, code sous le capot), une page par
famille (7 mises en page en rotation avec la galerie), la grande vitrine des captures (carrousel 3D), la page musique et le lecteur
en fenêtre, la recherche Ctrl+K. Les originaux ne sont jamais modifiés : tout va dans pages/ et _site/.
"""
import datetime
import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import medias as MED  # noqa: E402
from medias import cle_naturelle, slug  # noqa: E402

SITE, RACINE = MED.SITE, MED.RACINE
PAGES = os.path.join(RACINE, "pages")
ID_SITE = os.path.basename(RACINE)
TITRE_SITE = "La Planche à tracer"
SOUS_TITRE_SITE = "36 outils CSS, HTML et JavaScript, hors-ligne"


def trouver_bureau():
    for b in (os.path.join(os.path.expanduser("~"), "Desktop"), os.path.join(os.path.expanduser("~"), "OneDrive", "Desktop"),
              os.path.join(os.path.expanduser("~"), "Bureau")):
        if os.path.isdir(os.path.join(b, "11111111", "_Bibliotheque_Sites")):
            return b
    return os.path.join(os.path.expanduser("~"), "Desktop")


BUREAU = trouver_bureau()
BIBLIO = os.path.join(BUREAU, "11111111", "_Bibliotheque_Sites")
PAR_PAGE = 50

FAMILLES = [  # (clé, nom, icône) — emoji présents dans Segoe UI Emoji de Windows 10
    ("couleurs", "Couleurs & dégradés", "🎨"),
    ("ombres", "Ombres, lumière & matières", "💡"),
    ("formes", "Formes & composants", "◆"),
    ("mouvement", "Mouvement & animation", "🎞"),
    ("mise-en-page", "Mise en page & typographie", "📐"),
    ("code", "Atelier du code : minifier, valider, convertir", "🛠"),
]
NOM_FAMILLE = {k: n for k, n, _ in FAMILLES}
ICONE_FAMILLE = {k: i for k, _, i in FAMILLES}

# Titres lisibles des outils (clé = nom du dossier) : (titre, famille, « Comment s'en servir ? »). La description vient de la
# balise <meta name="description"> de la page d'entrée (déjà en français).
TITRES = {
    "animations": ("Animations CSS (keyframes)", "mouvement", "Choisissez un préréglage (fondu, glissement, rebond, secousse…), réglez durée, courbe et délai, puis copiez le bloc @keyframes et la propriété animation."),
    "border-radius": ("Coins arrondis (border-radius)", "formes", "Réglez chaque coin séparément ou ensemble, jusqu’aux formes organiques asymétriques ; la valeur abrégée se met à jour en direct."),
    "box-shadow": ("Ombres portées (box-shadow)", "ombres", "Réglez décalage, flou, étalement et couleur, essayez l’ombre intérieure (inset), puis copiez le CSS."),
    "button-generator": ("Générateur de boutons", "formes", "Partez d’un style, changez couleurs, bordure, ombre et effet au survol : le HTML et le CSS du bouton sont prêts à coller."),
    "clip-path": ("Découpes (clip-path)", "formes", "Choisissez polygon, circle, ellipse ou inset, ajustez la forme sur l’aperçu ou partez d’un exemple, puis copiez la valeur."),
    "color-palette": ("Palette de couleurs", "couleurs", "Entrez une couleur hexadécimale : l’outil calcule nuances, teintes et harmonies et les livre en variables CSS (--color-500…)."),
    "css-filter": ("Filtres CSS", "ombres", "Bougez les réglages flou, luminosité, contraste, niveaux de gris, teinte, saturation et sépia sur l’image d’essai, puis copiez filter."),
    "css-loader": ("Indicateurs de chargement", "mouvement", "Choisissez une roue, des points ou une barre, ajustez couleurs et vitesse, puis copiez le HTML et le CSS (sans JavaScript)."),
    "css-minifier": ("Minificateur CSS", "code", "Collez votre feuille de style : « Minifier » la compresse, « Formater » la rend lisible."),
    "css-pattern": ("Motifs d’arrière-plan", "couleurs", "Choisissez points, grille, rayures, damier ou zigzag, réglez taille et couleurs : le motif est fait de dégradés CSS, sans image."),
    "css-tooltip": ("Infobulles CSS", "formes", "Choisissez la direction (haut, bas, gauche, droite) et l’un des 5 styles, survolez l’aperçu pour tester, puis copiez le CSS pur."),
    "css-transform": ("Transformations (transform)", "mouvement", "Combinez rotation, échelle, inclinaison, translation et perspective 3D ; la chaîne transform se construit sous vos yeux."),
    "css-transition": ("Transitions CSS", "mouvement", "Réglez propriété, durée, courbe et délai, survolez l’aperçu, puis parcourez le guide et ses 10 exemples concrets."),
    "css-triangle": ("Triangles CSS", "formes", "Choisissez l’une des 8 directions, la taille et la couleur : l’outil donne la version « astuce des bordures » et la version clip-path."),
    "css-validator": ("Validateur CSS", "code", "Collez du CSS et lancez la vérification : chaque problème est listé avec son numéro de ligne et une correction proposée."),
    "cubic-bezier": ("Courbes d’accélération (cubic-bezier)", "mouvement", "Déplacez les deux poignées de la courbe ou partez d’un des 10 préréglages (spring, bounce, expo…), puis copiez la valeur."),
    "drop-shadow": ("Ombres découpées (drop-shadow)", "ombres", "Réglez flou, étalement, couleur et décalage ; filter: drop-shadow() suit la forme réelle des images transparentes et du texte."),
    "flexbox": ("Flexbox", "mise-en-page", "Changez direction, justify-content, align-items, retour à la ligne et espacement : les boîtes de l’aperçu se rangent en direct."),
    "fluid-typography": ("Typographie fluide (clamp)", "mise-en-page", "Indiquez les tailles de police minimale et maximale et les largeurs d’écran : l’outil calcule la formule clamp() correspondante."),
    "glassmorphism": ("Verre dépoli (glassmorphism)", "ombres", "Réglez flou, transparence, bordure et arrière-plan : la carte de verre se met à jour et le code backdrop-filter est prêt."),
    "gradient": ("Dégradés CSS", "couleurs", "Ajoutez des points de couleur, choisissez linéaire, radial ou conique, l’angle et la position, puis copiez le background-image."),
    "gradient-border": ("Bordures dégradées", "couleurs", "Choisissez couleurs, épaisseur et méthode (border-image ou background-clip), en version statique, animée ou lumineuse."),
    "gradient-text": ("Texte en dégradé", "couleurs", "Choisissez couleurs, angle et style : l’outil produit le CSS background-clip:text, préfixe -webkit- compris."),
    "grid-generator": ("Grille CSS (grid)", "mise-en-page", "Définissez colonnes, rangées, espacements et zones : le code grid-template-columns et grid-template-rows se génère aussitôt."),
    "html-minifier": ("Formateur et minificateur HTML", "code", "Collez du HTML : « Formater » le réindente proprement, « Minifier » retire espaces et commentaires pour l’alléger."),
    "html-validator": ("Validateur HTML", "code", "Collez votre page : balises non fermées, attributs alt ou lang manquants et soucis d’accessibilité sont expliqués ligne par ligne."),
    "html-viewer": ("Visualiseur HTML", "code", "Collez du code ou ouvrez un fichier .html : l’aperçu s’affiche aussitôt, en taille ordinateur, tablette ou mobile."),
    "js-minifier": ("Minificateur JavaScript", "code", "Collez un script : « Minifier » le compresse, « Formater » remet en forme un code minifié pour pouvoir le lire."),
    "js-validator": ("Validateur JavaScript", "code", "Collez du JavaScript : erreurs de syntaxe, == au lieu de ===, console ou debugger oubliés, eval() et innerHTML risqués sont signalés avec leur ligne."),
    "json-minifier": ("Minificateur JSON", "code", "Collez du JSON : la syntaxe est vérifiée automatiquement, puis vous le compressez ou l’embellissez."),
    "neon-text": ("Texte néon", "ombres", "Choisissez la couleur, l’intensité de la lueur et l’animation : copiez les text-shadow de votre enseigne lumineuse."),
    "neumorphism": ("Neumorphisme (soft UI)", "ombres", "Réglez couleur, distance de l’ombre, flou et intensité : la carte en relief doux et son box-shadow apparaissent."),
    "scrollbar": ("Barres de défilement", "formes", "Partez d’un des 10 préréglages ou réglez couleurs et dimensions : le CSS couvre ::-webkit-scrollbar (Chrome, Edge) et scrollbar-color (Firefox)."),
    "scss-converter": ("Convertisseur SCSS ↔ CSS", "code", "Collez du SCSS (variables, imbrication, mixins) pour obtenir le CSS, ou faites l’inverse ; tout se passe dans le navigateur."),
    "tailwind-converter": ("Convertisseur Tailwind → CSS", "code", "Collez du HTML avec des classes Tailwind : l’outil donne les propriétés CSS standard équivalentes."),
    "text-shadow": ("Ombres de texte (text-shadow)", "ombres", "Réglez décalage, flou et couleur, partez des exemples lumineux, néon, contour ou 3D, puis copiez le CSS."),
}
assert all(f in NOM_FAMILLE for _, f, _ in TITRES.values())


def meta_description(abs_html):
    """Description de la page d'entrée (balise meta, déjà en français)."""
    try:
        t = open(abs_html, encoding="utf-8", errors="replace").read(20000)
    except OSError:
        return ""
    m = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', t, re.I)
    return html.unescape(m.group(1)).strip() if m else ""


POLICES = [
    ["Calligraphie", "'Segoe Script','Brush Script MT',cursive"],
    ["Georgia", "Georgia,'Times New Roman',serif"],
    ["Segoe UI", "'Segoe UI',system-ui,sans-serif"],
    ["Cambria", "Cambria,Georgia,serif"],
    ["Palatino Linotype", "'Palatino Linotype',Palatino,serif"],
    ["Trebuchet MS", "'Trebuchet MS',sans-serif"],
    ["Garamond", "Garamond,'Times New Roman',serif"],
    ["Verdana", "Verdana,Geneva,sans-serif"],
    ["Consolas", "Consolas,'Courier New',monospace"],
]
DISPOSITIONS = ["grille", "masonry", "pellicule", "mosaique", "decalee", "serree", "carrousel"]

UNIVERS = "planche à tracer de l'architecte du Web : papier cyanotype, règle graduée, courbes de Bézier, nuancier"
CURSEUR = {
    "forme": "plume vectorielle de Bézier 26 px (bec fendu bleu de plan avec œil, corps jaune surligneur) pointée en haut à gauche, qui s'incline selon la vitesse",
    "centre": "point d'ancrage carré 7 px craie #f2f7ff cerné de bleu de plan #0e3a66 et d'un liseré craie, qui grossit en jaune au clic",
    "couleur": "bleu de plan #0e3a66 + rouge correcteur #c2261c + jaune surligneur #ffd43b + violet de Bézier #3a2fb0 ; sur fond sombre cyan calque #7fdcff, jaune #ffd43b, corail #ff8a7a",
    "trainee": "tracé vectoriel lissé (courbes quadratiques par les milieux) jalonné d'un point d'ancrage carré tous les 64 px, poignées de tangente sur le dernier, qui passe en pointillés puis s'efface (canvas, 160 max)",
    "survol": "cadre de sélection à 8 poignées collé à l'élément survolé + signe « + » sur la plume + cote de mesure (Ouvrir, Lancer, Voir, Écouter, Déplier · largeur × hauteur) ; viseur de recadrage (4 repères de coupe et croix) sur les images ; caret en I à empattements sur les champs",
    "clic": "rectangle de sélection en pointillés à 8 poignées qui s'ouvre + gerbe de 8 à 14 confettis géométriques (carrés, ronds, triangles, losanges, pilules) aux couleurs du nuancier",
}


# ---------------------------------------------------------------- utilitaires
def e(s):
    return html.escape(str(s), quote=True)


def url(chemin):
    """Chemin relatif → URL encodée (espaces, accents, parenthèses)."""
    return "/".join(quote(p) for p in chemin.replace("\\", "/").split("/"))


def poids(o):
    for u, d in (("Go", 1 << 30), ("Mo", 1 << 20), ("Ko", 1 << 10)):
        if o >= d:
            return f"{o / d:.1f} {u}".replace(".", ",")
    return f"{o} o"


def mmss(s):
    s = int(round(s or 0))
    return f"{s // 3600}:{s // 60 % 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def nombre(n):
    return f"{n:,}".replace(",", " ")


def pluriel(n, mot, mots=None):
    return f"{nombre(n)} {mot if n < 2 else (mots or mot + 's')}"


def ecrire(chemin, contenu):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(contenu)


def relatif(cible, depuis_dossier):
    return os.path.relpath(cible, depuis_dossier).replace("\\", "/")


def vers_bureau(cible, depuis_dossier):
    """Lien vers un fichier du Bureau : relatif si possible, sinon URL file:/// absolue (autre lecteur que C:)."""
    try:
        return url(relatif(cible, depuis_dossier))
    except ValueError:
        return Path(cible).as_uri()


def lien(rel_racine, depuis=PAGES):
    """Chemin relatif à la racine du site → URL relative depuis le dossier d'une page."""
    return url(relatif(os.path.join(RACINE, rel_racine), depuis))


assert url("a b/(1).mp3") == "a%20b/%281%29.mp3" and mmss(3725) == "1:02:05" and pluriel(1, "fichier") == "1 fichier"
assert pluriel(2, "morceau", "morceaux") == "2 morceaux" and poids(1536) == "1,5 Ko"


# ---------------------------------------------------------------- code coloré (à la génération, sans bibliothèque)
MOTIFS = {
    "xml": re.compile(r"(?P<com><!--.*?-->)|(?P<bal></?[A-Za-z][\w:.-]*|/?>)|(?P<att>[\w:@.-]+(?==))|(?P<chn>\"[^\"]*\"|'[^']*')", re.S),
    "css": re.compile(r"(?P<com>/\*.*?\*/)|(?P<chn>\"[^\"\n]*\"|'[^'\n]*')|(?P<att>(?<![\w-])[a-z-]+(?=\s*:[^:{]*[;}]))|(?P<nbr>-?\b\d+(?:\.\d+)?(?:px|em|rem|%|vh|vw|s|ms|deg)?\b)|(?P<bal>@[a-z-]+)", re.S),
    "js": re.compile(r"(?P<com>//[^\n]*|/\*.*?\*/)|(?P<chn>\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`)|"
                     r"(?P<mot>\b(?:var|let|const|function|return|if|else|for|while|new|this|true|false|null|undefined|typeof|class|"
                     r"import|from|export|async|await|of|in)\b)|(?P<nbr>\b\d+(?:\.\d+)?\b)", re.S),
}


def colorer(code, langage):
    motif = MOTIFS.get(langage)
    if not motif:
        return html.escape(code)
    out, pos = [], 0
    for m in motif.finditer(code):
        out.append(html.escape(code[pos:m.start()]))
        out.append(f'<span class="k-{m.lastgroup}">{html.escape(m.group())}</span>')
        pos = m.end()
    return "".join(out) + html.escape(code[pos:])


_t = colorer('<a href="x">', "xml")
assert 'class="k-bal">&lt;a<' in _t and 'class="k-att">href<' in _t and 'class="k-chn">&quot;x&quot;<' in _t
assert 'class="k-mot">var<' in colorer("var a = 1; // c", "js")
assert 'class="k-att">color<' in colorer("a{color:red}", "css") and 'class="k-com">' in colorer("/* x */", "css")


def extrait(abs_f, lignes=60, largeur=150):
    """Premières lignes d'un fichier texte, lignes trop longues coupées → (texte, nb de lignes en tout, minifié ?)."""
    try:
        txt = open(abs_f, encoding="utf-8", errors="replace").read()
    except OSError:
        return "", 0, False
    ls = txt.replace("\r\n", "\n").replace("\t", "  ").split("\n")
    minifie = len(txt) > 2000 and len(txt) / max(1, len(ls)) > 300
    out = [l if len(l) <= largeur else l[:largeur] + " …" for l in ls[:lignes]]
    return "\n".join(out).rstrip(), len(ls), minifie


def blocs_en_ligne(abs_html):
    """Page autonome : (début du <main>, plus gros <style>, plus gros <script> en ligne hors JSON-LD) — textes bruts."""
    try:
        return blocs_texte(open(abs_html, encoding="utf-8", errors="replace").read())
    except OSError:
        return "", "", ""


def blocs_texte(t):
    i = t.find("<main")
    corps = t[i:] if i >= 0 else t
    styles = re.findall(r"<style[^>]*>(.*?)</style>", t, re.S | re.I)
    scripts = [m.group(2) for m in re.finditer(r'<script(?![^>]*\b(?:src=|type="application/ld\+json"))([^>]*)>(.*?)</script>', t, re.S | re.I)]
    gros = lambda l: max(l, key=len).strip("\n") if l else ""
    return corps, gros(styles), gros(scripts)


_c, _s, _j = blocs_texte('<style>a{}</style><script type="application/ld+json">{"x":1}</script><script>var a=1;</script><main>m</main>')
assert _c.startswith("<main>") and _s == "a{}" and _j == "var a=1;"


def lignes(txt, n=40, largeur=150):
    """Premières lignes d'un texte, lignes trop longues coupées → (extrait, nb de lignes en tout)."""
    ls = txt.replace("\r\n", "\n").replace("\t", "  ").split("\n")
    return "\n".join(l if len(l) <= largeur else l[:largeur] + " …" for l in ls[:n]).rstrip(), len(ls)


# ---------------------------------------------------------------- gabarits
def tete(dossier_page, titre, page, lecteur=None, description=""):
    racine = relatif(RACINE, dossier_page) + "/" if dossier_page != RACINE else "./"
    bureau = vers_bureau(BUREAU, dossier_page).rstrip("/") + "/"
    polices = json.dumps(POLICES, ensure_ascii=False)
    attr = f' data-lecteur="{lecteur}"' if lecteur else ""
    sites = vers_bureau(os.path.join(BIBLIO, "sites.js"), dossier_page)
    return racine, f"""<!DOCTYPE html>
<html lang="fr" data-racine="{racine}" data-bureau="{bureau}" data-page="{page}"{attr}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titre)}</title>
<meta name="description" content="{e(description or titre)}">
<script>
window.POLICES={polices};
(function(){{var d=document.documentElement,t=null,p=null;try{{t=localStorage.getItem('theme');p=localStorage.getItem('police')}}catch(x){{}}
if(!t)t=(window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches)?'sombre':'clair';d.setAttribute('data-theme',t);
for(var i=0;i<POLICES.length;i++)if(POLICES[i][0]===p)d.style.setProperty('--police',POLICES[i][1]);}})();
</script>
<link rel="canonical" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.png" type="image/png">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.ico" type="image/x-icon">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/style.css">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/basedusite.css">
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/script.js" defer></script>
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/menu.js" defer></script>
<!-- Nos fichiers APRÈS les externes : ils ont le dernier mot -->
<link rel="stylesheet" href="{racine}_site/site.css">
<script src="{sites}" defer></script>
<script src="{racine}_site/donnees.js" defer></script>
<script src="{racine}_site/site.js" defer></script>
<script src="{racine}_site/effets.js" defer></script>
"""


def barres(racine):
    return f"""<nav class="social-menu" aria-label="Réseaux sociaux">
  <ul>
    <li><a href="https://fr.pinterest.com/pascal509/mes-tableaux-tous-genre/" target="_blank" rel="noopener">Pinterest</a></li>
    <li><a href="https://www.flickr.com/photos/delfossepascal" target="_blank" rel="noopener">Flickr</a></li>
    <li><a href="https://www.tumblr.com/lestoilesdepascal" target="_blank" rel="noopener">Tumblr</a></li>
    <li><a href="https://x.com/PascalDelfossee" target="_blank" rel="noopener">X</a></li>
    <li><a href="https://www.youtube.com/c/DelfossePascal" target="_blank" rel="noopener">YouTube</a></li>
  </ul>
</nav>
<header class="toolbar">
  {'<button id="btn-musique" type="button">♫ Musique</button>' if AVEC_AUDIO else ''}
  <button id="btn-police" type="button">Aa Calligraphie</button>
  <a id="btn-accueil" href="{racine}index.html">⌂ Accueil</a>
  <button id="btn-themes" type="button" aria-expanded="false" aria-controls="panneau-themes">◐ Thèmes</button>
  <div id="panneau-themes" hidden></div>
</header>
"""


def entete(titre, sous_titre):
    return f"""<section class="entete">
  <h1>{e(titre)}</h1>
  <p class="sous-titre">{e(sous_titre)}</p>
  <div class="trait-bezier" aria-hidden="true"><svg viewBox="0 0 560 48" width="560" height="48">
    <path class="poignee" d="M10 40H190M550 8H370"/><circle class="ctrl" cx="190" cy="40" r="5"/><circle class="ctrl" cx="370" cy="8" r="5"/>
    <path class="courbe" pathLength="1" d="M10 40C190 40 370 8 550 8"/>
    <rect class="ancre" x="5" y="35" width="10" height="10"/><rect class="ancre" x="545" y="3" width="10" height="10"/></svg></div>
</section>
"""


def fin_page():
    return "</main>\n</body>\n</html>\n"


def nom_page(base, n):
    return f"{base}.html" if n == 1 else f"{base}-{n}.html"


def pagination(base, n, total, position):
    if total < 2:
        return ""
    h = [f'<nav class="pagination" aria-label="Pagination ({position})">']
    h.append(f'<a href="{nom_page(base, n - 1)}">‹ Précédent</a>' if n > 1 else '<span aria-disabled="true">‹ Précédent</span>')
    for k in range(1, total + 1):
        cur = ' aria-current="page"' if k == n else ""
        h.append(f'<a href="{nom_page(base, k)}"{cur}>{k}</a>')
    h.append(f'<a href="{nom_page(base, n + 1)}">Suivant ›</a>' if n < total else '<span aria-disabled="true">Suivant ›</span>')
    return "\n".join(h) + "</nav>\n"


# ---------------------------------------------------------------- outils : données
def enrichir(projets):
    for p in projets:
        nom = p["dossier"].split("/")[-1]
        titre, fam, conseil = TITRES.get(nom, (nom.replace("-", " ").capitalize(), "code", ""))
        p.update(titre=titre, famille=fam, conseil=conseil, desc=meta_description(os.path.join(RACINE, p["dossier"], p["entree"])))
        p["taille"] = sum(f["taille"] for f in p["fichiers"])
        res = [f for f in p["fichiers"] if MED.est_ressource_image(f) or f["type"] in ("audio", "video")]
        sons = sorted((f for f in res if f["type"] != "image"), key=lambda f: (-(f.get("duree") or 0), cle_naturelle(f["rel"])))
        imgs = sorted((f for f in res if f["type"] == "image"), key=lambda f: cle_naturelle(os.path.basename(f["rel"])))
        p["ressources"] = sons + imgs  # du plus long au plus court, puis images par ordre alphabétique
        vus = {}
        for f in p["ressources"]:
            f["nom"] = os.path.basename(f["rel"])
            base = "m-" + slug(os.path.splitext(MED.interne(f, p))[0])
            vus[base] = vus.get(base, 0) + 1
            f["id"] = base if vus[base] == 1 else f"{base}-{vus[base]}"
        p["pages_html"] = sorted((f["rel"] for f in p["fichiers"] if f["type"] == "code" and f["rel"].lower().endswith((".html", ".htm"))
                                  and "_files/" not in f["rel"]), key=cle_naturelle)
        p["etat"] = RAPPORT.get(p["slug"], {})
    ordre = {k: i for i, (k, _, _) in enumerate(FAMILLES)}
    projets.sort(key=lambda p: (ordre.get(p["famille"], 99), cle_naturelle(p["titre"])))


def statut(p):
    """État mesuré à l'ouverture en double-clic de la page d'entrée (capturer.mjs : chargement + 5 s, Internet coupé)."""
    r = p["etat"]
    if not r:
        return "inconnu", "❔ État hors-ligne non mesuré"
    bloques, net = r.get("erreursFichier", 0), r.get("internet", [])
    if bloques or r.get("exceptions", 0) >= 5:
        return "partiel", (f"⚠ En double-clic, {pluriel(bloques, 'ressource bloquée', 'ressources bloquées')} par le navigateur (file://) : "
                           "certaines fonctions peuvent manquer ; un petit serveur local fonctionne mieux.")
    if net:
        return "internet", f"🌐 S’ouvre en double-clic ; va aussi chercher des ressources sur Internet ({', '.join(net[:4])}{'…' if len(net) > 4 else ''})."
    return "ok", "✔ S’ouvre en double-clic, sans Internet : 0 ressource bloquée, 0 erreur JavaScript (mesuré à l’ouverture)."


def visuel(f):
    return f.get("mini") or f["rel"]


# ---------------------------------------------------------------- cartes
def carte_image(f, depuis, rang, projet_titre):
    lazy = "eager" if rang < 6 else "lazy"
    info = " · ".join(x for x in (projet_titre, poids(f["taille"]), f"{f['dims'][0]} × {f['dims'][1]} px" if f.get("dims") else "") if x)
    loupe = f' data-loupe="{lien(f["rel"], depuis)}"' if f.get("dims") and f["dims"][0] >= 1024 else ""
    dims = f'<span class="dims" data-fixe>{f["dims"][0]} × {f["dims"][1]} px</span>' if f.get("dims") else '<span class="dims">…</span>'
    wh = ""
    if f.get("dims"):
        w, h = f["dims"]
        wh = f' width="{384 if f.get("mini") else w}" height="{round(384 * h / w) if f.get("mini") else h}"'
    pixel = " pixel" if f.get("dims") and max(f["dims"]) <= 64 else ""
    return f"""<article class="media" id="{f['id']}">
  <button type="button" class="vignette ressource{pixel}" data-lb="{lien(f['rel'], depuis)}" data-type="image" data-nom="{e(f['nom'])}" data-info="{e(info)}" data-couleurs="{','.join(f.get('couleurs') or [])}"{loupe} aria-label="Agrandir l’image {e(f['nom'])}"><img src="{lien(visuel(f), depuis)}" alt="{e(f['nom'])}" loading="{lazy}" decoding="async"{wh}></button>
  <div class="infos"><strong>{e(f['nom'])}</strong><span class="chemin">{e(f['rel'])}</span><span class="meta">{poids(f['taille'])} · {dims}</span></div>
</article>"""


def carte_son(f, depuis, k):
    pics = ",".join(f"{x:g}" for x in f.get("pics") or [])
    return f"""<li class="media audio" id="{f['id']}">
  <div class="vinyle" aria-hidden="true"></div>
  <div><div class="infos"><strong>{e(f['nom'])}</strong><span class="chemin">{e(f['rel'])}</span><span class="meta">{poids(f['taille'])} · ⏱ <span class="duree">{mmss(f.get('duree'))}</span></span></div>
  <audio id="a-{k}" controls preload="metadata" src="{lien(f['rel'], depuis)}" data-pics="{pics}"></audio>
  <canvas class="onde" data-pour="a-{k}" width="600" height="64" aria-label="Onde sonore de {e(f['nom'])} : cliquez pour vous déplacer"></canvas></div>
</li>"""


def carte_video(f, depuis):
    return f"""<article class="media video" id="{f['id']}">
  <video controls preload="metadata" src="{lien(f['rel'], depuis)}"{f' poster="{lien(f["poster"], depuis)}"' if f.get("poster") else ""}></video>
  <button type="button" class="agrandir" data-agrandir>⤢ Agrandir</button>
  <div class="infos"><strong>{e(f['nom'])}</strong><span class="meta">{poids(f['taille'])} · ⏱ <span class="duree">{mmss(f.get('duree'))}</span></span></div>
</article>"""


def galerie(lot, depuis, disp, titre):
    sons = [f for f in lot if f["type"] == "audio"]
    imgs = [f for f in lot if f["type"] == "image"]
    vids = [f for f in lot if f["type"] == "video"]
    h = ""
    if sons:
        h += '<ol class="liste-audio">\n' + "\n".join(carte_son(f, depuis, k) for k, f in enumerate(sons, 1)) + "\n</ol>\n"
    if imgs or vids:
        h += (f'<div class="galerie disposition-{disp}">\n' + "".join(carte_video(f, depuis) + "\n" for f in vids)  # vidéos d'abord (plus longue en tête), puis images
              + "\n".join(carte_image(f, depuis, i, titre) for i, f in enumerate(imgs)) + "\n</div>\n")
    return h


# ---------------------------------------------------------------- fiches des outils
def bloc_fiche(p, depuis, prec, suiv):
    cle_etat, txt_etat = statut(p)
    cap = p["capture"]
    if cap:
        w, h = cap["dims"]
        figure = (f'<figure class="capture-fiche media" id="m-capture"><button type="button" class="vignette capture" data-lb="{lien(cap["src"], depuis)}" '
                  f'data-type="image" data-nom="{e(p["titre"])} — capture" data-info="{e(NOM_FAMILLE[p["famille"]])} · {w} × {h} px" '
                  f'data-couleurs="{",".join(cap["couleurs"])}" data-loupe="{lien(cap["src"], depuis)}" aria-label="Agrandir la capture de {e(p["titre"])}">'
                  f'<img src="{lien(cap["mini"] or cap["src"], depuis)}" alt="Capture de l’outil « {e(p["titre"])} »" width="384" height="{round(384 * h / w)}" decoding="async"></button>'
                  f'<figcaption>Capture de l’outil à l’ouverture · {w} × {h} px · cliquez pour agrandir (<kbd>L</kbd> : loupe)</figcaption></figure>')
    else:
        figure = f'<figure class="capture-fiche sans-capture"><div class="case-degrade" aria-hidden="true">✦</div><figcaption>Pas de capture</figcaption></figure>'
    variantes = ""
    autres = [r for r in p["pages_html"] if r != f"{p['dossier']}/{p['entree']}"]
    if autres:
        lis = "".join(f'<li><a href="{lien(r, depuis)}" target="_blank" rel="noopener">{e(os.path.splitext(r[len(p["dossier"]) + 1:])[0])}</a></li>' for r in autres)
        variantes = (f'<details class="variantes"{" open" if len(autres) > 8 else ""}><summary>▸ {pluriel(len(autres), "autre page", "autres pages")} '
                     f'dans ce dossier</summary><ul>{lis}</ul></details>')
    nav = (f'<nav class="voisins" aria-label="Outils voisins"><a href="{prec["slug"]}.html">← {e(prec["titre"])}</a>'
           f'<a href="{suiv["slug"]}.html">{e(suiv["titre"])} →</a></nav>')
    return f"""<section class="bloc fiche" aria-label="L’outil">
  {figure}
  <div class="fiche-texte">
    <p><a class="famille-puce" href="famille-{p['famille']}.html">{ICONE_FAMILLE[p['famille']]} {e(NOM_FAMILLE[p['famille']])}</a></p>
    <p class="fiche-desc">{e(p['desc'])}</p>
    <p class="fiche-conseil"><strong>Comment s’en servir ?</strong> {e(p['conseil'])}</p>
    <p class="etat etat-{cle_etat}">{e(txt_etat)}</p>
    <p class="lancer"><a class="btn-lancer" href="{lien(p['dossier'] + '/' + p['entree'], depuis)}" target="_blank" rel="noopener"><span>▶ Lancer l’outil</span></a></p>
    <p class="meta">Page d’entrée : <code>{e(p['dossier'] + '/' + p['entree'])}</code> (s’ouvre dans un nouvel onglet ; les liens de sa barre latérale mènent aux 35 autres outils) · {pluriel(len(p['fichiers']), 'fichier')} · {poids(p['taille'])}</p>
    {variantes}
  </div>
</section>
{nav}
"""


def bloc_fichiers(p):
    """Arbre des fichiers (par dossier) + aperçu du code coloré : balisage du <main>, CSS et JavaScript en ligne de la page d'entrée."""
    par = {}
    for f in p["fichiers"]:
        d = os.path.dirname(MED.interne(f, p)) or "."
        par.setdefault(d, []).append(f)
    lis = []
    for d in sorted(par, key=lambda d: (d != ".", cle_naturelle(d))):
        fs = par[d]
        lignes_f = "".join(f'<li><span class="f-nom">{e(os.path.basename(f["rel"]))}</span><span class="f-type">{e(f["type"])}</span>'
                           f'<span class="f-taille">{poids(f["taille"])}</span></li>' for f in fs)
        lis.append(f'<li class="f-dossier"><span class="f-titre">📁 {e("racine" if d == "." else d)} '
                   f'<small>({pluriel(len(fs), "fichier")} · {poids(sum(f["taille"] for f in fs))})</small></span><ul>{lignes_f}</ul></li>')
    types = {}
    for f in p["fichiers"]:
        types[f["type"]] = types.get(f["type"], 0) + 1
    resume = " · ".join(f"{n} {t}" for t, n in sorted(types.items(), key=lambda x: -x[1]))
    abs_e = os.path.join(RACINE, p["dossier"], p["entree"])
    corps, css, js = blocs_en_ligne(abs_e)
    blocs = []
    for txt, lang, titre, n_max, ouvert in ((corps, "xml", "balisage de l’outil (début du &lt;main&gt;)", 60, True),
                                            (css, "css", "feuille de style en ligne (&lt;style&gt;)", 40, False),
                                            (js, "js", "script de l’outil (&lt;script&gt; en ligne)", 40, False)):
        if not txt.strip():
            continue
        code, n = lignes(txt, n_max)
        blocs.append(f'<details class="code"{" open" if ouvert else ""}><summary>‹/› {e(p["entree"])} <small>({titre} · {pluriel(n, "ligne")})</small></summary>'
                     f'<pre class="code-apercu"><code>{colorer(code, lang)}{e(chr(10) + "… (" + str(n - n_max) + " lignes de plus)") if n > n_max else ""}</code></pre></details>')
    return f"""<h2 class="titre-section">Sous le capot</h2>
<section class="bloc fichiers" aria-label="Fichiers et code de l’outil">
  <p>{pluriel(len(p['fichiers']), 'fichier')} · {poids(p['taille'])} — {e(resume)}. L’outil tient dans une seule page : son balisage, sa feuille de style et son script sont écrits dedans ;
  à côté, l’icône d’onglet, les polices DM Mono et Syne (<code>fonts/</code>, <code>fonts.css</code>) et la cloche des nouveautés (<code>notifications.js</code>). Aperçu coloré, lignes très longues coupées.</p>
  {"".join(blocs)}
  <details class="arbre"><summary>📂 Les {pluriel(len(p['fichiers']), 'fichier')} du dossier « {e(p['dossier'])} »</summary><ul class="arbre-liste">{"".join(lis)}</ul></details>
</section>
"""


def pages_experience(p, prec, suiv, n_global):
    res = p["ressources"]
    total = max(1, -(-len(res) // PAR_PAGE))
    bilan = []
    for n in range(1, total + 1):
        lot = res[(n - 1) * PAR_PAGE:n * PAR_PAGE]
        n_img = sum(1 for f in lot if f["type"] == "image")
        disp = DISPOSITIONS[(n_global + n - 1) % len(DISPOSITIONS)]
        if disp == "carrousel" and n_img < 3:
            disp = "grille"  # l'anneau 3D a besoin d'images
        for f in lot:
            f["lien"] = f"pages/{nom_page(p['slug'], n)}#{f['id']}"
        sous = (f"{NOM_FAMILLE[p['famille']]} · {pluriel(len(p['fichiers']), 'fichier')} · {poids(p['taille'])}"
                + (f" — ressources, page {n} / {total}" if total > 1 else ""))
        racine, h = tete(PAGES, p["titre"] + (f" — ressources (page {n})" if n > 1 else ""), "experience",
                         description=f"{p['titre']} : {p['desc']}")
        corps = [h, "</head>\n<body>\n", barres(racine), f'<main id="contenu" data-disposition="{disp}">\n', entete(p["titre"], sous)]
        if n == 1:
            corps.append(bloc_fiche(p, PAGES, prec, suiv))
        if lot:
            n_son = len(lot) - n_img
            n_im = sum(1 for f in res if f["type"] == "image")
            expo = ('<p class="actions-aide"><button type="button" id="btn-exposition">▷ Exposition</button>'
                    '<span>diaporama plein écran des images de cette page</span></p>') if n_img + (1 if n == 1 and p["capture"] else 0) >= 3 else ""
            corps.append(f'<h2 class="titre-section" id="ressources">Les ressources</h2>\n<section class="bloc aide" aria-label="Aide">\n'
                         f'<p>Les images et vidéos que l’outil utilise : {pluriel(len(res), "ressource")} ('
                         + (f'{pluriel(len(res) - n_im, "vidéo")} d’abord, de la plus longue à la plus courte, puis {pluriel(n_im, "image")} par ordre alphabétique). '
                            if n_im < len(res) else 'par ordre alphabétique). ') +
                         f'Cliquez une image pour l’agrandir (<kbd>←</kbd> <kbd>→</kbd>, <kbd>Échap</kbd>).'
                         f'{" Cette page : " + pluriel(n_son, "vidéo") + " et " + pluriel(n_img, "image") + "." if total > 1 else ""}</p>\n{expo}\n</section>\n')
            corps += [pagination(p["slug"], n, total, "haut"), galerie(lot, PAGES, disp, p["titre"]), pagination(p["slug"], n, total, "bas")]
        if n == 1:
            corps.append(bloc_fichiers(p))
        corps.append(fin_page())
        ecrire(os.path.join(PAGES, nom_page(p["slug"], n)), "".join(corps))
        bilan.append((f"pages/{nom_page(p['slug'], n)}", len(lot) + (1 if n == 1 and p["capture"] else 0), disp))
    return bilan


# ---------------------------------------------------------------- galerie des captures et pages de familles
def carte_capture(p, i, depuis=PAGES):
    c = p["capture"]
    w, hh = c["dims"]
    return f"""<article class="media" id="m-{p['slug']}">
  <button type="button" class="vignette capture" data-lb="{lien(c['src'], depuis)}" data-type="image" data-nom="{e(p['titre'])}" data-info="{e(NOM_FAMILLE[p['famille']])} · {w} × {hh} px" data-couleurs="{','.join(c['couleurs'])}" data-loupe="{lien(c['src'], depuis)}" data-original="{p['slug']}.html" aria-label="Agrandir la capture de {e(p['titre'])}"><img src="{lien(c['mini'] or c['src'], depuis)}" alt="Capture de « {e(p['titre'])} »" loading="{'eager' if i < 6 else 'lazy'}" decoding="async" width="384" height="{round(384 * hh / w)}"></button>
  <div class="infos"><strong>{e(p['titre'])}</strong><span class="meta">{ICONE_FAMILLE[p['famille']]} {e(NOM_FAMILLE[p['famille']])} · <span class="dims" data-fixe>{w} × {hh} px</span></span>
  <a class="fmt" href="{p['slug']}.html">✦ Voir la fiche</a> <a class="fmt" href="{lien(p['dossier'] + '/' + p['entree'], depuis)}" target="_blank" rel="noopener">▶ Lancer</a></div>
</article>"""


def aide_galerie(quoi):
    return ('<section class="bloc aide" aria-label="Aide"><p>' + quoi + ' Cliquez une capture pour l’agrandir (<kbd>←</kbd> <kbd>→</kbd>, '
            '<kbd>Échap</kbd>, <kbd>L</kbd> : loupe). <strong>▷ Exposition</strong> les montre une à une en plein écran, avec un lent travelling.</p>'
            '<p class="actions-aide"><button type="button" id="btn-exposition">▷ Exposition</button><span>diaporama plein écran des captures</span></p></section>\n')


def nav_familles(actuelle=None):
    liens = "".join(f'<a href="famille-{k}.html"{" aria-current=\"page\"" if k == actuelle else ""}>{ic} {e(n)}</a>' for k, n, ic in FAMILLES)
    return f'<nav class="voisins familles-nav" aria-label="Les familles d’outils">{liens}</nav>\n'


def page_galerie(projets):
    racine, h = tete(PAGES, "La grande vitrine des captures", "galerie", description="Les captures des 36 outils, en carrousel 3D et en Exposition")
    avec = [p for p in projets if p["capture"]]
    for p in avec:
        p["lien_capture"] = f"pages/galerie.html#m-{p['slug']}"
    aide = aide_galerie("Faites tourner l’anneau à la souris ou à la molette (il continue sur sa lancée), cliquez la carte de face pour l’agrandir. "
                        "Sous l’anneau, toutes les captures en grille.")
    page = (h + "</head>\n<body>\n" + barres(racine) + '<main id="contenu" data-disposition="carrousel">\n'
            + entete("La grande vitrine des captures", f"{len(avec)} outils · captures 1280 × 800 prises à l’ouverture, Internet coupé")
            + aide + nav_familles() + '<div class="galerie disposition-carrousel">\n' + "\n".join(carte_capture(p, i) for i, p in enumerate(avec)) + "\n</div>\n" + fin_page())
    ecrire(os.path.join(PAGES, "galerie.html"), page)
    return len(avec)


def page_famille(k, membres, disp):
    racine, h = tete(PAGES, f"{NOM_FAMILLE[k]} — {TITRE_SITE}", "famille", description=f"{NOM_FAMILLE[k]} : {', '.join(p['titre'] for p in membres)}")
    avec = [p for p in membres if p["capture"]]
    noms = {"grille": "en grille", "masonry": "en colonnes de maçon", "pellicule": "en pellicule horizontale", "mosaique": "en mosaïque",
            "decalee": "en colonnes décalées", "serree": "en tuiles serrées", "carrousel": "en carrousel 3D"}
    aide = aide_galerie(f"Les {pluriel(len(membres), 'outil')} de la famille « {e(NOM_FAMILLE[k])} », présentés {noms[disp]}. "
                        "Chaque carte mène à la fiche de l’outil ou le lance directement.")
    page = (h + "</head>\n<body>\n" + barres(racine) + f'<main id="contenu" data-disposition="{disp}">\n'
            + entete(f"{ICONE_FAMILLE[k]} {NOM_FAMILLE[k]}", f"{pluriel(len(membres), 'outil')} · {poids(sum(p['taille'] for p in membres))} · captures à l’ouverture")
            + aide + nav_familles(k) + f'<div class="galerie disposition-{disp}">\n' + "\n".join(carte_capture(p, i) for i, p in enumerate(avec)) + "\n</div>\n" + fin_page())
    ecrire(os.path.join(PAGES, f"famille-{k}.html"), page)
    return len(avec)


# ---------------------------------------------------------------- musique
def page_musique(morceaux):
    racine, h = tete(PAGES, "Musique — morceaux", "audio", description="Les morceaux MP3 du dossier musique, du plus long au plus court")
    lis = []
    for k, m in enumerate(morceaux, 1):
        m["lien"] = f"pages/musique.html#{m['id']}"
        lis.append(f"""<li class="media audio" id="{m['id']}">
  <div class="vinyle" aria-hidden="true"></div>
  <div><div class="infos"><strong>{k}. {e(m['titre'])}</strong><span class="meta">{e(m['nom'])} · {poids(m['taille'])} · ⏱ <span class="duree">{mmss(m['duree'])}</span></span></div>
  <audio id="a-{k}" controls preload="metadata" src="{lien(m['rel'])}" data-pics="{','.join(f'{x:g}' for x in m.get('pics') or [])}"></audio>
  <canvas class="onde" data-pour="a-{k}" width="600" height="64" aria-label="Onde sonore de {e(m['nom'])} : cliquez pour vous déplacer"></canvas></div>
</li>""")
    aide = """<section class="bloc aide" aria-label="Aide">
  <p><strong>Écouter</strong> : chaque morceau a son lecteur et son onde sonore réelle (cliquez l’onde pour vous déplacer).
  Lancer un morceau met les autres en pause. Pour écouter en continu pendant que vous travaillez avec les outils, ouvrez <strong>♫ Musique</strong> :
  le lecteur reste dans sa propre fenêtre.</p>
</section>
"""
    page = (h + "</head>\n<body>\n" + barres(racine) + '<main id="contenu">\n'
            + entete("Musique", f"{pluriel(len(morceaux), 'morceau', 'morceaux')} · {mmss(sum(m['duree'] for m in morceaux))} · du plus long au plus court")
            + aide + '<ol class="liste-audio">\n' + "\n".join(lis) + "\n</ol>\n" + fin_page())
    ecrire(os.path.join(PAGES, "musique.html"), page)


def lecteur_musique(morceaux):
    pl = [{"t": m["titre"], "s": url(relatif(os.path.join(RACINE, m["rel"]), SITE)), "o": round(m["duree"], 2), "z": mmss(m["duree"]), "pics": m.get("pics") or []}
          for m in morceaux]
    lecteur(pl, "audio", "♫ Musique", "musique.html", "Aucune musique dans ce dossier")


def lecteur(pl, kind, titre, fichier, vide):
    """Lecteur en fenêtre indépendante (même gabarit pour la musique et les vidéos, même lecteur.js)."""
    _, h = tete(SITE, f"{titre} — {TITRE_SITE}", "lecteur", lecteur=kind)
    media = ('<div class="vinyle grand" aria-hidden="true"></div>\n<audio id="audio" preload="metadata"></audio>\n' if kind == "audio"
             else '<video id="video" preload="metadata" controls playsinline></video>\n')
    page = (h + f"<script>window.PLAYLIST={json.dumps(pl, ensure_ascii=False, separators=(',', ':'))};</script>\n"
            + '<script src="lecteur.js" defer></script>\n</head>\n<body>\n<main class="lecteur">\n'
            + f'<h1>{e(titre)}</h1>\n{media}'
            + f"""<p id="titre-piste" aria-live="polite">—</p>
{'<canvas class="onde" data-pour="audio" width="600" height="70" aria-label="Onde sonore : cliquez pour vous déplacer"></canvas>' if kind == "audio" else ''}
<div class="progression"><span id="temps-ecoule">0:00</span><input id="progression" type="range" min="0" max="1000" value="0" aria-label="Progression"><span id="temps-total">0:00</span></div>
<div class="commandes">
  <button type="button" id="btn-prec" aria-label="Précédent">⏮</button>
  <button type="button" id="btn-lecture" aria-label="Lecture">▶</button>
  <button type="button" id="btn-suiv" aria-label="Suivant">⏭</button>
  <button type="button" id="btn-alea" aria-pressed="false" aria-label="Aléatoire">🔀</button>
  <button type="button" id="btn-repet" aria-pressed="false" aria-label="Répéter la liste">🔁</button>
</div>
<label class="volume">🔊 Volume <input id="volume" type="range" min="0" max="1" step="0.01" value="1"> <span id="volume-val">100 %</span></label>
<p id="vide" class="vide" hidden>{e(vide)}</p>
<ol id="liste" class="playlist" aria-label="Liste de lecture"></ol>
</main>
</body>
</html>
""")
    ecrire(os.path.join(SITE, fichier), page)


# ---------------------------------------------------------------- accueil
def case(lien_page, titre, nb, legende, image, depuis, icone="✦", desc="", famille=""):
    if image:
        fond = f'<div class="case-image" aria-hidden="true"><img src="{url(relatif(os.path.join(RACINE, image), depuis))}" alt="" loading="lazy" decoding="async"></div>'
        img_attr = f' data-image="{url(relatif(os.path.join(RACINE, image), depuis))}"'
    else:
        fond, img_attr = f'<div class="case-degrade" aria-hidden="true">{icone}</div>', ""
    large = " large" if nb > 100 else ""
    titre_attr = f' title="{e(desc)}"' if desc else ""
    fam = f'<span class="famille-puce">{e(famille)}</span>' if famille else ""
    return (f'<a class="case{large}" href="{lien_page}" data-nb="{max(1, nb)}"{img_attr}{titre_attr}>{fond}\n'
            f'  <span class="legende">{fam}<strong>{e(titre)}</strong>{legende}</span></a>')


def accueil(projets, morceaux, copeaux, profil):
    cases = []
    for p in projets:
        cases.append(case(f"pages/{p['slug']}.html", p["titre"], len(p["fichiers"]), f"{pluriel(len(p['fichiers']), 'fichier')} · {poids(p['taille'])}",
                          p["capture"]["mini"] if p["capture"] else None, RACINE, icone=ICONE_FAMILLE[p["famille"]],
                          desc=p["desc"], famille=f"{ICONE_FAMILLE[p['famille']]} {NOM_FAMILLE[p['famille']]}"))
    if morceaux:
        cases.append(case("pages/musique.html", "Musique", len(morceaux), f"{pluriel(len(morceaux), 'morceau', 'morceaux')} · {mmss(sum(m['duree'] for m in morceaux))} · {poids(sum(m['taille'] for m in morceaux))}",
                          None, RACINE, icone="♫", famille="Le dossier musique"))
    cartes = "\n".join(
        f'<a class="carte-pellicule" href="pages/{p["slug"]}.html#m-capture"><div class="cadre"><img src="{url(p["capture"]["mini"] or p["capture"]["src"])}" '
        f'alt="{e(p["titre"])}" loading="lazy" decoding="async"></div><span>{e(p["titre"])}</span></a>' for p in copeaux)
    pr = profil
    fams = " · ".join(f'<a href="pages/famille-{k}.html">{ic} {e(n)} ({sum(1 for p in projets if p["famille"] == k)})</a>' for k, n, ic in FAMILLES)
    pres = (f"<p>Bienvenue sur la planche à tracer : <strong>{len(projets)} outils Web autonomes</strong> pour fabriquer du CSS sans rien installer — "
            "dégradés, ombres, néon, verre dépoli, découpes, animations, courbes de Bézier, Flexbox et Grid — et un atelier pour "
            "minifier, valider ou convertir du HTML, du CSS, du JavaScript et du JSON. Chaque outil tient dans une seule page déjà en français, "
            f"avec ses polices locales. Ensemble : {nombre(pr['fichiers'])} fichiers ({poids(pr['octets'])}) dans <code>32_Scripts</code>"
            + (f", plus {pluriel(len(morceaux), 'morceau', 'morceaux')} MP3 ({mmss(pr['duree_audio'])}) dans <code>musique</code>" if morceaux else "") + ". "
            "Les dossiers d’origine ne sont jamais modifiés.</p>"
            f"<p class=\"familles\">{fams}</p>"
            "<p>Chaque case ouvre la <strong>fiche</strong> de l’outil : capture, mode d’emploi, état hors-ligne mesuré, bouton "
            "<strong>▶ Lancer l’outil</strong> et son code sous le capot. "
            "<kbd>Ctrl</kbd>+<kbd>K</kbd> retrouve n’importe quoi"
            + (", <strong>♫ Musique</strong> ouvre le lecteur dans sa propre fenêtre : la musique continue d’une page à l’autre" if AVEC_AUDIO else "")
            + ", <strong>Aa</strong> change la police, <strong>◐ Thèmes</strong> propose 23 ambiances et "
            "<strong>✦ Mes sites</strong> mène aux autres sites. Tout fonctionne hors-ligne.</p>")
    racine, h = tete(RACINE, f"{TITRE_SITE} — {SOUS_TITRE_SITE}", "accueil",
                     description=f"{len(projets)} outils CSS, HTML et JavaScript autonomes, en français et hors-ligne")
    page = (h + "</head>\n<body>\n" + barres(racine) + '<main id="contenu">\n'
            + entete(TITRE_SITE, f"{SOUS_TITRE_SITE} · {len(FAMILLES)} familles")
            + '<p class="cta-cabinet"><a id="btn-cabinet" class="btn-lancer grand" href="pages/galerie.html"><span>✒ Ouvrir la grande vitrine des captures</span></a></p>\n'
            + f'<section class="bloc presentation" aria-label="Présentation">{pres}</section>\n'
            + '<h2 class="titre-section">Les dossiers</h2>\n<section class="dossiers" aria-label="Les dossiers : les outils et la musique">\n' + "\n".join(cases) + "\n</section>\n"
            + '<h2 class="titre-section">Copeaux de pellicule</h2>\n<div class="pellicule" tabindex="0" aria-label="Copeaux de pellicule : faites défiler avec la molette ou les flèches">\n'
            + cartes + "\n</div>\n" + fin_page())
    ecrire(os.path.join(RACINE, "index.html"), page)


def echantillon(liste, n, decalage=0.0):
    if len(liste) <= n:
        return list(liste)
    pas = len(liste) / n
    return [liste[int(i * pas + decalage * pas) % len(liste)] for i in range(n)]


# ---------------------------------------------------------------- contraste
def lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


assert round(ratio("#000000", "#ffffff"), 1) == 21.0

PASTELS = ("#ffb3c7", "#ffd98a", "#b9f0c2", "#a8dcff", "#d6c2ff")


def verifier_contraste():
    css = open(os.path.join(SITE, "site.css"), encoding="utf-8").read()
    themes = re.findall(r'html\[data-theme="(\w+)"\],\.apercu-\w+\{--fond:(#\w+);--fond-carte:(#\w+);--texte:(#\w+);--accent1:(#\w+);--accent2:(#\w+);--bordure:(#\w+)\}', css)
    contour, etoile = "#0e3a66", "#f2f7ff"  # centre du curseur : carré craie cerné de bleu de plan (et d'un liseré craie)
    paires = [("texte/fond", 3, 1, 4.5), ("texte/carte", 3, 2, 4.5), ("acc1/fond", 4, 1, 4.5), ("acc1/carte", 4, 2, 4.5),
              ("fond/acc1", 1, 4, 4.5), ("carte/acc1", 2, 4, 4.5), ("acc2/fond", 5, 1, 3), ("acc2/carte", 5, 2, 3), ("curseur/fond", None, 1, 3)]
    echecs = []
    print("\nContraste (ratio WCAG) — seuil entre crochets")
    print("thème      " + " ".join(f"{p[0]:>13}" for p in paires))
    for t in themes:
        cells = []
        for nomp, a, b, seuil in paires:
            r = max(ratio(contour, t[b]), ratio(etoile, t[b])) if a is None else ratio(t[a], t[b])
            ok = r >= seuil
            if not ok:
                echecs.append((t[0], nomp, round(r, 2)))
            cells.append(f"{r:>8.2f}[{seuil}]" + ("" if ok else "✗"))
        print(f"{t[0]:<10} " + " ".join(f"{c:>13}" for c in cells))
    fixes = [("Musique #2a1410/#f6c3cf", "#2a1410", "#f6c3cf", 4.5), ("Musique #2a1410/#f0cd72", "#2a1410", "#f0cd72", 4.5)]
    fixes += [(f"Accueil et ▶ Lancer #1f1020/{c}", "#1f1020", c, 4.5) for c in PASTELS + ("#ffc7a8",)]
    voile_blanc = "#%02x%02x%02x" % tuple(round(0.88 * v + 0.12 * 255) for v in (8, 22, 40))  # légende rgba(8,22,40,.88) posée sur du blanc
    fixes += [("Légende #f2f7ff/#081628", "#f2f7ff", "#081628", 4.5), ("Légende titre #ffd88a/#081628", "#ffd88a", "#081628", 4.5),
              (f"Légende (voile sur blanc) #f2f7ff/{voile_blanc}", "#f2f7ff", voile_blanc, 4.5), (f"Légende titre (voile sur blanc) #ffd88a/{voile_blanc}", "#ffd88a", voile_blanc, 4.5),
              ("Puce famille #1f1020/#ffd43b", "#1f1020", "#ffd43b", 4.5),
              ("Visionneuse #f2f7ff/#06101e", "#f2f7ff", "#06101e", 4.5), ("Visionneuse bouton #f2f7ff/#12304f", "#f2f7ff", "#12304f", 4.5),
              ("Visionneuse lien #ffd88a/#06101e", "#ffd88a", "#06101e", 4.5), ("Message #f2f7ff/#12304f", "#f2f7ff", "#12304f", 4.5),
              ("Case sans visuel #f2f7ff/#1d4470", "#f2f7ff", "#1d4470", 3), ("Galaxie carte #f2f7ff/#1f1b15", "#f2f7ff", "#1f1b15", 4.5),
              ("Galaxie badge #1f1020/#ffd88a", "#1f1020", "#ffd88a", 4.5), ("Libellé curseur #f2f7ff/#0e3a66", "#f2f7ff", "#0e3a66", 4.5),
              ("Libellé curseur cote #ffd43b/#0e3a66", "#ffd43b", "#0e3a66", 4.5),
              ("Carrousel légende #f2f7ff/#081628", "#f2f7ff", "#081628", 4.5), ("Exposition bouton #f2f7ff/#12304f", "#f2f7ff", "#12304f", 4.5),
              ("Loupe active #2a1410/#ffd88a", "#2a1410", "#ffd88a", 4.5), ("Légende capture #f2f7ff/#081628", "#f2f7ff", "#081628", 4.5),
              ("Accolade du rideau #0b1f36/#ffd43b", "#0b1f36", "#ffd43b", 4.5), ("Constellation nom #f2f7ff/#081628", "#f2f7ff", "#081628", 4.5)]
    fixes += [(f"Code {n} {c}/#0b1f36", c, "#0b1f36", 4.5) for n, c in (("texte", "#f1ebdd"), ("balise", "#ff9a7a"), ("attribut", "#ffd43b"),
                                                                       ("chaîne", "#9be3b0"), ("commentaire", "#b3a8c8"), ("mot-clé", "#c9a6ff"), ("nombre", "#7fe0ff"))]
    for nomp, a, b, s in fixes:
        r = ratio(a, b)
        print(f"  {nomp:<50} {r:6.2f} [{s}] {'OK' if r >= s else '✗'}")
        if r < s:
            echecs.append(("fixe", nomp, round(r, 2)))
    print(f"→ {len(themes)} thèmes × {len(paires)} paires + {len(fixes)} paires fixes, {len(echecs)} échec(s)" + (f" : {echecs}" if echecs else ""))
    return echecs, len(themes), len(fixes)


# ---------------------------------------------------------------- nettoyage
def nettoyer(attendus):
    """Supprime les fichiers GÉNÉRÉS par un ancien passage devenus inutiles (jamais un média : seulement pages/ et _site/miniatures/)."""
    inutiles = []
    if os.path.isdir(PAGES):
        inutiles += [os.path.join(PAGES, f) for f in os.listdir(PAGES) if f.endswith(".html") and os.path.join(PAGES, f) not in attendus]
    for base, _, fs in os.walk(os.path.join(SITE, "miniatures")):
        inutiles += [os.path.join(base, f) for f in fs if f.endswith(".webp") and os.path.join(base, f) not in attendus]
    if inutiles:
        print(f"\nNettoyage : {len(inutiles)} fichier(s) généré(s) devenu(s) inutile(s) :")
        for f in inutiles:
            print("  -", relatif(f, RACINE))
            os.remove(f)
    else:
        print("\nNettoyage : aucun fichier généré inutile.")
    return inutiles


# ---------------------------------------------------------------- inscription au registre
def capture_apercu():
    chrome = next((c for c in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                               r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe") if os.path.exists(c)), None)
    if not chrome:
        print("  (Chrome introuvable : pas de capture apercu.jpg)")
        return False
    from PIL import Image
    png = os.path.join(SITE, "apercu-tmp.png")
    profil = os.path.join(SITE, "tests", ".profil-capture")
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={profil}",
                    "--host-resolver-rules=MAP * ~NOTFOUND", "--force-prefers-reduced-motion", "--virtual-time-budget=4000",
                    "--window-size=1280,800", f"--screenshot={png}", Path(os.path.join(RACINE, "index.html")).as_uri()],
                   capture_output=True, timeout=120)
    shutil.rmtree(profil, ignore_errors=True)
    if not os.path.exists(png):
        return False
    with Image.open(png) as im:
        im.convert("RGB").resize((640, 400), Image.LANCZOS).save(os.path.join(SITE, "apercu.jpg"), "JPEG", quality=85)
    os.remove(png)
    return True


def inscrire_curseur():
    """Ajoute (ou remplace) l'entrée de ce site dans curseurs.json et compare sa signature aux autres (≥ 3 champs différents)."""
    p = os.path.join(BIBLIO, "curseurs.json")
    if not os.path.exists(p):
        print("  (curseurs.json introuvable)")
        return
    d = json.load(open(p, encoding="utf-8"))
    champs = ("forme", "centre", "couleur", "trainee", "survol", "clic")
    for autre in d["curseurs"]:
        if autre.get("site") != ID_SITE:
            diff = [c for c in champs if autre.get(c, "").split(" ")[:4] != CURSEUR[c].split(" ")[:4]]
            print(f"  curseur ≠ {autre['site']} : {len(diff)}/6 champs différents ({', '.join(diff)})")
            assert len(diff) >= 3, "curseur trop proche d'un curseur existant"
    entree = {"site": ID_SITE, "date": datetime.date.today().isoformat(), "univers": UNIVERS,
              **CURSEUR, "reference": "_site/univers.md du site"}
    d["curseurs"] = [c for c in d["curseurs"] if c.get("site") != ID_SITE] + [entree]
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------- principal
AVEC_AUDIO = True
RAPPORT = {}


def main():
    global AVEC_AUDIO, RAPPORT
    print("Scan du tiroir…", flush=True)
    projets, simples, references, voisins = MED.scanner()
    if "--sans-capture" not in sys.argv:
        MED.lancer_captures()
    projets, simples = MED.preparer(projets, simples)
    rp = os.path.join(SITE, "captures", "rapport.json")
    RAPPORT = json.load(open(rp, encoding="utf-8")) if os.path.exists(rp) else {}
    enrichir(projets)
    morceaux = []
    for d in simples:  # dossiers sans page d'entrée : ici « musique »
        for f in d["fichiers"]:
            if f["type"] == "audio":
                f["nom"] = os.path.basename(f["rel"])
                f["titre"] = os.path.splitext(f["nom"])[0]
                f["id"] = "m-" + slug(f["titre"])
                f["duree"] = f.get("duree") or 0
                morceaux.append(f)
    morceaux.sort(key=lambda m: (-m["duree"], cle_naturelle(m["rel"])))  # du plus long au plus court
    tous_res = [f for p in projets for f in p["ressources"]]
    AVEC_AUDIO = bool(morceaux)
    vids = sorted((f for f in tous_res if f["type"] == "video"), key=lambda f: (-(f.get("duree") or 0), cle_naturelle(f["rel"])))
    os.makedirs(PAGES, exist_ok=True)

    # Profil du contenu
    imgs = [f for f in tous_res if f["type"] == "image"]
    sons = [f for f in tous_res if f["type"] == "audio"]
    tous_f = [f for p in projets for f in p["fichiers"]]
    types = {}
    for f in tous_f + [f for d in simples for f in d["fichiers"]]:
        types[f["type"]] = types.get(f["type"], 0) + 1
    caps = [p["capture"] for p in projets if p["capture"]]
    wmax = max([f["dims"][0] for f in imgs if f.get("dims")] + [c["dims"][0] for c in caps], default=0)
    profil = {"fichiers": len(tous_f), "octets": sum(f["taille"] for f in tous_f), "images": len(imgs), "sons": len(sons),
              "videos": len(vids), "duree_videos": sum(f.get("duree") or 0 for f in vids),
              "duree_sons": sum(f.get("duree") or 0 for f in sons), "duree_audio": sum(m["duree"] for m in morceaux)}
    prof_max = max(f["rel"].count("/") for f in tous_f)
    print(f"\nProfil : {len(projets)} outils (projets de code, groupe « 32_Scripts ») + {len(simples)} dossier(s) de médias ; "
          f"{nombre(len(tous_f) + sum(len(d['fichiers']) for d in simples))} fichiers ({poids(profil['octets'] + sum(f['taille'] for d in simples for f in d['fichiers']))}) : {types} ; "
          f"profondeur max {prof_max} ; images des outils (hors icônes d’onglet) : {len(imgs)} ; captures : {len(caps)} (largeur {wmax} px) ; "
          f"musique : {len(morceaux)} MP3 ({mmss(profil['duree_audio'])}) ; vidéos : {len(vids)} ; séries numérotées : « Musique (1…9) »")
    print(f"  Références trouvées dans le tiroir (exclues des médias) : {references or 'aucune'} ; sites voisins : {voisins or 'aucun'}")
    print("  → profil dominant : projets de code (outils Web autonomes) + musique")

    # Pages
    bilan, n_global = [], 0
    for i, p in enumerate(projets):
        b = pages_experience(p, projets[i - 1], projets[(i + 1) % len(projets)], n_global)
        n_global += len(b)
        bilan += b
    for i, (k, _, _) in enumerate(FAMILLES):  # 6 familles + galerie = les 7 mises en page en rotation
        disp = DISPOSITIONS[i % (len(DISPOSITIONS) - 1)]
        bilan.append((f"pages/famille-{k}.html", page_famille(k, [p for p in projets if p["famille"] == k], disp), disp))
    n_gal = page_galerie(projets)
    bilan.append(("pages/galerie.html", n_gal, "carrousel"))
    if morceaux:
        page_musique(morceaux)
        lecteur_musique(morceaux)
        bilan.append(("pages/musique.html", len(morceaux), "audio"))
    # pas de lecteur « ▶ Vidéos à la suite » : aucune vidéo dans le tiroir

    avec_cap = [p for p in projets if p["capture"]]
    copeaux = echantillon(avec_cap, 24, 0.5)
    extra = []
    accueil(projets, morceaux, copeaux, profil)

    # Profil → modules (matrice §3.3, décidée sans demander)
    n_medias = len(tous_res) + len(morceaux) + len(avec_cap)
    nb_dossiers = len(projets) + len(simples)
    nb_pages = 1 + len(bilan)
    MODULES = {
        "rideau": nb_pages >= 2, "ambilight": any(f.get("dims") and f["dims"][0] >= 256 for f in imgs) or bool(avec_cap),
        "holo": True, "onde": bool(sons or morceaux), "palette": n_medias > 100 or nb_dossiers >= 3,
        "carrousel": len(avec_cap) >= 3, "loupe": bool(avec_cap) or wmax >= 1024,
        "exposition": len(imgs) + len(avec_cap) >= 10, "revelations": True, "explosions": True,
        "constellation": 4 <= nb_dossiers <= 40, "carnet": nb_dossiers >= 3 or nb_pages >= 5, "minicarte": True, "gardefou": True,
    }
    recherche = []
    for p in projets:
        recherche.append({"t": p["titre"], "s": f"{NOM_FAMILLE[p['famille']]} · {p['dossier'].split('/')[-1]} · {p['desc']}", "l": f"pages/{p['slug']}.html",
                          "i": url(p["capture"]["mini"]) if p["capture"] else "", "k": "outil"})
        for f in p["ressources"]:
            petit = f["type"] == "image" and (f.get("mini") or (f.get("dims") and f["taille"] < 300_000))
            recherche.append({"t": f["nom"], "s": f"{p['titre']} · {'image' if f['type'] == 'image' else f['type'].replace('video', 'vidéo') + ' ' + mmss(f.get('duree'))} · {f['rel']}",
                              "l": url(f["lien"].split("#")[0]) + "#" + f["id"], "i": url(visuel(f)) if petit else (url(f["poster"]) if f.get("poster") else ""),
                              "k": "image" if f["type"] == "image" else "vidéo" if f["type"] == "video" else "son"})
    for k, n, ic in FAMILLES:
        membres = [p["titre"] for p in projets if p["famille"] == k]
        recherche.append({"t": n, "s": f"Famille · {', '.join(membres)}", "l": f"pages/famille-{k}.html", "i": "", "k": "famille"})
    for m in morceaux:
        recherche.append({"t": m["titre"], "s": f"Morceau MP3 · {mmss(m['duree'])}", "l": f"pages/musique.html#{m['id']}", "i": "", "k": "morceau"})
    recherche.append({"t": "Accueil", "s": "Page d’accueil de la planche à tracer", "l": "index.html", "i": "", "k": "page"})
    recherche.append({"t": "La grande vitrine des captures", "s": f"Page · {n_gal} captures en carrousel 3D et Exposition", "l": "pages/galerie.html", "i": "", "k": "page"})
    if morceaux:
        recherche.append({"t": "Musique", "s": f"Page · {len(morceaux)} morceaux avec onde sonore", "l": "pages/musique.html", "i": "", "k": "page"})
    pied = [{"n": p["titre"], "i": url(p["capture"]["mini"] or p["capture"]["src"]), "l": f"pages/{p['slug']}.html#m-capture"} for p in avec_cap]
    pied += [{"n": f["nom"], "i": url(visuel(f)), "l": url(f["lien"].split("#")[0]) + "#" + f["id"]} for f in extra]
    ecrire(os.path.join(SITE, "donnees.js"),
           "/* Généré par generer.py — ne pas modifier à la main */\n"
           f"window.MODULES = {json.dumps(MODULES)};\n"
           "window.DONNEES_PELLICULE_TITRE = \"Défilé des outils\";\n"
           f"window.DONNEES_PELLICULE = {json.dumps(pied, ensure_ascii=False, separators=(',', ':'))};\n")
    ecrire(os.path.join(SITE, "recherche.js"),
           "/* Généré par generer.py — index de la recherche Ctrl+K, chargé à la première ouverture */\n"
           f"window.RECHERCHE = {json.dumps(recherche, ensure_ascii=False, separators=(',', ':'))};\n")

    print("\nPages produites :")
    print(f"  index.html  (accueil : {len(projets)} outils + musique, {len(copeaux)} copeaux)")
    for p, k, disp in bilan:
        print(f"  {p}  → {k} médias  [{disp}]")
    print(f"  lecteur : _site/musique.html → {len(morceaux)} morceaux")
    print(f"  {len(bilan) + 2} pages HTML au total ; recherche : {nombre(len(recherche))} entrées ; pellicule : {len(pied)} visuels")
    print("\nModules : " + ", ".join(f"{k}={'oui' if v else 'non'}" for k, v in MODULES.items()))

    attendus = {os.path.join(RACINE, p.replace("/", os.sep)) for p, _, _ in bilan}
    attendus |= {os.path.join(RACINE, f["mini"].replace("/", os.sep)) for f in tous_res if f.get("mini")}
    attendus |= {os.path.join(RACINE, p["capture"]["mini"].replace("/", os.sep)) for p in avec_cap if p["capture"]["mini"]}
    nettoyer(attendus)

    echecs, _, _ = verifier_contraste()
    ecrire(os.path.join(SITE, "site.json"), json.dumps({
        "id": ID_SITE, "titre": f"{TITRE_SITE} — {SOUS_TITRE_SITE}", "date": datetime.date.today().isoformat(),
        "medias": n_medias, "types": ["outils web", "code", "captures"] + (["musique"] if morceaux else []), "apercu": "_site/apercu.jpg",
        "curseur": CURSEUR}, ensure_ascii=False, indent=1))
    inscrire_curseur()
    if "--sans-capture" not in sys.argv:
        print("Capture de l’aperçu :", "ok" if capture_apercu() else "échec")
        act = os.path.join(BIBLIO, "actualiser_sites.py")
        if os.path.exists(act):
            subprocess.run([sys.executable, act])
    if echecs:
        sys.exit(1)


if __name__ == "__main__":
    main()
