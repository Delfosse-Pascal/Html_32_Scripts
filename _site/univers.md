# Fiche d'univers — La Planche à tracer, 36 outils CSS, HTML et JavaScript hors-ligne

**Contenu du tiroir :** `32_Scripts/` réunit 36 générateurs et utilitaires pour le Web (dégradés, ombres, néon, verre dépoli,
découpes `clip-path`, animations, courbes de Bézier, Flexbox, Grid, minifieurs, validateurs, convertisseurs SCSS / Tailwind…).
Chaque outil est une page HTML autonome déjà en français (`<nom>/<nom>.html` + `favicon.svg`, `fonts.css`, `fonts/`,
`notifications.js`), soit 360 fichiers (13,4 Mo). `musique/` contient 9 morceaux MP3 (55 Mo, 33 min 41 s).
Les dossiers d'origine ne sont jamais modifiés : le site les présente et les lance tels quels.

**Idée directrice :** ces outils sont les instruments de dessin d'un **architecte du Web**. Le site est sa **planche à tracer** :
papier cyanotype quadrillé, règle graduée, courbes de Bézier avec leurs poignées, nuancier et calques de plan.

## Ambiance (3 mots)

précis · lumineux · inventif

## Palette (5 couleurs nommées)

| Nom | Couleur | Usage |
|---|---|---|
| Bleu de plan (cyanotype) | `#0c2340` / `#13304f` (fond sombre) · `#0e3a66` (trait) | fond du thème sombre, cases, visionneuse, code, centre du curseur |
| Craie | `#f2f7ff` / `#fbfdff` (fond clair) · `#f2f6fb` | fond du thème clair, cartes, texte sur bleu |
| Violet de Bézier | `#3a2fb0` (sur clair) · `#b3abff` (sur sombre) | accent 1 du thème clair (titres), courbe d'en-tête |
| Jaune surligneur | `#ffd43b` | accent 1 du thème sombre, corps de la plume, badge « { } » du rideau, cotes du curseur |
| Rouge correcteur | `#c2261c` | bec de la plume, signe « + » au survol, confettis |

Couleurs d'appoint : le dégradé des outils eux-mêmes, violet `#7c6fff` → rose `#ff6fb0` (bordure tournante du bouton
« ▶ Lancer »), cyan calque `#7fdcff` et corail `#ff8a7a` pour le curseur sur fond sombre.

## Motifs (SVG inline / CSS, jamais d'image externe)

- **Quadrillage de plan** (maille fine de 24 px + maille forte tous les 5 carreaux, croix de repère et cercle de construction
  en pointillés au centre de chaque carreau fort) en masque SVG sur `html body::before`, à faible opacité.
- **Règle graduée** (graduations en `repeating-linear-gradient`) sous la courbe d'en-tête.
- **Courbe de Bézier** avec ses deux poignées de tangente et ses points d'ancrage carrés : en-tête, traînée du curseur.
- **Cadre de sélection à 8 poignées** (comme dans un logiciel de dessin vectoriel) : survol du curseur, clic.
- Cases sans visuel : quadrillage cyan sur bleu de plan.

## Textures

Grain bleuté très léger (`feTurbulence`), voile de papier calque sur les légendes.

## Composition

En-tête centré : titre serif « La Planche à tracer », sous-titre chiffré, **trait de Bézier** qui se trace sur la règle.
Accueil : présentation, bouton « ✒ Ouvrir la grande vitrine des captures », 36 cases rangées par famille (6 familles :
couleurs, ombres et matières, formes, mouvement, mise en page, atelier du code) + case ♫ Musique, puis « Copeaux de pellicule »
(24 captures inclinées). Chaque outil a sa **fiche** : capture 1280 × 800 (visionneuse, loupe), description et mode d'emploi,
état hors-ligne mesuré, bouton « ▶ Lancer l'outil », et « Sous le capot » : extraits du balisage, de la feuille de style et du
script de l'outil (coloration syntaxique) + arbre des fichiers. Chaque famille a sa page-galerie, et les galeries tournent sur
7 mises en page : grille, masonry, pellicule, mosaïque, décalée, serrée, carrousel 3D (grande vitrine).

## Typographie des titres

Georgia (serif) en `--accent1` ; cotes et accolades en Consolas (chasse fixe), comme sur un plan coté.

## Signature animée

- **Trait de Bézier** dans l'en-tête : la courbe en S se trace de gauche à droite sur la règle graduée, ses poignées et ses
  points d'ancrage apparaissent, puis le tout s'efface et recommence (cycle de 6 s).
- **Rideau « calques de plan »** entre les pages : 24 tuiles (6 × 4) bleu de plan pivotent et couvrent l'écran en diagonale,
  une accolade jaune « { } » s'affiche au centre, puis les calques se retirent sur la page suivante.
- **Explosions « confettis géométriques »** au clic : rectangle de sélection en pointillés à 8 poignées qui s'ouvre + gerbe de
  8 à 14 confettis (carrés, ronds, triangles, losanges, pilules) aux couleurs du nuancier.
- Mouvement réduit : rien ne bouge (ni traînée, ni rideau, ni défilement automatique, ni carrousel) ; la courbe d'en-tête est
  affichée entièrement tracée, poignées visibles.

## Curseur (unique, inscrit dans `curseurs.json`)

| Champ | Valeur |
|---|---|
| forme | plume vectorielle de Bézier 26 px (bec fendu bleu de plan avec œil, corps jaune surligneur) pointée en haut à gauche, qui s'incline selon la vitesse |
| centre | point d'ancrage carré 7 px craie `#f2f7ff` cerné de bleu de plan `#0e3a66` et d'un liseré craie, qui grossit en jaune au clic |
| couleur | bleu de plan `#0e3a66` + rouge correcteur `#c2261c` + jaune surligneur `#ffd43b` + violet de Bézier `#3a2fb0` ; sur fond sombre cyan calque `#7fdcff`, jaune `#ffd43b`, corail `#ff8a7a` |
| trainee | tracé vectoriel lissé (courbes quadratiques par les milieux) jalonné d'un point d'ancrage carré tous les 64 px, poignées de tangente sur le dernier, qui passe en pointillés puis s'efface (canvas, 160 max) |
| survol | cadre de sélection à 8 poignées collé à l'élément survolé + signe « + » sur la plume + cote de mesure (Ouvrir, Lancer, Voir, Écouter, Déplier · largeur × hauteur) ; viseur de recadrage (4 repères de coupe et croix) sur les images ; caret en I à empattements sur les champs |
| clic | rectangle de sélection en pointillés à 8 poignées qui s'ouvre + gerbe de 8 à 14 confettis géométriques (carrés, ronds, triangles, losanges, pilules) aux couleurs du nuancier |

Comparaison avec `curseurs.json` (1244_Ambien_Web, 25678_Pdfs_Pss_Zip, 8350_SheetMusic_Midi_Pdf_Sound, Jqueryscript_2026,
La_Magie_De_Pascal, Html_Css_Examples_Master) : **6 champs sur 6 différents** pour chacun, vérifié par `generer.py`
(fonction `inscrire_curseur`, ≥ 3 champs différents exigés).
Sur écran tactile (`pointer: coarse`) ou si le script échoue, le curseur système est conservé ; pas de traînée en mouvement réduit.
