---
name: stickman-reel
description: Remotion kit that turns an English "did you know" fact narration (MP3 + narration.json) into a 9:16 animated fact reel that shows the object it talks about, drawn as an SVG illustration, presented by a classic hand-drawn stickman, with synced captions. Used by generate-stickman-reel.yml; can also be driven by hand.
---

# Stickman fact reel kit (the classic engine)

Since 27 Dec 2026 `generate-stickman-reel.yml` draws the reel with the stick-figure engine (`.github/skills/stick-figure`). This kit is still wired in as engine `classic` (workflow input `engine`, repository variable `STICKMAN_ENGINE`).

Turns a **voice MP3 + `narration.json`** (from `pipeline/tts.py`) into a vertical video (1080×1920, 30 fps) in a stickman fact style: the thing the voice talks about drawn big on a flat bright background, a classic hand-drawn stickman as the host (very big round head with a hair tuft, oval eyes, brows, wide smile, hair-thin limbs, glove hands) where it has something to do, a caption card at the bottom, a small tag chip at the top and a subscribe/follow ending. In the Action the story files (`src/data.ts`, `src/scenes.tsx`) are written by an LLM following `pipeline/prompt/CONTRACT_STICKMAN.md`, which also lists the objects the scenes show (`objects.json`); each object is then drawn by its own LLM call into `src/objects.ts`. This file is the human cheat-sheet for the same kit.

All code is in `template/` (a ready Remotion project). The files in `src/data.ts`, `src/scenes.tsx` and `src/objects.ts` (with `objects.json`) are an EXAMPLE (Venus fact); replace their contents completely for a new reel.

## Procedure
1. `cd template && npm ci`.
2. Voice: `cp <voice.mp3> public/voice.mp3`; `node prepare.mjs <TOTAL>` (fonts → `public/fonts`, procedural SFX + ambient pad → `public/sfx`); `python tools/make_rms.py public/voice.mp3 src/rms.json`.
3. Timing from `narration.json`: one line per paragraph with `t0`, `t1` (and `pause_before` if the script used `[pause N]`). `TOTAL` = the `duration` field (last `t1` + ≈1.5 s, rounded).
4. Write `src/data.ts` (`TOTAL`, `CAPS`, `SPEAK`, `SCENE_TAGS`, `SFX`), `src/scenes.tsx` (one component per scene + `SCENES`) and `src/objects.ts` (`OBJECTS`: name -> the inside of an `<svg viewBox="0 0 400 400">`, one entry per thing the scenes show with `<Obj>`).
5. `npx tsc --noEmit`; render one still per scene (`npx remotion still src/index.ts StoryVideo out/f.png --frame N --props '{"still":true}'`) and look at them; or run every automated check without an LLM: `python pipeline/stick/generate_stick_reel.py --check-only --topic "<q>" --narration <narration.json> --project template --kit . --slug <slug>`.
6. `npx remotion render src/index.ts StoryVideo out/reel.mp4 --codec h264 --crf 20 --overwrite`; `python pipeline/stick/finalize_reel.py --in out/reel.mp4 --out final.mp4 --thumb thumb.jpg --total <TOTAL>`.
7. Poster (the cover on Instagram, the thumbnail on YouTube): `python pipeline/stick/make_thumb.py --project template --fact <folder with meta.json, narration.json, objects.json> --out thumb.jpg`. It renders the `Thumb` composition (`src/Thumb.tsx`) as one still: the reel's question on sticker blocks, the host wondering, one of the reel's objects that does not show the answer. The frame `finalize_reel.py` takes in step 6 is the answer scene and only the fallback. The title is the `title` of `meta.json` when that is a whole question of 3 to 8 words and at most 44 characters ("Which food never goes bad?", never a piece of it such as "Never goes bad?"); a longer one is said shorter by an LLM (needs an API key), or give it yourself with `--title`.

## Hard rules (checked by `generate_stick_reel.py`)
- Scenes tile `[0, TOTAL]` with no gaps; cuts on voice pauses, 8–14 cuts per 35 s.
- Every scene shows the thing its line talks about (an `<Obj>` or a kit prop that is that thing) or the host, and visible motion: two stills at 30 % / 70 % of a scene must differ. The host (`<Stick>` / `Walker`) is on screen through the whole intro (the questions before the answer, one scene each) and in the last scene, and not in every scene. Every `<Obj name>` is in `objects.ts`.
- Imports only from `./kit`, `./figures`, `./props`, `./theme`, `./chrome`, `./data`, `react`, `remotion`.
- SFX names: tick, pop, stamp, printer, whoosh, ding, boing, drum, tada, pad.
- Content stays between y≈115 and y≈720 in the 540×960 design space; captions ≤ 2 lines (~30 chars), 1–2 `{key}` words.

## Kit cheat-sheet
- **Scene** `({t0, dur}) => <Stage dur={dur} bg={C.yellow}>…svg children…</Stage>` (`dark` when you paint a dark background yourself: the figures are then drawn in white, as they are over `Space` or a navy sky); `const {f, t, lf} = useT(t0)` → local frame, absolute seconds, `lf(sec)` local frame of an absolute second. `sp(frame)` spring, `pop(f, at)` spring from a local frame, `ramp(f, a, b)` 0→1, `breathe(f)`, `blinkAt(f)`, `shake(f, at)`.
- **Objects** (`./props`): `<Obj name x y w k loop rot flip />` shows an entry of `objects.ts`, `w` wide and tall, centred on (x, y); `loop` = `float | pulse | sway | spin | none`.
- **Figures** (`./figures`): `<Stick x y s flip pose then at face color talk look blink seed tilt hold hair />` – poses `stand walk run jump sit think point shrug wave cheer facepalm explain cross dance pointup lean`, faces `neutral happy laugh surprised sad think wink angry sleepy` (the body follows the face); `pose="sit" then="shrug" at={lf(14.6)}` bends from one pose into the other; `talk={mouthOpen('host', t)}`; stand on `y={GROUND}` (620); no `color` for the host, a `color` (head and hands) for anyone else. `<Walker from to s0 s1 t rest restAfter … />` walks, or runs when the way is long for the time, between absolute seconds, its steps matching the distance. `<Crowd x y n s colors pose face />`.
- **Backgrounds** (`./kit`): `Flat`, `Spot`, `Sky {f}`, `Space {f}`, `Room`, `Stage3`, `Ground`, `Desk`, `Board`.
- **Props** (`./props`): `Big`, `Label`, `Card`, `Counter`, `Bubble`, `Thought`, `QMark`, `Exclaim`, `Bulb`, `Check`, `Cross`, `Heart`, `Star`, `Arrow`, `Draw`, `Sun`, `Planet`, `Earth`, `Moon`, `Clock`, `Bars`, `Sign`, `Confetti`, `LikeIcon`, `FollowIcon`, `CommentIcon`, `Stamp` (`Countdown`, `Choices` exist for quiz-style scenes but are not used in the fact shape). Most take `k` (0–1 pop scale, use `pop(f, at)`).
- **Colours** `C` in `./theme`: yellow, orange, red, pink, purple, blue, teal, green, sky, cream, paper, white, ink, night, brown, outline; `PALETTE` for the other characters.
- **Captions** `CAPS` `{s, e, t, who?}` with `{word}` = highlighted key word; **tags** `SCENE_TAGS` `{s, e, tag}` 1–3 words; **mouths** `SPEAK` `{host: [[s, e], …]}` combined with voice loudness from `rms.json`; **SFX** `[name, second, volume]` – tick per cut and the pad are added automatically.
- `PAGE_NAME` in `src/brand.ts` shows a small pill at the top; empty = none.

## Look
Fonts Baloo 2 (600/700/800) and Patrick Hand. Props and objects: black outlines (`C.outline`), flat fills, no gradients except background spots. The stickman: one hair-thin black line per limb (white on a dark background), a big white head. No photos, no copyrighted music (procedural SFX only).

## Content rules
Two intro questions that speak to the viewer ("Have you ever wondered ...?", then "Do you know ...?"), then the answer; facts must be true and uncontroversial; no politics, religion-shaming, medical or financial claims; no real people's likeness. The reel ends on the subscribe + follow CTA.
