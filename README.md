<p align="center"><img src="docs/images/title.jpg" alt="Halewater title screen: a cobbled street at sunset, two townspeople chatting by the market" width="100%"></p>

<h1 align="center">Halewater</h1>

<p align="center">A first-person narrative game set in a fantasy spa town, made with Unity 6.<br>
<a href="https://www.altaxia.fr/projets/halewater/">Project page</a> · <a href="https://halewater-demo.vercel.app">Three.js web demo</a> · <a href="README.fr.md">Lire en français</a></p>

You inherit a house in Halewater, a town where the kingdom's nobles come to be cured. The key is at the forge, a relative has left letters on the table, and the people you meet hide their hands. In this town magic leaves marks on whoever uses it, and the census office is writing down names.

What you say, and to whom, leads to one of four endings.

| | |
|---|---|
| ![The market square and its stalls at sunset](docs/images/market.jpg) | ![Bran the blacksmith holding his hammer](docs/images/bran.jpg) |
| ![The baths, with steam over the main pool](docs/images/baths.jpg) | ![The tavern, lit by its fireplace and a candle](docs/images/tavern.jpg) |
| ![Mira behind the scales of her herbalist's shop](docs/images/mira.jpg) | ![A conversation with Sister Ilse in the chapel, with two possible answers](docs/images/dialogue.jpg) |

## What is in the game

- One street with its market square, and seven interiors: forge, tavern, herbalist's shop, census office, baths, chapel and the player's house.
- Nineteen residents to meet. They walk between their posts, chat with each other, step aside when you pass and grumble when you bump into them.
- Dialogue with choices, letters to read, and a notebook that records what you learned about each person and how much they trust you.
- A house to furnish with ten objects, given by the residents or found along the way.
- Keyboard, mouse and gamepad.

The game is in French.

## The painted look

The frame is rendered in URP, then repainted before the interface is drawn. An anisotropic Kuwahara filter follows the direction of the shapes to lay down brush strokes, and a last pass inks the outlines and the creases, lightens the edges and tints shadows and highlights.

| Without the paint pass | With the paint pass |
|---|---|
| ![Bran in his forge without the paint pass](docs/images/paint-off.jpg) | ![The same view of Bran with the paint pass](docs/images/paint-on.jpg) |

The code is in [`Peinture.shader`](Assets/_Project/Shaders/Peinture.shader) and [`Peinture.cs`](Assets/_Project/Scripts/Runtime/Peinture.cs).

## How the town is built

```mermaid
flowchart LR
  A[Python scripts<br>walls, beams, cobbles] --> B[Blender Cycles<br>light baked per vertex]
  B --> C[Custom Unity importer<br>.vmsh files]
  C --> D[Editor scripts<br>assemble the 8 scenes]
  D --> E[URP and paint pass]
```

No scene is assembled by hand. Python scripts in [`Source/decor`](Source/decor) model the buildings piece by piece, Blender computes sky light, sunlight and flames for each vertex, and Unity editor scripts assemble the scenes from the result. The same recipe file, [`Source/matieres.py`](Source/matieres.py), describes the materials for both Blender and Unity.

Two techniques keep the frame time down:

- [`OmbreFixe.cs`](Assets/_Project/Scripts/Runtime/OmbreFixe.cs) draws the sun shadow of the static scenery once per place. Only the residents stay in the shadow computed every frame.
- [`Visibilite.cs`](Assets/_Project/Scripts/Runtime/Visibilite.cs) shows only the scenery visible from the area where the player stands, using surveys made in the editor.

Together they took the street from 53 to 39 ms per frame on my development PC, and the tavern from 55 to 35 ms.

## Open the project

1. Clone the repository (about 550 MB).
2. Open the folder with Unity 6000.0.85f2. The first import takes about fifteen minutes.
3. Open `Assets/_Project/Scenes/Rue.unity` and press Play.

To build the Windows application from Git Bash:

```bash
bash Source/unity.sh Halewater.Edition.Livraison.Livrer build
```

The result goes to `Build/Halewater.exe`.

| Action | Keyboard and mouse | Gamepad |
|---|---|---|
| Move | WASD (ZQSD on a French keyboard) or arrows | Left stick |
| Look | Mouse | Right stick |
| Run | Left Shift | Left stick press |
| Talk, read, open | E or left click | South button |
| Notebook | Tab | North button |
| Pause | Escape | Start |

## Repository layout

| Folder | Content |
|---|---|
| `Assets/_Project/Scripts/Runtime` | The game: player, residents, dialogue, relationships, interface, rendering |
| `Assets/_Project/Scripts/Editor` | Importers, scene assembly, visibility surveys, screenshots, build |
| `Assets/_Project/Shaders` | Scenery, characters, glass, water, steam, paint pass |
| `Source/decor` | Python generators for the town and the interiors, and the Blender light bake |
| `Source/personnages` | Character conversion and walkable grids |
| `Source/textes` | Dialogue, story and relationship data |

Code comments and identifiers are in French. The original character models are not in the repository, so the scripts that convert them cannot be run again from here. Their converted versions are included.

## Status

The story can be played from start to finish. Texts are still being proofread and performance work continues.

Halewater began as a Three.js web demo that explores AI-driven residents, who answer the player out loud. The Unity version keeps the town, the story and the characters, with written dialogue.

## Credits and rights

- Game, story and code: Altaxia
- Photographed textures and sky: [Poly Haven](https://polyhaven.com), CC0. The other textures are computed by the scripts, see [`SOURCES.md`](Assets/_Project/Art/Textures/SOURCES.md).
- Typeface: [Eczar](https://github.com/rosettatype/eczar), SIL Open Font License
- Body animations: [Mixamo](https://www.mixamo.com), for use in this game only

This repository has no open source licence. You are welcome to read the code and run the project; please ask before reusing it.
