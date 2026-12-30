<p align="center"><img src="docs/images/title.jpg" alt="Écran titre de Halewater : une rue pavée au couchant, deux habitants qui bavardent près du marché" width="100%"></p>

<h1 align="center">Halewater</h1>

<p align="center">Un jeu narratif à la première personne dans une ville thermale fantasy, fait avec Unity 6.<br>
<a href="https://www.altaxia.fr/projets/halewater/">Page du projet</a> · <a href="https://halewater-demo.vercel.app">Démo web en Three.js</a> · <a href="README.md">Read in English</a></p>

On hérite d'une maison à Halewater, la ville où la noblesse du royaume vient se soigner. La clé est à la forge, un parent a laissé des lettres sur la table, et les gens qu'on rencontre cachent leurs mains. Ici, la magie marque ceux qui s'en servent, et le bureau du recensement note les noms.

Ce qu'on dit, et à qui, mène à l'une des quatre fins.

| | |
|---|---|
| ![La place du marché et ses étals au couchant](docs/images/market.jpg) | ![Bran le forgeron, son marteau à la main](docs/images/bran.jpg) |
| ![Les thermes, la vapeur au-dessus du grand bassin](docs/images/baths.jpg) | ![La taverne, éclairée par la cheminée et une bougie](docs/images/tavern.jpg) |
| ![Mira derrière la balance de son herboristerie](docs/images/mira.jpg) | ![Une conversation avec sœur Ilse dans la chapelle, avec deux réponses possibles](docs/images/dialogue.jpg) |

## Dans le jeu

- Une rue avec sa place du marché, et sept intérieurs : forge, taverne, herboristerie, recensement, thermes, chapelle et maison du joueur.
- Dix-neuf habitants à rencontrer. Ils vont d'un poste à l'autre, bavardent entre eux, s'écartent au passage et râlent quand on les bouscule.
- Des dialogues à choix, des lettres à lire, et un carnet qui garde ce qu'on a appris de chacun et la confiance qu'il nous accorde.
- Une maison à garnir avec dix objets, offerts par les habitants ou trouvés en chemin.
- Clavier, souris et manette.

Le jeu est en français.

## Le rendu peint

L'image est rendue avec URP, puis repeinte avant l'affichage de l'interface. Un filtre de Kuwahara anisotrope suit le sens des formes pour poser la touche. Une dernière passe encre les silhouettes et les creux, éclaircit les arêtes et teinte les ombres et les lumières.

| Sans la passe peinte | Avec la passe peinte |
|---|---|
| ![Bran dans sa forge sans la passe peinte](docs/images/paint-off.jpg) | ![La même vue de Bran avec la passe peinte](docs/images/paint-on.jpg) |

Le code est dans [`Peinture.shader`](Assets/_Project/Shaders/Peinture.shader) et [`Peinture.cs`](Assets/_Project/Scripts/Runtime/Peinture.cs).

## La fabrication de la ville

```mermaid
flowchart LR
  A[Scripts Python<br>murs, poutres, pavés] --> B[Blender Cycles<br>lumière cuite par sommet]
  B --> C[Importeur Unity maison<br>fichiers .vmsh]
  C --> D[Scripts d'éditeur<br>montage des 8 scènes]
  D --> E[URP et passe peinte]
```

Aucune scène n'est montée à la main. Les scripts Python de [`Source/decor`](Source/decor) modélisent les bâtiments pièce par pièce, Blender calcule la lumière du ciel, du soleil et des flammes pour chaque sommet, puis des scripts d'éditeur assemblent les scènes dans Unity. Un même fichier de recettes, [`Source/matieres.py`](Source/matieres.py), décrit les matières pour Blender et pour Unity.

Deux techniques allègent le calcul de l'image :

- [`OmbreFixe.cs`](Assets/_Project/Scripts/Runtime/OmbreFixe.cs) dessine une seule fois par lieu l'ombre du soleil sur le décor immobile. Seuls les habitants restent dans l'ombre recalculée à chaque image.
- [`Visibilite.cs`](Assets/_Project/Scripts/Runtime/Visibilite.cs) n'affiche que le décor visible depuis la zone où se tient le joueur, d'après des relevés faits dans l'éditeur.

Ensemble, elles font passer la rue de 53 à 39 ms par image sur mon PC de développement, et la taverne de 55 à 35 ms.

## Ouvrir le projet

1. Cloner le dépôt (environ 550 Mo).
2. Ouvrir le dossier avec Unity 6000.0.85f2. Le premier import prend environ quinze minutes.
3. Ouvrir `Assets/_Project/Scenes/Rue.unity` et lancer Play.

Pour construire l'application Windows depuis Git Bash :

```bash
bash Source/unity.sh Halewater.Edition.Livraison.Livrer build
```

Le résultat arrive dans `Build/Halewater.exe`.

| Action | Clavier et souris | Manette |
|---|---|---|
| Se déplacer | ZQSD (WASD en QWERTY) ou flèches | Stick gauche |
| Regarder | Souris | Stick droit |
| Courir | Maj gauche | Clic du stick gauche |
| Parler, lire, ouvrir | E ou clic gauche | Bouton du bas |
| Carnet | Tab | Bouton du haut |
| Pause | Échap | Start |

## Organisation du dépôt

| Dossier | Contenu |
|---|---|
| `Assets/_Project/Scripts/Runtime` | Le jeu : joueur, habitants, dialogues, relations, interface, rendu |
| `Assets/_Project/Scripts/Editor` | Importeurs, montage des scènes, relevés de visibilité, photos, construction |
| `Assets/_Project/Shaders` | Décor, personnages, verre, eau, vapeur, passe peinte |
| `Source/decor` | Générateurs Python de la ville et des intérieurs, et cuisson de la lumière dans Blender |
| `Source/personnages` | Conversion des personnages et grilles de marche |
| `Source/textes` | Dialogues, récit et relations |

Les modèles d'origine des personnages ne sont pas dans le dépôt, donc les scripts qui les convertissent ne peuvent pas être relancés d'ici. Leurs versions converties y sont.

## État

L'histoire se joue du début à la fin. Les textes sont encore en relecture et le travail sur la fluidité continue.

Halewater a commencé en démo web Three.js, où des habitants pilotés par IA répondent de vive voix au joueur. La version Unity garde la ville, l'histoire et les personnages, avec des dialogues écrits.

## Crédits et droits

- Jeu, histoire et code : Altaxia
- Textures photographiées et ciel : [Poly Haven](https://polyhaven.com), CC0. Les autres textures sont calculées par les scripts, voir [`SOURCES.md`](Assets/_Project/Art/Textures/SOURCES.md).
- Police : [Eczar](https://github.com/rosettatype/eczar), SIL Open Font License
- Animations des corps : [Mixamo](https://www.mixamo.com), pour ce jeu uniquement

Ce dépôt n'a pas de licence libre. Le code peut être lu et le projet lancé ; pour réutiliser quelque chose, merci de demander.
