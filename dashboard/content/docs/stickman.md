# Stickman fact reel

Autonomous GitHub Action (`.github/workflows/generate-stickman-reel.yml`) that produces a 33-48 s vertical "did you know" fact reel (1080x1920, 30 fps) twice a day with no human input: the LLM picks a surprising fact, writes the narration, the scene code is generated against the Remotion stickman kit in `template/`, checked, rendered, published to the `videos` branch and uploaded to every account tagged for group **`stickman`**.

Look: the thing the voice is talking about, drawn big on a flat colourful background (a koala, a heart, a rocket: every such object is drawn as an SVG illustration by its own LLM call, the way the [fact video](/docs/fact) draws what it talks about), presented by a classic hand-drawn stickman: a very big round head with a hair tuft, tall oval eyes, brows and a wide smile, hair-thin lines for the body, small glove hands. The stickman opens and closes the reel and in between appears only where it has something to do; a scene that only needs the object shows the object alone. The reel opens with an intro of about 7 seconds that belongs to the stickman: it walks in on a first question that speaks to the viewer ("Have you ever wondered whether every planet spins the same way?") and stays for a second one that narrows to the fact ("Do you know which one spins backwards?"); only then comes the answer. The two questions open differently, and not every reel opens with "Did you know": the first question may not open the way the newest two reels did ("Have you ever wondered" and "Ever wondered" count as one, so do "Do you know" and "Did you know"). `pick_fact.py` names the openers that are free and sends back a script that uses another, except on its last try: a repeated opener is better than no reel. Caption card at the bottom, subscribe/follow CTA at the end. Voice `en-US-ChristopherNeural` (deep male; the `voice` input offers others).

The stickman is never still: it breathes and shifts its weight over planted feet, walks or runs with steps that match the distance, bends from one pose into the next instead of snapping, and its body follows its face (it slumps when sad, shakes when it laughs, pulls back when surprised). On a dark background it is drawn in white.

It is fully separate from the story and NotebookLM pipelines:

| | Story video | Stickman fact reel |
|---|---|---|
| Workflow | `generate-story-video.yml` | `generate-stickman-reel.yml` |
| Scripts | `pipeline/folk/*.py` | `pipeline/stick/*.py` |
| LLM contract | `pipeline/prompt/CONTRACT.md` | `pipeline/prompt/CONTRACT_STICKMAN.md` |
| Scene code on main | `.github/skills/shorts-story-video/...` | `.github/skills/stickman-reel/facts/<slug>/` |
| Narration script (on `videos` branch) | `scripts/<slug>-<run>.txt` | `scripts/stickman/<slug>-<run>.txt` |
| Output on `videos` branch | `videos/`, `videos.json`, `index.html` | `stickman/`, `stickman.json`, `stickman/index.html` |
| Upload group | `myth` | `stickman` |

Shared, read-only: `pipeline/tts.py` (with `[pause N]` support), `pipeline/check_keys.py`, `pipeline/precheck.py`, `pipeline/published_today.py`, `pipeline/folk/captions.py` (with `--base-tags`), the LLM client from `pipeline/generate_story.py`.

## Schedule and guard

**Started by the dashboard only.** The reel's Instagram page (`IG_USER3`, `@daily.facts.challenge`) was connected on 23 Dec 2026; its YouTube channel (`YT_USER3`) is not connected yet, so the reel goes to Instagram alone. Until then no upload account was tagged for group `stickman` and every scheduled run cancelled itself in the pre-run check, so the workflow is marked `pausedUntilAccount: true` in `dashboard/src/lib/model.ts`: the dashboard's `/api/trigger` skips it while no configured account for the group exists (shown as Paused, left out of the daily totals) and starts the daily runs by itself once one does. The dashboard knows the account's group from the `DASHBOARD_ACCOUNTS` variable, where both planned accounts are recorded for `stickman`. Remove the account's secrets and the pause comes back. Manual runs work either way.

The cron block in `generate-stickman-reel.yml` is still commented out, so GitHub's cron does not back the trigger up as it does for the other workflows. Uncommenting it is the one step left; it also puts the reel under the [slot tuning](/docs/feedback#slot-tuning), which only looks at workflows with a live schedule.

With the cron on, it ticks every 30 minutes on :27 / :57 from 6:57 am to 9:27 pm IST (GitHub delays or drops slots on the hour / half hour; the dashboard's `/api/trigger` tries every 15 minutes for 2.5 hours after each due time). Each tick first runs `published_today.py --index stickman.json --max 2 --due "02:30 04:30" --slots stickman`: it does work only while a reel that is due by then (8:00 am / 10:00 am IST, or where the [slot tuning](/docs/feedback#slot-tuning) has moved it) is missing, so the workflow keeps trying every half hour until the reel is published, the second reel is never made early and the day never exceeds two reels. Failures open/comment one issue via the `report-failure` action.

## Run it by hand

Actions → **Generate - Stickman fact reel** → Run workflow. Every input is optional:

- `topic` / `script` / `script_file` – give your own fact; leave empty and `pick_fact.py` chooses one not published before (the prompt lists the newest 30 entries of `stickman.json`, and every pick is checked in code against the whole index with `pipeline/dedupe.py`: a title or hook question sharing 60 % of its meaningful words with an earlier title, topic or question, or contained in one, is sent back as `already published: ...` and the model is asked again, up to 4 times)
- `theme` – steer the automatic pick ("space", "Indian history")
- `voice`, `page_name`, `provider`, `model`, `notes`, `upload` (`auto` / `off`), `yt_privacy`, `cta`

Script format: paragraphs separated by blank lines: two intro questions of 5-18 words each ("Have you ever wondered ...?", then "Do you know ...?", opening differently), the answer ending with "!", 2-4 explanation lines, a last line asking to subscribe and follow; 78-128 words. `pick_fact.py` holds its own scripts to that shape; a script given by hand may open with a single question, its intro is then that question alone.

## Pipeline

1. **guard** – daily target check on `stickman.json`.
2. **precheck** – at least one upload account for group `stickman` (YouTube or Instagram; when both are missing the run cancels itself, grey Cancelled with the reason in the run summary; skipped for `upload=off`), keys and tool checks (out of Actions minutes = same cancel).
3. **author** – `pick_fact.py` (auto mode; it also reads `notes/stickman.md`, the [audience notes](/docs/feedback) for the channels of group `stickman`, once the Maintain workflow has written them) → `tts.py` (narration.json) → `prepare.mjs` (fonts, sfx, pad) → `make_rms.py` → LLM writes `meta.json`, `data.ts`, `scenes.tsx` and `objects.json` (the 2-6 things its scenes show, each with a sentence that says what it looks like) → `generate_stick_reel.py` checks: scenes tile the narration and cut on line boundaries, every scene shows an object or the host, the host is on screen through the whole intro (every scene before the answer) and in the last scene and not in every scene, every `<Obj>` is listed and every listed object is shown, at least once at `w` 220 or more, nothing is drawn across the host (a prop whose area reaches into the host's head or chest is sent back with where to put it instead), no two props are drawn on top of each other (a stamp, a headline, a label or a number across a picture, one picture on another; every prop is placed at nine moments of its scene, with the expressions of its `x` and `y` worked out by `jsexpr.py`, so one that moves is followed: it may fly past another or hit it, it may not come to rest on it; sent back with where to move one of them, and on the writer's last attempt `settle` moves the prop itself to the nearest free place, a prop across the host included, or takes out a stamp, label or badge that has no room, so neither an overlap nor a lost reel comes of it; words written across the ground line are lifted off it at once, on every attempt, the way the captions are rebuilt; the clouds and the sun of the `Sky` background are scenery without outlines and may be behind anything), allowed imports and SFX names → one LLM call per object draws it (three tries; the reply is stripped of everything that is not a drawing; an object no model could draw becomes its name on a card, so a drawing never costs the day's reel) and `src/objects.ts` is written → `tsc`, headless-Chrome stills, flat-frame and **motion** check (two stills per scene must differ), up to 3 fix rounds (an object is drawn once, not again on a rewrite). Scene code and the drawn objects are committed to main under `facts/<slug>/`.
4. **render** – `npx remotion render … --gl swangle`; `finalize_reel.py` (h264, loudnorm, thumbnail, probe checks).
5. **publish** – `publish_reel.py` copies to `stickman/<slug>-<run>/` on the `videos` branch and rebuilds `stickman.json` (each row keeps the reel's first question as `intro`, which is how the picker knows how the newest reels opened), `stickman/index.html`, `stickman/README.md`; `captions.py --base-tags` writes the title/description/tags.
6. **upload** – `upload-video.yml` with group `stickman` (accounts whose `YT_USERn_FOR` / `IG_USERn_FOR` contain `stickman`).
7. **report** – success closes the failure issue, failure comments on it.

## Check or re-render locally

```bash
cd .github/skills/stickman-reel/template
npm ci
cp ../facts/<slug>/{data.ts,scenes.tsx,brand.ts,objects.ts} src/   # objects.ts: reels made since 24 Dec 2026
node prepare.mjs <TOTAL>          # TOTAL = narration.json duration
cp <voice.mp3> public/voice.mp3 && python tools/make_rms.py public/voice.mp3 src/rms.json
npx tsc --noEmit
# run every check without an LLM:
python ../../../../pipeline/stick/generate_stick_reel.py --check-only --topic "<q>" --narration <narration.json> --project . --kit .. --slug <slug>
npx remotion render src/index.ts StoryVideo out/reel.mp4 --codec h264 --crf 20
```

On Windows set `BROWSER` to the Chrome executable before `--check-only` and add `--browser-executable` to the render command.
