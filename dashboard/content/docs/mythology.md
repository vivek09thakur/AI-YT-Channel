# Mythology video

GitHub Action (`.github/workflows/generate-mythology-video.yml`) that makes a 45-60 s animated Hindu mythology short, 1080x1920, and uploads it to the **story channel**: every account tagged for group **`story`**, the same accounts the folk-art story video posts to. It needs no LLM API key, no video model and no GPU: **Meta AI** (a headless Chrome logged in to meta.ai with your session cookies, driven in-process by `pipeline/mythology/make_video.py` through `pipeline/metaai/server.py`) writes the five-scene plan and paints every picture; ffmpeg does the animation. Its sibling for the fact channel is the [Fact video](/docs/fact). Neither touches the existing daily workflows.

Look: lineless flat cel-shaded 2D animation in the style of modern Indian animated features, warm coral / saffron / teal palette, speckled gouache texture. Each scene is an empty painted background with one to three painted character cutouts moving over it (breathing, swaying, flying across, drifting, hopping), a slow push or pan on the background, turning light rays behind a sun or a divine moment, English subtitles in Poppins across the top (three or four words at a time, one word in saffron) and a male English voice (edge-tts `en-US-ChristopherNeural`) underneath; the subtitles follow the spoken words exactly. With a Hindi voice (`en-US-BrianMultilingualNeural`, a multilingual voice that reads Devanagari as natural Hindi, or a hi-IN voice) the narration is Hindi and the English subtitle keeps step with it sentence by sentence, so the saffron word is close to, but not exactly, the word being spoken.

| | Story video | Mythology video | Fact video |
|---|---|---|---|
| Workflow | `generate-story-video.yml` | `generate-mythology-video.yml` | `generate-fact-video.yml` |
| Scripts | `pipeline/folk/*.py` | `pipeline/mythology/*.py`, `pipeline/metaai/server.py` | `pipeline/explainer/*.py`, `pipeline/metaai/server.py` |
| Model | any LLM key | Meta AI session cookies, no key | Meta AI session cookies, no key |
| Output on `videos` branch | `videos/`, `videos.json` | `mythology/`, `mythology.json`, `mythology/README.md` | `explainer/`, `explainer.json` |
| Upload group (channel) | `story` (story) | `story` (story) | `nlm` (fact) |

Shared, read-only: `pipeline/upload_accounts.py`, `upload-video.yml`, the `report-failure` action, the Poppins font from `.github/skills/folk-art-video/fonts/`.

## Secrets

The same two cookies as the fact video: `META_AI_DATR` and `META_AI_ECTO_1_SESS` (optional `META_AI_ABRA_SESS`), see [Fact video > Secrets](/docs/fact#secrets). Test them with **Check - Quotas and Meta AI** (`what` = metaai) before the first run.

## Run it by hand

Actions > **Generate - Mythology video (Meta AI)** > Run workflow:

- `topic` - the episode to tell, e.g. "How Ganesha got his elephant head", "Narasimha and the pillar", "How Ganga came down to Earth"; empty = Meta AI proposes one that is not yet in `videos.json` or `mythology.json` on the `videos` branch
- `voice` - Christopher (English) by default; Eric, Thomas, Ryan, Andrew, Guy, Prabhat also narrate in English. Brian, Andrew or William multilingual, Madhur (Hindi, male) or Swara (Hindi, female) give Hindi narration with English subtitles. Every voice is read 10 % faster than its own pace (about 155 words a minute; Madhur and Swara start slower and get 20 % / 16 %)
- `upload` - `auto` = every account allowed for group `story`; `off` = publish to the `videos` branch only
- `yt_privacy` - `public`, `unlisted`, `private`

Scheduled once a day, due 7:00 pm IST, the story channel's third upload after the 7:30 am and 3:30 pm folk-art Shorts. Cron tries at 7:07, 7:37, 8:07 and 8:37 pm (`37 13`, `7,37 14`, `7 15 * * *`); a guard job (`pipeline/published_today.py` on `mythology.json`, target 1) lets a try work only while the day's video is still missing, so a dropped or failed slot is picked up by the next one and a second video is never made. The dashboard's `/api/trigger` starts the same run every 15 minutes between 7 and 9 pm when GitHub's cron does not. A run that fails on every try is reported by the failure issue. It does not count against the story video's guard. Every run first downloads the `avoid.txt` of recent titles and, once the Maintain workflow has written it, `notes/story.md` from the `videos` branch (see [Audience feedback](/docs/feedback)): Meta AI gets those notes while choosing the story, its length and its opening. To pause it, comment out the `schedule:` block at the top of `generate-mythology-video.yml`.

## Pipeline

1. **precheck** - the two cookie secrets exist; at least one upload account for group `story` (the run cancels itself, grey, with the reason in the summary when there is none; skipped for `upload=off`).
2. **make** (about 15-20 min)
   - installs `edge-tts`, `Pillow`, `numpy`, `metaai-sdk` and `agent-browser`, plus ffmpeg
   - **plan**: one Meta AI reply in JSON mode, validated and retried up to three times: title, two-line summary, a 5-6 word `one_liner` and up to 12 hashtags for the post, a `cast` (one fixed look per character, a separate entry per form when a character changes, e.g. "Ganesha (boy)" and "Ganesha") and five scenes with caption, a `tone` for the narrator (`calm`, `wonder`, `tense`, `sorrow`, `triumph`), narration (100-130 English words in total, 18-28 a scene, so the short stays under 60 s; shown as the subtitle; the first sentence of scene 1 must be a question to the viewer, and a plan without it is rejected and asked again), `narration_hi` (the same sentences in Hindi, in Devanagari, spoken by the Hindi voice; only written when the voice is Hindi), an empty-background description, camera (`push`, `pan_left`, `pan_right`), optional glow and light-ray position, and one to three layers (which cast members, pose, width, position, motion `breathe` / `sway` / `bob` / `hop` / `fly` / `drift`, flight path). Saved as `plan.json`
   - **paintings**: for every scene Meta AI paints the background with no people in it, and each layer as a single figure or one tight group on a flat chroma-green plate (the cast look is appended to every prompt so a character stays the same from scene to scene; glow / aura / halo wording is stripped from looks and poses first, because a painted aura blends into the green). A plate whose green drifted too far, or that has a green-tinted glow around the figure (more than ~2.5 % of it), is repainted up to twice with a stricter prompt. Typically 10-15 pictures at 25-45 s each
   - **cutouts**: the green is keyed out with PIL (plate colour sampled from the border, times a green-difference key so leftover tinted glow fades out, eroded alpha, green spill clamped, dark fringe), a soft shadow is pre-blurred per cutout, a light-ray texture is generated with numpy
   - **voice**: edge-tts per scene with word timings (`pipeline/speech.py`, cached as `audio/<scene>.words.json`, with the spoken text, voice and style in `audio/<scene>.txt` so a change of any of them is spoken again). edge-tts has no speaking styles, so expression is built from the outside (`speech.tts_shaped`): each sentence is its own request with rate and pitch set by the scene's `tone` and the sentence's shape (a question lifts, a line that trails off slows down, the closing takeaway settles a little lower and slower), the silence edge-tts pads around every clip (0.6-1.5 s behind it) is cut, and the sentences are joined again with pauses of a chosen length (0.3 s after a full stop, 0.45 s on a `...` beat or a question). A Hindi voice speaks `narration_hi`, and `speech.retime` lays the English subtitle over the Hindi word timings; the scene length is the recorded audio plus a short tail (0.55 s, 0.9 s on the first scene)
   - **render**: every cutout, shadow and background is resized once with Pillow to its on-screen size (cached under `rig/pre/` and `rig/cut/pre/`, not part of the artifact), then ffmpeg builds each scene from the background (pan or push, optional glow), the turning rays (a half-size texture turned every frame and blown up 2x, which looks the same and costs a third), each shadow + cutout with its motion expression (whole pixels by `overlay`, the remaining fraction as a per-layer sub-pixel `perspective` shift, the background pan the same way, so slow motion glides instead of stepping every other frame), the slow camera push or zoom as a sub-pixel `perspective` warp and the subtitles (edge-tts word timings, three or four words at a time from a PNG strip, the spoken word in saffron, shown 0.3 s after the voice starts), up to three scenes in parallel (1-2 min a scene alone); the clips are concatenated and temple bells are mixed under the voice (`pipeline/bells.py`, the same recipe as the folk-art short's `bells` music style: one soft ring at the start, one in each narration pause at least 5 s apart, one near the end, 18 dB under the voice), `thumb.jpg` is a poster built from the rig by `pipeline/thumbnail.py` (the protagonist's biggest cutout blown up on its darkened background plate with the rays, the plan's 2-4 word `hook` set in Yatra One, a thin saffron frame; falls back to a frame grab if a plate is missing) and `meta.json` carries title, the one-liner caption with `#shorts` + 14 trending tags for YouTube and `#reels` + 29 for Instagram (`pipeline/social.py`), hashtags and category for the uploader
   - artifacts: `mythology-final` (`final.mp4`, `thumb.jpg`, `meta.json`, `plan.json`) and `mythology-rig` (the plan and every painting and cutout, to see what Meta AI made)
   - the browser session is closed even when a step fails
3. **publish** - `publish_mythology.py` copies the files to `mythology/<slug>-<run>/` on the `videos` branch and rebuilds `mythology.json` and `mythology/README.md` (3 push retries).
4. **upload** - `upload-video.yml` with group `story`: YouTube Short + Instagram Reel on every eligible account. To re-post by hand use **Upload - YouTube / Instagram** with folder `mythology/<slug>-<run>`, video `final.mp4`, group `story`.
5. **report** - failure opens or comments the `pipeline-failure` issue, success closes it.

## Run or re-render locally

```bash
pip install -r pipeline/requirements.txt -r pipeline/metaai/requirements.txt -r pipeline/mythology/requirements.txt
npm install -g agent-browser@0.45.0 && agent-browser install --with-deps   # Linux; Windows needs no --with-deps
export META_AI_DATR=... META_AI_ECTO_1_SESS=...                             # never commit these (or: --env path/to/.env)
python pipeline/mythology/make_video.py --topic "How Ganesha got his elephant head" --out work/ganesha
```

Everything is cached in the output folder, so a rerun resumes where it stopped. Useful options: `--redo s2` (repaint a whole scene) or `--redo s5:birds s1:bg` (one plate), `--scenes s1 s2` (render only these), `--no-render` (plan, paintings and voice only), `--fresh` (new plan, all paintings again), `--avoid file.txt` (one earlier title per line, for the auto pick), `--jobs 2` (parallel scene renders), `AGENT_BROWSER=/path/to/agent-browser` when the binary is not on `PATH`.

To tweak a story by hand, edit `plan.json` (narration, `narration_hi`, captions, layer positions, motions, cast looks) and rerun: only plates whose files are missing are painted again, so change the text freely and `--redo` the one plate you want repainted.
