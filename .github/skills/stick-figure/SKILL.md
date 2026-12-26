---
name: stick-figure
description: Canvas engine that turns an English "did you know" fact narration (MP3 + narration.json with word times) into a 9:16 animated fact reel in the stick-figure style. A bright cartoon world with thick outlines, a stick person with a big white head as the host, the thing the voice names drawn large, a camera that never stands still, whip transitions, one- or two-word captions on the voice's word times, an underscore and cartoon sound effects made in code. Used by generate-stickman-reel.yml (engine stick-figure); can also be driven by hand.
---

# Stick-figure fact reel kit

The engine is the `/stick-figure` skill of [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills)
by Artem Novitckii (MIT, see `LICENSE`): its canvas helpers, its stick rig, its compositor and its synthesised
instruments. That skill is made for an assistant that writes one reel in a working session and looks at the stills.
Here a reel is written every day with nobody looking, so the engine has a kit on top and a checker around it:

| File | From | What it is |
|---|---|---|
| `engine/web/lib.js`, `chars.js` | the skill, unchanged | easing, keyframes, shapes, text; the stick rig (`drawStick`), faces, arm IK |
| `engine/web/main.js` | the skill, three changes | shots, whip transitions, captions, vignette. No film grain (a 40 s reel was 80 MB), the buffer is reset before every shot, a shot that throws is counted instead of stopping the render |
| `engine/web/kit.js` | ours | camera (`drift`, `jolt`), backgrounds (`bgMeadow`, `bgDesert`, `bgSnow`, `bgNight`, `bgSky`, `bgSea`, `bgCard`, `bgSpace`, `bgRoom`), the figure by name (`figure` with poses and faces), drawn objects (`drawObj`, cut to what is drawn so every object fills its box, with a colour wash `tint` and a silhouette `sil`), words and numbers (`big`, `label`, `counter`, `stamp`, `qmark`, `arrow`, `ruler`, `bars`, `button`, `heart`, `check`, `cross`, `confetti`, `drawPlanet`, `drawDrop`), light (`glow`, `rays`, `sparkles`), and the probe that reports what a shot drew |
| `engine/web/poster.js` | ours | the cover (Thumbnail stage) |
| `engine/tools/render.js` | the skill's, extended | headless Chrome: `stills`, `segments` (one worker of a parallel render), `check` (the report the pipeline judges), `poster` |
| `engine/tools/audio.py` | the skill's instruments, our arrangement | voice + underscore + sound effects from `cues.json` |
| `example/` | ours | a finished reel ("How much does a cloud weigh?") in the shape every reel has; the writer copies its structure |

A reel is a folder `facts/<slug>/`: `shots.js` (the shots, written by an LLM after `pipeline/prompt/CONTRACT_STICKFIGURE.md`),
`objects.json` (the things it shows) and `objects.js` (each drawn as an SVG by its own LLM call), `narration.json`
(lines and word times from `pipeline/tts.py`), `cues.json` (shots and sound cues), `meta.json`.

## By hand

Needs Node 20+, Python 3.10+ with `pip install -r pipeline/stick/requirements.txt`, ffmpeg, and a Chrome
(`CHROME=<path to chrome>`; without it the one Playwright has installed).

```bash
KIT=.github/skills/stick-figure; FACT=$KIT/example        # or $KIT/facts/<slug>
npm ci --prefix $KIT/engine
# the voice: short pauses, the first word on the first frame
python pipeline/tts.py --script $FACT/script.txt --out work --lead-in 0.12 --gap 0.25 --para-gap 0.45 --tail 1.5
# every check, no LLM: does it run, move, stay light, and does everything stand where it may
python pipeline/stick/generate_figure_reel.py --check-only --fact $FACT --reel work/reel --kit $KIT     # stills: work/reel/debug/sheet.png
# picture + sound, then the upload file and the poster
python pipeline/stick/render_figure_reel.py --fact $FACT --voice work/voice.mp3 --reel work/reel --kit $KIT --out work/reel/out/reel.mp4
python pipeline/stick/finalize_reel.py --in work/reel/out/reel.mp4 --out final/reel.mp4 --thumb final/thumb.jpg --total <duration of narration.json>
python pipeline/stick/make_figure_thumb.py --reel work/reel --kit $KIT --fact $FACT --video final/reel.mp4 --out final/thumb.jpg
# single frames while writing shots: from work/reel
node ../../$KIT/engine/tools/render.js stills 1.5,4.2,9.0
```

The example builds in about a minute on a laptop (8 shots, 29.5 s, 6 MB).

## What is checked (pipeline/stick/generate_figure_reel.py)

The shots are run in headless Chrome at many moments; the kit notes every figure, object and word it draws and where.

- It parses and runs: no syntax error, no shot that throws, nothing from the page, the network, the clock or
  `Math.random()`, no `ctx.filter` (a blurred frame takes 10 s without a graphics card).
- The shots tile `[0, TOTAL]`, 1.2 to 7 s each; a frame takes under 0.4 s; no flat frame; every shot moves.
- The host is on screen through the intro (the questions before the answer) and in the last shot, and not in every
  shot. Nothing in the intro shows a word of the answer.
- Every listed object is shown, at least once 380 px wide; every `drawObj` name is listed. Words on screen are short.
- Faces, objects and words stay inside the frame and out of the captions (y 1290-1400); nothing rests on the host's
  head or on another thing. This is measured on the real drawings: once the shots run, the objects are drawn and the
  page is run again. These layout faults send a draft back three times; on the fourth and last attempt the reel is
  made with them and the run says so.

## Look

Poppins Bold. Ink outlines (`#221c22`), bright flat fills, soft contact shadows, slow push-ins with hand-held drift,
whip transitions with motion blur. Captions: white with a dark outline, one or two words, lowercase, no punctuation.
Objects are drawn by the illustrator step in the same doodle look (dark outline, flat fill). No photos, no
copyrighted music.

## Content rules

Two intro questions that speak to the viewer ("Have you ever wondered ...?", then "Do you know ...?"), then the
answer; facts must be true and uncontroversial; no politics, religion-shaming, medical or financial claims; no real
people's likeness. The reel ends on the subscribe + follow shot.
