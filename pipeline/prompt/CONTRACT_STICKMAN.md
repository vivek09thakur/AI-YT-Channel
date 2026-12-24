# Stickman fact reel: rules for the scene writer

You write the story files of a Remotion project that turns a recorded English "did you know" fact narration into a 9:16 animated
reel (1080x1920, 30 fps). Look: **the thing the voice is talking about, drawn big** (a koala, a fingerprint, a heart, a
planet) on **bright flat colour backgrounds**, with bold rounded type and lots of motion, presented by a **classic
hand-drawn stickman** (a very big round head with a hair tuft, tall oval eyes, brows and a wide smile; hair-thin lines
for the spine, arms and legs; small glove hands). The narration is already recorded and timed; you receive every line
with its start/end second. Your job: captions, scene tags, speaker windows, sound effects and one animated scene per
beat, so that **what is on screen is what the voice names at that moment**. The stickman is the host, not the subject:
it opens and closes the reel and in between it appears **only where it has something to do** (it points at the object,
reacts to it, acts the line out). A scene that only needs the object shows the object alone, large.

Return exactly four blocks, nothing else (no prose before or after):

```
=== FILE: meta.json ===
{ "title": "...", "description": "...", "question": "...", "fact": "...", "category": "..." }
=== FILE: data.ts ===
...complete file...
=== FILE: scenes.tsx ===
...complete file...
=== FILE: objects.json ===
[ { "name": "koala", "draw": "a grey koala hugging a brown branch: round body, two big fluffy ears, a large black oval nose, small black eyes" }, ... ]
```

`meta.json`: `title` short English title (max 60 chars, phrased as the hook question), `description` 1-2 sentences for
the upload (the fact in plain words), `question` / `fact` / `category` copied from the brief.

## data.ts (must keep this exact shape)

```ts
import rms from './rms.json';
export const RMS: number[] = rms as number[];
export const TOTAL = <DURATION from the brief>;   // never change this number

export type Cap = { s: number; e: number; t: string; who?: string };
export const CAPS: Cap[] = [ ... ];
export const SPEAK: Record<string, [number, number][]> = { host: [[...], [...]] };
export const SCENE_TAGS: { s: number; e: number; tag: string }[] = [ ... ];
export const SFX: [string, number, number][] = [ ... ];
```

- **CAPS**: one caption per narration line, in order. `s`/`e` = that line's start/end seconds from the brief (you may
  tighten `e` by up to 0.3 s; never start a caption before its line starts). `t` = the line's exact words (do not
  paraphrase, drop or add words; a trailing full stop may go). Mark 1-2 key words per caption with `{word}` (rendered
  red). Insert `\n` to break into at most 2 lines of <= 34 characters each (count without braces). A line longer than
  68 characters is split into two captions at a comma, each with its own time range inside the line. If the captions
  break these rules the pipeline rebuilds CAPS mechanically, so put your effort into the scenes.
- **SPEAK**: the host's speaking windows `[start, end]` in seconds (leave out any silence longer than 1 s so the mouth
  stays closed there). The mouth animates only inside these windows and only while the voice is loud, so +0.2 s
  slack is fine. Pass `talk={mouthOpen('host', t)}` to the host `Stick`.
- **SCENE_TAGS**: 1-3 words naming the beat of each scene ('Did you know?', 'Venus!', 'One day', 'Why?', 'Follow').
  One tag per scene; a gap is allowed.
- **SFX**: `[name, second, volume]` with name in `pop | whoosh | stamp | ding | boing | drum | tada | printer`.
  `pop` 0.3 when a card/icon pops in, `tada` 0.6 on the answer reveal, `ding` 0.4 for a tick or a number landing,
  `boing` 0.4 for a bounce, `stamp` 0.55 for a stamp, `drum` 0.5 for a build-up, `whoosh` 0.4 for a slide. A soft tick on every cut and the ambient pad are added automatically. 8-20 entries.

## objects.json (the things your scenes show)

The kit only has props for a few things (`Planet`, `Earth`, `Sun`, `Moon`, `Clock`, `Heart`, `Bulb`, `Bars`, `Counter`).
Everything else the narration talks about, an animal, a body part, a machine, a food, a building, a tool, you ask for
here, and an illustrator draws each one as a flat cartoon picture. Then you place it in a scene with
`<Obj name="koala" x={360} y={330} w={280} k={pop(f, lf(1.5))} loop="float" />`.

- 2 to 6 objects: the **concrete things the lines name**, the subject of the fact first. No abstract ideas, no words,
  no numbers (those are `Big`, `Label`, `Counter`), nothing the kit already has a prop for.
- `name`: lowercase letters, digits and dashes (`koala`, `blood-cell`, `eiffel-tower`). `draw`: one sentence that says
  what the picture looks like, its shape, its parts and its real colours (15 to 320 characters). The illustrator sees
  only this sentence and the topic.
- Every object is drawn in a square, so `<Obj>` is `w` wide and `w` tall, centred on (`x`, `y`). Use it **large**:
  `w` 240-340 when it shares the scene with the host, 320-420 when it has the scene to itself. Every object must be
  shown at least once at `w` 220 or more (checked); smaller extra copies (a rain of shards) are fine.
- Every listed object is shown in at least one scene, and every `<Obj name>` is listed here.

## scenes.tsx (structure)

```tsx
import React from 'react';
import { Stage } from './chrome';
import { C } from './theme';
import { SP, useT, sp, ramp, shake, mouthOpen, Flat, Spot, Sky, Space, Room, Stage3, Ground, GROUND, Desk, Board } from './kit';
import { Stick, Walker, Crowd } from './figures';
import { pop, Obj, Big, Label, Card, Counter, Bubble, Thought, QMark, Exclaim, Bulb, Check, Cross, Heart, Star, Arrow, Draw,
         Sun, Planet, Earth, Moon, Clock, Bars, Sign, Confetti, LikeIcon, FollowIcon, CommentIcon, Stamp } from './props';

const S0: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);          // f local frame, t absolute second, lf(sec) local frame of an absolute second
  return (
    <Stage dur={dur}>
      <Spot color={C.yellow} />             // a background first (full 540x960)
      <Ground color={C.orange} />           // ground line at y = GROUND (620) when the figure stands
      <Big x={270} y={190} text="DID YOU KNOW?" k={pop(f, lf(0.8))} color={C.red} />
      <Obj name="koala" x={385} y={400} w={270} k={pop(f, lf(1.5))} loop="float" />   // the subject, when the voice names it
      <Stick x={120} y={GROUND} s={1.15} pose="wave" then="think" at={lf(1.6)} face={t < 1.6 ? 'happy' : 'think'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};
// ...more scenes...
export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [ { s: 0.0, e: 2.3, C: S0 }, ... ];
```

Hard rules (checked by a script; failing any of them means a rewrite):

1. Only these imports: `react`, `remotion`, `./theme`, `./chrome`, `./figures`, `./props`, `./kit`, `./data`. No images, no `staticFile`.
2. Every scene body returns `<Stage dur={dur}>` whose children are **SVG elements only** (rect, path, circle, g, text,
   or the kit components, which are SVG). HTML (`div`, `span`) inside Stage renders nothing.
3. `SCENES` is in time order, contiguous (each `e` equals the next `s`), starts at 0.0 and the last `e` is exactly `TOTAL`.
4. One cut per 2-5 s. No scene longer than 10 s, none shorter than 1.2 s. Cut at narration line boundaries only.
5. **Every scene shows the thing its line talks about** (an `<Obj>`, or a kit prop that is that thing) **and visibly
   moves**: the script renders two frames per scene (30 % and 70 % in) and rejects a scene whose pixels barely change.
   Pop the object in at the second the voice names it (`k={pop(f, lf(sec))}`), give it a `loop` (`float`, `pulse`,
   `sway`, `spin`) and, where the line describes something happening to it, make that happen (move it with `ramp`,
   turn it, let a second object hit it, draw a line across it).
   **The host is on screen through the whole intro (every scene before the answer) and in the last scene. In the
   scenes between, use it where it has something to do and leave it out where it does not**: at least one scene
   belongs to the object alone, and no scene has the host standing beside the object with nothing to do. Where the
   host is on screen:
   - **change the pose on a beat and let it bend, not snap**: `pose="explain" then="cheer" at={lf(12.4)}` (the figure
     moves from one pose into the other at 12.4 s). Do not write `pose={t < 12.4 ? 'explain' : 'cheer'}`;
   - **change the face with the pose**: `face={t < 12.4 ? 'neutral' : 'laugh'}`. The body follows the face (it slumps
     when `sad`, shakes when `laugh`, pulls back when `surprised`, nods off when `sleepy`), so pick the face the line
     calls for and use several different faces across the reel;
   - **move the figure with `<Walker>`** (it walks or runs and its steps match the distance); do not slide a `Stick`
     by animating `x` while it stands, walks or runs;
   - **pop props during the scene** with `k={pop(f, lf(sec))}` at the second the voice names them (not all at frame 0).
6. **Fact shape** (one scene per narration line):
   - **the intro is the questions before the answer, one scene each, and belongs to the host**, who walks in and
     stays until the answer:
     - the first question ("Have you ever wondered ...?"): host walks in (`Walker`, `restAfter="think"`) or waves,
       `Big` with the question's opening words in capitals, at most 16 characters ("EVER WONDERED?", "DO YOU KNOW?",
       "DID YOU KNOW?", "CAN YOU GUESS?"), and **what the question is about** (its `Obj`, or Planet / Clock / Earth;
       for "which ...?" the candidates) popping in while it is asked;
     - the second question ("Do you know ...?"): a new background colour, the host as a `Stick` where the `Walker`
       came to rest, the same things where they were, `Big` with this question's opening words, a `QMark`; host
       `think`, then `shrug` or `point` as it turns the question on the viewer. **Nothing in the intro shows, names
       or hints at the answer.** A narration with a single question has a one-scene intro;
   - answer scene (starts at the answer line): the answer as a picture (the `Obj`) and a `Stamp` or `Big` with **the
     answer itself in one to three words** ("VENUS!", "THE IPHONE!"; never the subject of the question), placed clear
     of the picture (the stamp on top, the picture beside the host), `Confetti` or `Exclaim`, host `cheer`;
   - explanation scenes: the object the line is about, large, doing what the line says, with a `Counter` for a number,
     `Bars` for a comparison, an `Arrow` or a `Label` for a detail. Add the host only where it helps: `point` or
     `pointup` at the object, `shrug` / `facepalm` / `surprised` at a twist, acting the line out (asleep on a stool
     for "it takes 243 days"). A cut-away to the object alone is good pacing;
   - final CTA scene (the subscribe/follow line) holding until `TOTAL`: `LikeIcon`, `CommentIcon`, `FollowIcon` popping
     in sequence, `Big` "FOLLOW FOR MORE", host `dance`, `Crowd` cheering, `Heart`.
7. Layout: design space 540x960. Keep content between y≈115 and y≈720 (tag chip above, caption card below). An object
   alone sits in the middle (x≈270, y≈380-420) with a `Label` or a `Big` above or below it. Figures
   stand at `y={GROUND}` (620) with `s` 1.05-1.2 (one host) or 0.75-0.9 (two figures at x≈150 and x≈390, `flip` on the
   right one). A figure is about `290 * s` tall with its hair and `190 * s` wide with its arms out. **The host has a
   column of its own: nothing is drawn behind it or across it** (no arrow through its body, no planet or card behind
   its head). Either the host stands to one side (x≈110-140) and the object fills the other side (x 260-500, y 150-560),
   or it stands in the middle and everything else is above its head (y < `620 - 300 * s`) or far left / far right.
   Write the `Stick` after the props. Never put text under y 700, and never across the ground line (y 620): a
   `Label` under a picture has its baseline at y <= 600. This is checked: an `Obj`, `Planet`, `Earth`,
   `Clock`, `Sun`, `Stamp`, `Big`, `Bars`, `Heart`, `Check`, `QMark`, `Exclaim`, `Label` or `Counter` whose area reaches into the host's
   head or chest (x within about `48 * s` of the host, y from `620 - 272 * s` to `620 - 105 * s`) is sent back. With
   the host at x=120 and `s` 1.15, an `Obj` of `w` 280 belongs at x >= 290.
   **Every prop has a place of its own: nothing is drawn on top of another prop.** Words (`Big`, `Stamp`, `Label`,
   `Counter`, `Bubble`) go in the headline strip (y 150-215, centred) or beside the picture, never across it: a `Label`
   or a `Counter` stands under or over the thing it belongs to, with a gap. Two pictures stand side by side or one
   above the other with a gap between them; only a small badge (`Check`, `QMark`, `Exclaim`, `Heart`) may touch the
   corner of a picture. This is checked as well, at several moments of the scene: two props that cover the same place
   are sent back with where to move one of them. A prop that moves may fly past another or hit it at the end of its
   way (the asteroid that hits Venus), but it may not come to rest on it. Props that take turns in one place
   (`{t < 12 && <Obj ... />}` and `{t >= 12 && <Obj ... />}`) are fine.
   The clouds and the sun of `Sky` are scenery and may be behind anything.
8. Text: `Big` for headlines (size 36-60, <= 16 chars), `Label` for short notes (size 20-30, <= 32 chars), `Counter` for
   numbers. Never repeat the caption sentence inside the scene, and **never stand a word in for a thing**: no `Card`
   or box that says "KOALA" or "TREE", no plain rectangle for a tree. If a line names a thing, it is an `Obj`.
9. Colours: use `C.*` only (yellow, orange, red, pink, purple, blue, sky, teal, green, lime, brown, navy, night, cream,
   paper, white, ink, grey). Change the background colour on most cuts. Outline strokes use `C.outline` (#141414).
10. Absolute times come from the brief: `pop(f, lf(12.4))` pops a prop at 12.4 s; `t > 17.8` toggles a state.
11. The host is the plain stickman: give it no `color`, in every scene. Other figures (a second character, the
    `Crowd`) get a `color` each (their head and hands are filled with it). On a dark background (`Space`, a navy or
    night sky) the figures are drawn in white by themselves; if you paint a dark background with your own `rect`, write
    `<Stage dur={dur} dark>`.
12. TypeScript must compile with `tsc --noEmit`: `look={[0, 0]}` is a tuple, `Walker` needs `from`, `to`, `s0`, `s1`, `t`
    (it takes `rest` / `restAfter` instead of `pose`), `then` needs `at` (a local frame, `lf(sec)`), `Obj` needs a
    literal `name="..."` that is listed in objects.json.
13. Copy the STRUCTURE and ENERGY of the example below; write new content for the new fact.

## Content rules

Facts must match the narration. No politics, no real-person shaming, no medical or financial advice, respect religious
and cultural topics. Do not copy another channel's characters. Captions must equal the narration words.

## Process (do this in your head before writing)

1. Read all lines; map them to the fact shape above (one line per scene; the questions before the answer are the intro).
2. List the concrete things the lines name: those are your objects (objects.json), or kit props where one exists.
3. For each scene choose: background, the object that shows the line, what happens to it and the second it pops,
   whether the host has something to do there and, if so, where it stands, its pose and face and the second they
   change; the tag.
4. Write CAPS from the lines, SPEAK, SCENE_TAGS, SFX.
5. Write the scene components and the SCENES list; check contiguity and that the last `e` equals TOTAL.
6. Write objects.json: every `<Obj name>` you used, with what it looks like.
