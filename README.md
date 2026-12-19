# La Planche à tracer — 36 outils CSS, HTML et JavaScript, hors-ligne

Site statique (HTML, CSS, JavaScript purs, sans framework) qui présente et lance les 36 outils du dossier `32_Scripts`
et les 9 morceaux du dossier `musique`. Il s'ouvre **par double-clic** sur `index.html` (adresse `file://`) et
fonctionne **sans Internet**. Les dossiers d'origine (`32_Scripts/`, `musique/`) ne sont jamais modifiés.

Dépôt : <https://github.com/Delfosse-Pascal/Html_32_Scripts>

## Ce que contient le dépôt (et ce qu'il ne contient pas)

Le dépôt garde **le code** : les 36 pages d'outils, les pages générées, le socle `_site/`, le générateur et les tests.
Pour rester léger, il **ne contient pas** (voir `.gitignore`) :

| Exclu | Exemples | Conséquence après un clonage |
|---|---|---|
| Images | captures des outils, miniatures, `apercu.jpg`, `favicon.svg` des outils | cases et galeries sans capture tant qu'on n'a pas régénéré |
| Musique, vidéos, PDF, livres numériques, archives | les 9 MP3 de `musique/` | ♫ Musique vide : remettre ses MP3 dans `musique/` |
| Polices | `32_Scripts/<outil>/fonts/*.ttf` | les outils s'affichent avec les polices du système |
| Dossiers au-delà du 2e niveau | `32_Scripts/<outil>/fonts/`, `_site/tests/captures/` | seuls les dossiers racine et leurs sous-dossiers directs sont suivis |

Pour retrouver un site complet après un clonage : remettre les MP3 dans `musique/`, puis lancer
`python _site\generer.py` (avec Node et Chrome installés) : il refait les captures des 36 outils, les miniatures,
l'aperçu et les ondes sonores.

```powershell
git clone https://github.com/Delfosse-Pascal/Html_32_Scripts.git
```

## Ouvrir le site

1. Double-cliquer sur `index.html` (Chrome, Firefox ou Edge).
2. Le bouton **♫ Musique** ouvre le lecteur dans **une petite fenêtre séparée** (la musique continue quand on change de
   page). Si le navigateur bloque les fenêtres pop-up, un message s'affiche : autoriser les pop-up pour les fichiers
   locaux (icône à droite de la barre d'adresse), puis recliquer.
3. Chaque fiche a un bouton **▶ Lancer l'outil** qui ouvre la page d'origine de l'outil dans un nouvel onglet.

## Structure

```
index.html               accueil : présentation, 36 cases par famille + ♫ Musique, Copeaux de pellicule
pages/<outil>.html       36 fiches : capture, description, mode d'emploi, état hors-ligne, ▶ Lancer, « Sous le capot »
pages/famille-*.html     6 familles (couleurs, ombres, formes, mouvement, mise en page, code), une mise en page chacune
pages/galerie.html       grande vitrine des 36 captures (carrousel 3D)
pages/musique.html       les 9 morceaux, du plus long au plus court, avec onde sonore
_site/                   tout ce qui est commun et généré :
  site.css, site.js        socle (thèmes, polices, menus, curseur, visionneuse, rideau…)
  effets.js, lecteur.js    modules (palette Ctrl+K, Exposition, carnet, loupe…) et lecteur de musique
  musique.html             lecteur ouvert en fenêtre séparée
  donnees.js, recherche.js données des pellicules et index de recherche (chargés par <script>, pas de fetch)
  captures/                captures 1280 × 800 des outils (non versionnées) + rapport.json (mesure hors-ligne)
  miniatures/              vignettes de la pellicule (non versionnées)
  generer.py, medias.py    générateur (Python 3.12 + Pillow)
  capturer.mjs             captures des outils (Node + Chrome headless)
  tests/                   banc de tests Chrome headless (banc.mjs, contraste.mjs, verifier_liens.py ; captures/ non versionné)
  univers.md               fiche d'univers (couleurs, motifs, signature animée, curseur)
  site.json, apercu.jpg    manifeste et aperçu (non versionné) pour le registre « ✦ Mes sites »
32_Scripts/<outil>/      les 36 outils d'origine, non modifiés (<outil>.html, fonts.css, notifications.js)
musique/                 9 MP3 (non versionnés)
.gitignore               exclusions du dépôt (médias, archives, polices, dossiers trop profonds)
```

## Fonctionnalités

- **Barres** (dans cet ordre, centrées) : réseaux sociaux (Pinterest, Flickr, Tumblr, X, YouTube) → menu du site
  (chargé en ligne) terminé par **✦ Mes sites** → barre d'outils : ♫ Musique, Aa Calligraphie (9 polices),
  ⌂ Accueil, ◐ Thèmes (23 thèmes, mémorisés), carnet.
- **Curseur « plume de Bézier »** : la plume trace un chemin vectoriel jalonné de points d'ancrage ; au survol, un cadre de
  sélection à 8 poignées se colle à l'élément avec sa cote (« Ouvrir 320 × 270 ») ; viseur de recadrage sur les images ;
  au clic, rectangle de sélection + confettis géométriques. Curseur normal sur écran tactile.
- **Visionneuse** sur toutes les captures (flèches ← →, Échap, dimensions), **loupe** (touche L), **Exposition** (diaporama).
- **Pellicules** : « Copeaux de pellicule » sur l'accueil (24 captures inclinées, molette = défilement horizontal),
  « Défilé des outils » qui défile en bas de chaque page.
- **Palette Ctrl+K** : recherche tolérante aux fautes dans les outils, familles, morceaux et thèmes.
- **Modules actifs** : rideau « calques de plan » entre les pages, ambilight dans la visionneuse, cartes holographiques,
  onde sonore réelle, carrousel 3D, révélations au défilement, explosions au clic, constellation des dossiers, carnet
  d'explorateur (badges), mini-carte des pages longues, garde-fou de fluidité (allège les effets si l'ordinateur rame).
- **Accessibilité** : contraste vérifié dans les 23 thèmes, navigation au clavier, focus visible ; avec « réduire les
  animations » du système, plus rien ne bouge (ni traînée, ni rideau, ni défilement automatique, ni carrousel).

## Ressources externes et hors-ligne

Chaque page charge, en plus de ses fichiers locaux, des ressources en ligne du site de Pascal (`filedn.eu`) :
`style.css`, `basedusite.css`, `script.js`, `menu.js`, favicons. **Le site reste identique et fonctionnel sans
Internet** : seul le menu en ligne manque alors (le menu local ne garde que « ✦ Mes sites »). Les fichiers locaux sont
chargés après les externes et ont le dernier mot (couleurs critiques verrouillées).

### Correction de `menu.js`

`menu.js` insère son `<nav class="menu">` **à l'intérieur** du premier `<header>` (notre barre d'outils) et
`basedusite.css` le rend collant. `site.js` répare au chargement (puis au `load` et 800 ms après) : ordre
réseaux sociaux → menu → barre d'outils, suppression des doublons et des styles en ligne, ajout de « ✦ Mes sites » en
dernière entrée. Les clics passent par délégation d'événements, pour survivre à la réécriture du HTML par `menu.js`.

## Régénérer le site

Après un ajout ou une suppression dans `32_Scripts/` ou `musique/` :

```powershell
python _site\generer.py
```

Requis : Python 3.12 + Pillow ; ffmpeg/ffprobe (durées et ondes des MP3) ; Node 22+ et Chrome pour les captures
(facultatifs : sans eux, `python _site\generer.py --sans-capture` garde les captures existantes).
Le générateur réécrit seulement `index.html`, `pages/` et les fichiers générés de `_site/`.

Tests (Chrome headless) :

```powershell
node _site\tests\banc.mjs tout
```

```powershell
python _site\tests\verifier_liens.py
```

## Registre des sites (« ✦ Mes sites »)

Le générateur écrit `_site/site.json` et `_site/apercu.jpg`, puis relance
`..\11111111\_Bibliotheque_Sites\actualiser_sites.py`, qui met à jour `sites.js` : la liste de tous les sites
générés, lue par le panneau « ✦ Mes sites » de chacun d'eux.
