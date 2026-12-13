# UBC Austin 2026 — l'édit DeVinci Blockchain

Édit vidéo du voyage de **DeVinci Blockchain** à la **University Blockchain Conference (UBC 2026)**, à Austin au Texas (20-21 novembre 2026).
On a voulu un montage dans le style des édits « esdeeKid » : noir et blanc très contrasté, coupes calées sur le beat, flashs, négatifs, whip pans, écrans partagés, quelques touches de couleur (orange UBC, vert), une intro animée façon *text match cut* et une outro avec les partenaires de l'événement.

Tout le montage est **fait par code** (Python + OpenCV + FFmpeg), sans logiciel de montage. La timeline, les effets, l'étalonnage, les animations et le mixage son sont décrits dans les scripts de [`code/`](code/). On peut donc tout régénérer, modifier un plan ou changer un timing en éditant un fichier texte.

> **Version actuelle : V3**, dans [`versions/austin_edit_v3.mp4`](versions/austin_edit_v3.mp4). Elle dure 28,7 s : 22,7 s d'édit puis 6 s d'outro.

---

## Sommaire

1. [Les versions](#1-les-versions)
2. [Structure du repo](#2-structure-du-repo)
3. [Le montage V3 plan par plan](#3-le-montage-v3-plan-par-plan)
4. [Comment ça marche](#4-comment-ça-marche)
5. [Régénérer la vidéo](#5-régénérer-la-vidéo)
6. [Modifier le montage](#6-modifier-le-montage)
7. [Sources, références et liens](#7-sources-références-et-liens)
8. [Historique des retours](#8-historique-des-retours)
9. [Crédits et droits](#9-crédits-et-droits)

---

## 1. Les versions

| Version | Durée | Fichier | Contenu |
|---|---|---|---|
| **V1** | 50,4 s | [`versions/austin_edit_v1.mp4`](versions/austin_edit_v1.mp4) | Premier montage noir et blanc calé sur le morceau. Il est fait à partir de copies 720p des rushs, avec une carte de fin en texte. |
| **V2** | 39,5 s | [`versions/austin_edit_v2.mp4`](versions/austin_edit_v2.mp4) | Intro « articles surlignés » sur papier, rushs drone, rendu 1080p depuis les originaux, outro avec le logo DVB et le carrousel des 21 partenaires. Les photos sont retirées, sauf celle des 4 devant le kakemono. |
| **V3** | 28,7 s | [`versions/austin_edit_v3.mp4`](versions/austin_edit_v3.mp4) | Édit raccourci à 22,7 s. L'intro est refaite façon *textmatchcut*, beaucoup plus rapide. Le logo UBC apparaît simplement (fondu et balayage en dégradé). Le son est la musique seule, avec un filtre qui s'ouvre jusqu'au drop. L'outro passe sur le drapeau qui flotte. |

Les fichiers de `versions/` sont en 720p pour rester légers. Les masters 1080p (`austin_edit_v1/v2/v3.mp4`) sont dans le dossier de travail d'origine (`austin-edit/`), voir plus bas.

---

## 2. Structure du repo

```
ubc-austin-2026-edit/
├── README.md
├── requirements.txt
├── versions/                  # les 3 versions livrées (720p)
├── code/
│   ├── edl.py   edl2.py   edl3.py      # les timelines (EDL) de V1, V2 et V3
│   ├── engine.py engine2.py engine3.py # moteurs de rendu (vidéo + son) de V1, V2 et V3
│   ├── gfx.py                          # animations V2 (intro papier, outro DVB + partenaires)
│   └── gfx3.py                         # animations V3 (intro text match cut, outro sur drapeau)
├── assets/
│   ├── logos/                 # logo UBC (complet, calques blanc et orange), logo DeVinci Blockchain UBC Austin 2026
│   ├── sponsors/              # les 21 logos partenaires 2026, détourés en blanc (PNG transparent)
│   ├── flag_outro.mp4         # drapeau recadré et nettoyé, utilisé en fond de l'outro
│   ├── intro_v3.mp4           # intro V3 rendue seule (4,3 s)
│   ├── outro_v3.mp4           # outro V3 rendue seule (6 s)
│   └── photo_groupe_kakemono_hq.jpg   # la photo des 4 devant le kakemono (débruitée + agrandie)
├── references/
│   ├── edits/                 # les 2 édits de référence (style esdeeKid)
│   ├── musique_clip_esdeekid_bande_son.mp4   # le clip du morceau utilisé comme bande-son
│   ├── animation/             # référence de l'animation « surlignage » + captures du site et de X
│   └── drapeau_source.mp4     # enregistrement d'origine du drapeau
└── docs/
    ├── contact-sheets/        # planches-contacts : rushs, drone, présentation de Hugo, références, V3
    ├── animation-stills/      # images clés des animations (V2 et V3)
    └── rushs_inventory.txt    # liste de tous les rushs utilisés (non inclus dans le repo)
```

**Les rushs ne sont pas dans le repo.** Ils pèsent environ 4,5 Go et un fichier ne peut pas dépasser 100 Mo sur GitHub. Ils restent dans le dossier de travail `austin-edit/` :

- 51 vidéos iPhone `IMG_xxxx.MOV`, dont la présentation complète de Hugo sur scène, `IMG_4038-001.MOV` (5 min 27, 4K, 3,1 Go) ;
- 15 photos (HEIC, JPG et PNG) ;
- `Rushs drone Austin (videos)/` : 13 vidéos DJI en 4K (D-Log, Normal et Vertical), filmées par Alexandre.

La liste complète est dans [`docs/rushs_inventory.txt`](docs/rushs_inventory.txt).

---

## 3. Le montage V3 plan par plan

Tempo : **140 BPM**, soit un beat toutes les 0,4286 s. Le drop tombe à **4,29 s**. Toutes les coupes sont calées sur la grille de beats, au beat, au demi-beat ou au quart de beat.

| Temps | Section | Contenu |
|---|---|---|
| 0 → 2,57 s | Intro *text match cut* | 20 « pages web » différentes : fond blanc, crème, gris ou sombre, avec 9 polices. La phrase **University Blockchain Conference**, surlignée en orange UBC, reste fixe au centre. Le reste de la page est flou. Les cartes durent d'abord ½ beat, puis ¼ de beat, avec une poussée caméra continue. |
| 2,57 → 4,29 s | Logo UBC | Fond noir. Le logo officiel apparaît avec un balayage en dégradé de gauche à droite et un léger zoom, puis « AUSTIN, TX · NOV 20-21, 2026 » s'affiche. Un flash blanc lance le drop. |
| 4,29 → 7,3 s | Drop / Austin | Drone sur la skyline, ralenti 120 fps de la roue du pick-up, Challenger, Uber, tours dans le brouillard (drone), drapeau du Texas. |
| 7,3 → 9,4 s | Conférence | Plan large de la salle, Jenga géant, **photo des 4 devant le kakemono** (flash et négatif), Hugo sur scène en écran partagé, tables du hackathon. |
| 9,4 → 15,9 s | Nuit | Tesla en triptyque vert, terrain de basket, ralenti 120 fps, soirées (négatifs, stroboscope, laser vert), rues, lever de soleil et brouillard (drone). |
| 15,9 → 19,3 s | Break | Hugo en gros plan au ralenti, « ARDOISE » puis « BEST USE OF ARC » qui s'écrivent, puis l'écran du prix en saccades. |
| 19,3 → 22,7 s | Re-drop | 12 coupes au demi-beat (In-N-Out, River Walk, drones…), puis arrêt sur la photo des 4. |
| 22,7 → 28,7 s | Outro | Logo DeVinci Blockchain UBC Austin 2026 avec un reflet doré, puis le logo UBC, « 2026 PARTNERS » et 3 rangées de logos partenaires qui défilent en boucle, en sens alternés. Le tout passe sur le drapeau qui flotte, en noir et blanc assombri. |

Le son est **uniquement la musique**. On prend le passage de 0:06 à 0:30 du clip, puis on enchaîne directement sur le break (vers 0:50), sur une fin de mesure. La musique est filtrée en passe-bas pendant l'intro et le filtre s'ouvre jusqu'au drop. Elle s'éteint en fondu pendant l'outro.

---

## 4. Comment ça marche

### Le pipeline

```
rushs originaux (4K HEVC, 24/30/60/120 fps, drone D-Log)
        │  engine3.py prep  → extrait UNIQUEMENT les segments utilisés, en 1080p (dossier _work/hq/)
        ▼
EDL (edl3.py) ── liste des plans : source, point d'entrée, vitesse, recadrage, zoom, look, effets
        │
        ├── gfx3.py intro / outro → animations rendues à part (_work/v3/intro.mp4, outro.mp4)
        ▼
engine3.py render → rendu image par image par blocs de 2 s (OpenCV), en 1080p 30 fps
engine3.py audio  → montage musical, filtre d'intro, fondu (mix.wav)
engine3.py mux    → concaténation + son → austin_edit_v3.mp4
```

### L'étalonnage (les « looks »)

Pour chaque plan, le moteur fait d'abord des **auto-niveaux** : il mesure les percentiles 1 % et 99,3 % sur la première image. Ça permet de traiter de la même façon les rushs iPhone et le D-Log plat du drone. Ensuite il applique une **courbe en S** très contrastée (gamma 1,6) en niveaux de gris.

| Look | Rendu |
|---|---|
| `bw` | Noir et blanc contrasté, noirs bouchés (par défaut) |
| `soft` | Noir et blanc plus doux (break, brouillard) |
| `neg` | Négatif |
| `green` | Noir et blanc teinté vert (Tesla, lasers) |
| `none` | Pas d'étalonnage (animations) |

Sur toutes les images, le moteur ajoute ensuite du **grain** et un **vignettage** léger.

### Les effets disponibles (`fx` dans l'EDL)

`flash` (flash blanc en tête de plan) · `neg_head` (2 images en négatif en tête) · `strobe` (alternance négatif / positif toutes les 2 images) · `rgb` (décalage des couches de couleur) · `whip_out` / `whip_in` (whip pan avec flou de mouvement entre deux plans) · `shake` / `shake_s` (tremblement caméra) · `stutter` (saccade, image répétée toutes les 3) · `sp` (vitesse : `0.25` = ralenti ×4 sur les rushs 120 fps, `3` = accéléré ×3 pour les drones) · `z=(z0, z1)` (zoom animé) · `y` (cadrage vertical des plans verticaux) · `rot` (redresse les plans filmés de travers) · `SPLIT` (écran partagé en 2 ou 3 panneaux, avec apparition décalée).

### Les animations (`gfx3.py`)

- **Intro *text match cut*** : chaque « page » est dessinée avec Pillow (polices URW et DejaVu). Le moteur ajoute un flou de profondeur de champ autour de la ligne centrale et une poussée caméra commune à toutes les cartes. Le principe est le même que sur [textmatchcut.io](https://textmatchcut.io/).
- **Logo UBC** : on part du SVG officiel du site UBC, rendu en PNG haute définition. Il apparaît avec un masque en dégradé, une montée d'opacité et un léger zoom.
- **Outro** : le logo DVB est détouré automatiquement (le noir devient transparent) et un reflet doré passe dessus. Les logos partenaires viennent de la capture de la page *Our Sponsors* : chacun est détouré et converti en blanc monochrome. Ils sont montés en 3 bandes qui bouclent, avec des fondus sur les bords, au-dessus du drapeau en noir et blanc.

---

## 5. Régénérer la vidéo

### Prérequis

- Python 3.10 ou plus récent, et **FFmpeg 4.4 ou plus récent** dans le PATH
- `pip install -r requirements.txt`
- Polices : `fonts-urw-base35` et `fonts-dejavu`. Elles sont installées par défaut sur la plupart des Linux ; sinon : `sudo apt install fonts-urw-base35 fonts-dejavu`.

### Organisation attendue

Les scripts utilisent le dossier de travail d'origine. Ce chemin est réglé par la variable `ROOT` en tête de `gfx.py` et de `engine3.py` (`~/mnt/austin-edit/_work`) ; adapte-le à ton disque.

```
austin-edit/                 ← rushs IMG_*.MOV, IMG_4038-001.MOV, photos, "Rushs drone Austin (videos)/", logo/
└── _work/
    ├── *.py                 ← copier ici le contenu de code/
    ├── assets/              ← copier ici assets/logos/*.png → assets/, assets/sponsors/, flag.mp4 (= assets/flag_outro.mp4)
    ├── photos_hq/IMG_4082.jpg   (= assets/photo_groupe_kakemono_hq.jpg)
    └── audio/music_full.wav     ← bande-son : ffmpeg -i references/musique_clip_esdeekid_bande_son.mp4 -vn -ar 48000 -ac 2 _work/audio/music_full.wav
```

### Commandes (V3)

```bash
cd austin-edit/_work
python3 gfx3.py intro                 # → v3/intro.mp4
python3 gfx3.py outro                 # → v3/outro.mp4
python3 engine3.py prep 600           # extrait les segments 1080p utilisés depuis les originaux
python3 engine3.py audio              # → render3/mix.wav
python3 engine3.py render 3600        # rendu par blocs (reprend là où il s'est arrêté)
python3 engine3.py mux austin_edit_v3.mp4
python3 engine3.py sheet austin_edit_v3.mp4   # planche-contact de contrôle
```

Pour des aperçus rapides des animations : `python3 gfx3.py still intro 0.3 1.5 2.8 4.0`.

Comptez environ 3 min de rendu sur une machine à 4 cœurs. Le rendu se fait par blocs de 2 s mis en cache : pour refaire un passage, il suffit de supprimer les blocs concernés dans `render3/`.

---

## 6. Modifier le montage

Tout se passe dans **`edl3.py`**. Chaque ligne décrit un plan :

```python
add(B(13), B(14), "IMG_4033", 1.5)                                  # du beat 13 au beat 14 : IMG_4033 à partir de 1,5 s
add(B(0),  B(2),  "D:0035", 2.0, sp=3, z=(1.18, 1.0), fx=["flash"]) # drone n°0035 accéléré ×3, zoom arrière, flash
add(B(8),  B(10), "P:IMG_4082", 0, fx=["flash", "neg_head"])        # photo
add(B(10), B(11), "SPLIT", 0, panels=[("H", 102.0), ("H", 155.0)])  # écran partagé (H = présentation de Hugo, temps absolu)
rapid(16, 0.5, [("IMG_9759", 1.0), ("IMG_9777", 0.5, {"look": "green"})])  # suite de plans au demi-beat
```

Les sources s'écrivent ainsi :
- `IMG_xxxx` : vidéo iPhone ;
- `D:00xx` : drone (numéro du fichier DJI) ;
- `H` : présentation de Hugo ;
- `P:IMG_xxxx` : photo ;
- `X3:intro` / `X3:outro` : animations.

Les textes à l'écran sont dans `TXT`. La durée se règle avec `MAIN`, le nombre de beats avant le break. Garde une valeur alignée sur les mesures : 23, 27, 31…

Après une modification : `engine3.py prep` (nouveaux segments), puis supprimer `render3/c*.mp4`, puis `render`, `audio` et `mux`.

---

## 7. Sources, références et liens

- **Style visé** : les édits du rappeur **esdeeKid** (voir `references/edits/`)
- **Bande-son** : morceau d'esdeeKid, extrait de son clip (`references/musique_clip_esdeekid_bande_son.mp4`)
- **Animation d'intro** : référence de surlignage dans `references/animation/`, et l'outil [textmatchcut.io](https://textmatchcut.io/)
- **UBC** : [universityblockchain.org](https://www.universityblockchain.org/). Le logo officiel (SVG) vient du code source public du site : [github.com/shashank-kalluri/mbc-site](https://github.com/shashank-kalluri/mbc-site) (`public/university_blockchain_conference_logo.svg`)
- **Partenaires 2026** : capture de la section *Our Sponsors* du site. Il y en a 21 : Solana Foundation, Circle, Gemini, 1inch, Akash, team1, bittensor, BNB Chain, Coinbase, Colosseum, Franklin Templeton, Ledger, Meteora, Monad, MoonPay, No Limit Holdings, Stand With Crypto, Superteam, Tangem, USC Marshall, plus un logo TV sans nom
- **Logo DeVinci Blockchain UBC Austin 2026** : `assets/logos/devinci_blockchain_ubc_austin_2026.jpeg`

---

## 8. Historique des retours

**V1 → V2**
- Ramener la durée à 30-40 s, en priorisant les vidéos (les photos sautent en premier, sauf celle des 4 devant le kakemono).
- Améliorer la qualité de l'image (rendu depuis les originaux).
- Ajouter une intro animée façon « articles surlignés » autour de l'UBC.
- Mettre le vrai logo DVB à la fin et faire défiler les partenaires.
- Intégrer les rushs drone d'Alexandre.

**V2 → V3**
- Ramener l'édit à 20-25 s, outro en plus.
- Intro beaucoup plus rapide, sur le modèle de textmatchcut.io.
- Apparition du logo UBC plus simple et plus claire (fondu / dégradé).
- Supprimer les bruitages synthétiques, jugés trop « robotiques ». On ne garde que la musique.
- Ajouter le drapeau qui flotte à l'outro.

---

## 9. Crédits et droits

- Images : l'équipe DeVinci Blockchain à UBC 2026. Drone : Alexandre. Pitch d'Ardoise sur scène : Hugo.
- Montage, étalonnage, animations et code : réalisés avec Claude (Anthropic), pour DeVinci Blockchain.
- ⚠️ **La musique est protégée par le droit d'auteur.** Ce repo doit rester privé ou interne. Pour une publication, utilisez la bibliothèque musicale d'Instagram ou de TikTok, ou une musique libre de droits. Sur YouTube ou LinkedIn, la vidéo risque d'être signalée ou mise en sourdine.
- Les logos UBC, DeVinci Blockchain et partenaires appartiennent à leurs propriétaires respectifs.
