---
name: low-poly
description: A three.js stage that plays a fact narration as a 9:16 low-poly 3D scene in the look of a PlayStation 1 game (360 x 640 pixels shown 3x, snapped vertices, dithered colour, textures drawn in code). Thirteen places, people and creatures built from short recipes, sixty props and fifty actions; a video is one JSON stage plan, no code. Used by generate-fact-video.yml (style lowpoly); can also be driven by hand.
---

# Low-poly fact reel kit

The look is the recipe of the `/low-poly` skill of [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills)
by Artem Novitckii (MIT, see `LICENSE`): the picture is rendered at 360 x 640 and shown three times as large with hard
pixels, every vertex is snapped to the pixel grid, colours are cut to 15 bit with an ordered dither, textures are drawn in
code at 16 to 64 pixels, and models are a few boxes, cones and cylinders. The shader patch, the texture helpers and the
5 x 7 bitmap font in `engine/web/ps1.js` are that skill's.

That skill is made for an assistant that writes the code of one scene in a working session and looks at the stills. Here
a reel is made every day with nobody looking and by a writer that cannot see, so nothing is written per video. The scene
code is a kit, and a video is a plan that names things of the kit:

| File | What it is |
|---|---|
| `engine/web/ps1.js` | renderer, the PS1 materials, pixel textures, bitmap font, shape helpers (the skill's recipe) |
| `engine/web/places.js` | the 13 places (street room lab forest field desert snow beach city space arena cave void), each by day, dusk or night |
| `engine/web/people.js` | a person from a recipe (colours, hair, face, build, extras) and the pixel faces all actors share |
| `engine/web/creatures.js` | a creature from a recipe (10 bodies; ears, tail, wings, arms, eyes, mouth, pattern, spikes) |
| `engine/web/props.js` | 62 props (orb, capsule, sword, watch, gauntlet, screen, rocket, planet, portal, ...) |
| `engine/web/tracks.js` | the 50 actions (`enter`, `swap`, `beam`, `melt`, `wear`, `count`, ...) compiled into keyed channels, so any moment can be drawn on its own |
| `engine/web/fx.js` | flashes, sparks, beams, auras, tags of pixel letters over a head, weather |
| `engine/web/stage.js` | builds the scenes of `window.REEL`, frames the camera on whoever acts, draws the frame with the spoken words; `window.frame(t)`, `window.probe(t)` |
| `engine/web/vendor/` | three.js r169 (MIT), so a run downloads nothing |
| `example/` | a finished reel ("Why does Gengar hide in your shadow?"): the plan, the script and the voice's word times |

The Python side is `pipeline/explainer/`: `lowpoly_words.py` (the words a plan may use and what other words are taken
to mean), `lowpoly_plan.py` (a plan as a writer sends it becomes a reel the stage can always play; what had to be
changed is noted), `lowpoly.py` (asks for the plan, checks the picture in a browser, makes the poster, renders with one
browser per core). The writer's instructions are `pipeline/prompt/CONTRACT_LOWPOLY.md`.

## The plan

```json
{"cast": {"boy": {"kind": "person", "top": "#3a6ee0", "hairStyle": "cap", "accent": "#e0403c"},
          "ghost": {"kind": "creature", "body": "ball", "color": "#7a54c0", "ears": "pointed", "eyes": "slant", "mouth": "grin", "size": "big"}},
 "scenes": [{"id": "s1", "place": "street", "light": "night", "effect": "fog", "camera": ["wide", "close"],
             "cast": {"boy": "left", "ghost": "right"},
             "beats": [{"at": "Why", "who": "boy", "do": "enter"}, {"at": "shadow", "who": "ghost", "do": "appear"}]}]}
```

`at` is a word the narrator says in that scene: the action starts as he says it. A plan is never refused for a word:
"jungle" is played in the forest, "attack" is a hit, a colour name becomes its hex, a beat by someone who is not in the
cast is left out, a scene without movement is given some, and a camera shot is cut to the scene's length.

## By hand

Needs Python 3.10+ with `pip install playwright Pillow` and `playwright install chromium` (or `CHROME=<path to chrome>`),
and ffmpeg. No graphics card: WebGL runs in software.

```
python pipeline/explainer/lowpoly.py --example --out work/lowpoly                  # the example, without sound
python pipeline/explainer/lowpoly.py --plan plan.json --script script.json --timing timing.json --voice voice.wav --out work/lowpoly
python pipeline/explainer/make_video.py --topic "Why ...?" --format short --style lowpoly --out work     # the whole video (needs the Meta AI endpoint)
```

Open `engine/web/index.html?play` over a local web server (with a `reel.js` beside it, `window.REEL = {...}`) to watch a
reel in the browser.

## Why the camera stands still

A picture of pixel noise that shifts as a whole in every frame is expensive to encode: with the skill's gently swaying
camera a 56 second reel was 66 MB. The camera here moves only in the shots that ask for it (`orbit`, `push`, `follow`),
the dither is half as strong, and the encoder is capped at 2.6 Mbit/s: the same reel is 9 MB.
