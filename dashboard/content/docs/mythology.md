# Mythology video

> **Off the story channel since 20 Dec.** The video goes to the Instagram accounts of group `story` and, on YouTube,
> to a channel of its own: VedaVibe (`YT_USER4`, group `mythology`), added on 20 Dec, see
> [Its own YouTube channel](#its-own-youtube-channel).
> On the story channel on YouTube these shorts had a median of 13 views over 14 uploads (the folk-art stories 284), five
> of them retold a story the folk-art workflow had posted within the week, and three uploads a day did not hold the
> channel's Shorts-feed reach (see [Story video](/docs/story#what-changed-on-19-dec-and-why)), so the workflow was
> paused on 19 Dec. On Instagram the same reels get reach, so it runs daily again with `platforms: instagram` in its
> upload job. The analytics report cannot show Instagram views (the token lacks the insights permission); by likes,
> 13 to 19 Dec, the mythology reels had a median of 11 over 11 reels against 8 over 13 folk-art ones, and the
> account's best post (41) was one of them.

GitHub Action (`.github/workflows/generate-mythology-video.yml`) that makes a 45-60 s animated Hindu mythology short, 1080x1920, and uploads it as a Reel to **Instagram**: every Instagram account tagged for group **`story`**, the same Instagram account the folk-art story video posts to, and as a Short to **its own YouTube channel**: every channel whose `YT_USERn_FOR` names group **`mythology`** (today VedaVibe, `YT_USER4`; never the story channel, where the folk-art story goes). It needs no LLM API key, no video model and no GPU: **Meta AI** (a headless Chrome logged in to meta.ai with your session cookies, driven in-process by `pipeline/mythology/make_video.py` through `pipeline/metaai/server.py`) writes the five-scene plan and paints every picture; ffmpeg does the animation. Its sibling on the same Meta AI session is the [Fact video](/docs/fact). Neither touches the existing daily workflows.

Look: a serious lineless gouache epic in the style of modern Indian animated features, not a children's cartoon. Tall adult figures (about eight heads high) with elongated angular faces, narrow almond eyes and grave, restrained expressions; low-key cinematic lighting with most of the frame in deep plum, indigo and teal shadow and warm coral / saffron / burnt orange only where the moon, fire, torches or a low sun fall; speckled gouache texture, no black outlines. The planner is told to keep expressions grave (calm, resolute, grieving, cold, awed, fierce) and poses weighty, and a plan whose looks or poses use cartoon words (grin, cute, chibi, goofy...) is sent back to be rewritten. Each scene is an empty painted background with one to three painted character cutouts moving over it (breathing, swaying, flying across, drifting, hopping), a slow push or pan on the background, turning light rays behind a sun or a divine moment, English subtitles in Poppins across the top (three or four words at a time, one word in saffron) and a male English voice (edge-tts `en-US-ChristopherNeural`) underneath; the subtitles follow the spoken words exactly. With a Hindi voice (`en-US-BrianMultilingualNeural`, a multilingual voice that reads Devanagari as natural Hindi, or a hi-IN voice) the narration is Hindi and the English subtitle keeps step with it sentence by sentence, so the saffron word is close to, but not exactly, the word being spoken.

| | Story video | Mythology video | Fact video |
|---|---|---|---|
| Workflow | `generate-story-video.yml` | `generate-mythology-video.yml` | `generate-fact-video.yml` |
| Scripts | `pipeline/folk/*.py` | `pipeline/mythology/*.py`, `pipeline/metaai/server.py` | `pipeline/explainer/*.py`, `pipeline/metaai/server.py` |
| Model | any LLM key | Meta AI session cookies, no key | Meta AI session cookies, no key |
| Output on `videos` branch | `videos/`, `videos.json` | `mythology/`, `mythology.json`, `mythology/README.md` | `explainer/`, `explainer.json` |
| Upload group (channel) | `story` (YouTube + Instagram) | `story` (Instagram) + `mythology` (own YouTube channel) | `fact` (own Instagram page only) |

Shared, read-only: `pipeline/upload_accounts.py`, `upload-video.yml`, the `report-failure` action, the Poppins font from `.github/skills/folk-art-video/fonts/`.

## Secrets

The same two cookies as the fact video: `META_AI_DATR` and `META_AI_ECTO_1_SESS` (optional `META_AI_ABRA_SESS`), see [Fact video > Secrets](/docs/fact#secrets). Test them with the Meta AI check (Actions > **Maintain**, `task` = check-metaai) before the first run.

## Run it by hand

Actions > **Generate - Mythology video (Meta AI)** > Run workflow:

- `topic` - the episode to tell, e.g. "How Ganesha got his elephant head", "Narasimha and the pillar", "How Ganga came down to Earth"; empty = Meta AI proposes one that is not yet in `videos.json` or `mythology.json` on the `videos` branch nor among the upload titles of the story channel and of its own channel (`notes/told-story.txt`, `notes/told-mythology.txt`). The proposal is checked twice before it is accepted: by `pipeline/dedupe.py` against every earlier topic and title (60 % of the meaningful words shared, or a short line contained in a longer one, counts as the same story) and, when that passes, by one more Meta AI question asking whether it is an earlier episode told in different words (an answer only counts when it quotes a real earlier line). A repeat is sent back with the clashing title and a new episode is asked for, up to three times; the prompt also nudges towards a hero other than the last six
- `voice` - Christopher (English) by default; Eric, Thomas, Ryan, Andrew, Guy, Prabhat also narrate in English. Brian, Andrew or William multilingual, Madhur (Hindi, male) or Swara (Hindi, female) give Hindi narration with English subtitles. Every voice is read 10 % faster than its own pace (about 155 words a minute; Madhur and Swara start slower and get 20 % / 16 %)
- `upload` - `auto` = every Instagram account allowed for group `story` and every YouTube channel tagged `mythology`; `off` = publish to the `videos` branch only
- `yt_privacy` - `public`, `unlisted`, `private` for the upload to the mythology channel

Scheduled once a day, due 8:30 am IST, between the 7:30 am and 9:30 am folk-art stories and an hour from each on the Instagram account the three share (every post goes out in the morning since 21 Dec, see the [Overview](/docs)). The cron ticks every 30 minutes from 6:52 am to 9:22 pm (`22,52 1-15 * * *`; on :22 / :52 so its pushes stay clear of the NotebookLM slots' :07 / :37 and the story slots' :17 / :47); a guard job (`pipeline/published_today.py --slots mythology` on `mythology.json`, target 1) lets a tick work only while the day's video is due and still missing, so a dropped or failed tick is picked up by the next one, nothing runs before the due time and a second video is never made. The [slot tuning](/docs/feedback#slot-tuning) judges hours by the YouTube views of group `mythology`, so the due time stays at 8:30 am until that channel has videos to judge by; the guard log says which time applies. The dashboard's `/api/trigger` starts the same run every 15 minutes for 2.5 hours after the due time when GitHub's cron does not. A run that fails on every try is reported by the failure issue. It does not count against the story video's guard. Every run first downloads the earlier topics and titles (both indexes, newest first, then every title on the story channel and on its own channel from `notes/told-story.txt` and `notes/told-mythology.txt`, as `avoid.txt`) and the audience notes the Maintain workflow has written on the `videos` branch, `notes/mythology.md` once its own channel has three videos two days old and `notes/story.md` until then (see [Audience feedback](/docs/feedback)): Meta AI gets those notes while choosing the story, its length and its opening.

On YouTube (until 19 Dec) the slot was first 7:00 pm, the channel's third upload of the day. That did not work: of the ten Meta AI shorts posted 11 to 16 Dec, the six that went out after 4:30 pm IST got 6 to 16 views each while the four posted between 12:30 and 3:50 pm got 340 to 980, with the same topics, the same metadata and fine retention on the flops (41 to 75 % watched). They were simply never shown in the Shorts feed, the same 2 to 20 views the channel's 16:9 copies get. A midday slot is also the second upload of the day, not the third. Manual runs are not held to the slot, so a run started by hand in the evening will still post in the evening.

## Pipeline

1. **precheck** - the two cookie secrets exist; at least one Instagram upload account for group `story` or one YouTube channel tagged `mythology` (`upload_accounts.py require --group story --platforms instagram --or mythology:youtube`; the run cancels itself, grey, with the reason in the summary when there is none; skipped for `upload=off`).
2. **make** (about 15-20 min)
   - installs `edge-tts`, `Pillow`, `numpy`, `metaai-sdk` and `agent-browser`, plus ffmpeg
   - **plan**: one Meta AI reply in JSON mode, validated and retried up to three times: title, two-line summary, a 5-6 word `one_liner` and up to 12 hashtags for the post, a `cast` (one fixed look per character, a separate entry per form when a character changes, e.g. "Ganesha (boy)" and "Ganesha") and five scenes with caption, a `tone` for the narrator (`calm`, `wonder`, `tense`, `sorrow`, `triumph`), narration (100-130 English words in total, 18-28 a scene, so the short stays under 60 s; shown as the subtitle; the first sentence of scene 1 must be a question to the viewer, and a plan without it is rejected and asked again), `narration_hi` (the same sentences in Hindi, in Devanagari, spoken by the Hindi voice; only written when the voice is Hindi), an empty-background description, camera (`push`, `pan_left`, `pan_right`), optional glow and light-ray position, and one to three layers (which cast members, pose, width, position, motion `breathe` / `sway` / `bob` / `hop` / `fly` / `drift`, flight path). Saved as `plan.json`
   - **paintings**: for every scene Meta AI paints the background with no people in it, and each layer as a single figure or one tight group on a flat chroma-green plate (the cast look is appended to every prompt so a character stays the same from scene to scene; glow / aura / halo wording is stripped from looks and poses first, because a painted aura blends into the green). A plate whose green drifted too far, that has a green-tinted glow around the figure (more than ~2.5 % of it), a darker green cast shadow painted beside it, or whose figure runs off the picture edge, is repainted up to twice with a stricter prompt. Typically 10-15 pictures at 25-45 s each
   - **cutouts**: the green is keyed out with PIL (plate colour sampled from the border, times a green-difference key so leftover tinted glow fades out, eroded alpha, green spill clamped, dark fringe), a soft shadow is pre-blurred per cutout, a light-ray texture is generated with numpy
   - **voice**: edge-tts per scene with word timings (`pipeline/speech.py`, cached as `audio/<scene>.words.json`, with the spoken text, voice and style in `audio/<scene>.txt` so a change of any of them is spoken again). edge-tts has no speaking styles, so expression is built from the outside (`speech.tts_shaped`): each sentence is its own request with rate and pitch set by the scene's `tone` and the sentence's shape (a question lifts, a line that trails off slows down, the closing takeaway settles a little lower and slower), the silence edge-tts pads around every clip (0.6-1.5 s behind it) is cut, and the sentences are joined again with pauses of a chosen length (0.3 s after a full stop, 0.45 s on a `...` beat or a question). A Hindi voice speaks `narration_hi`, and `speech.retime` lays the English subtitle over the Hindi word timings; the scene length is the recorded audio plus a short tail (0.55 s, 0.9 s on the first scene)
   - **render**: every cutout, shadow and background is resized once with Pillow to its on-screen size (cached under `rig/pre/` and `rig/cut/pre/`, not part of the artifact), then ffmpeg builds each scene from the background (pan or push, optional glow), the turning rays (a half-size texture turned every frame and blown up 2x, which looks the same and costs a third), each shadow + cutout with its motion expression (whole pixels by `overlay`, the remaining fraction as a per-layer sub-pixel `perspective` shift, the background pan the same way, so slow motion glides instead of stepping every other frame), the slow camera push or zoom as a sub-pixel `perspective` warp and the subtitles (edge-tts word timings, three or four words at a time from a PNG strip, the spoken word in saffron, shown 0.3 s after the voice starts), up to three scenes in parallel (1-2 min a scene alone); the clips are concatenated and temple bells are mixed under the voice (`pipeline/bells.py`, the same recipe as the folk-art short's `bells` music style: one soft ring at the start, one in each narration pause at least 5 s apart, one near the end, 18 dB under the voice), `thumb.jpg` is a poster built from the rig by `pipeline/thumbnail.py` (the protagonist's biggest cutout blown up on its darkened background plate with the rays, the plan's 2-4 word `hook` set in Yatra One, a thin saffron frame; falls back to a frame grab if a plate is missing) and `meta.json` carries title, the one-liner caption with `#shorts` + 14 trending tags for YouTube and `#reels` + 29 for Instagram (`pipeline/social.py`), hashtags and category for the uploader
   - artifacts: `mythology-final` (`final.mp4`, `thumb.jpg`, `meta.json`, `plan.json`, kept 7 days for the upload job and re-runs) and `mythology-rig` (the plan and every painting and cutout, to see what Meta AI made). The rig is deleted by the publish job as soon as the video is on the videos branch; it stays for 7 days only when a run fails before publishing, so the paintings can be looked at
   - the browser session is closed even when a step fails
3. **publish** - `publish_mythology.py` copies the files to `mythology/<slug>-<run>/` on the `videos` branch and rebuilds `mythology.json` and `mythology/README.md` (3 push retries).
4. **upload** - two calls of `upload-video.yml`: group `mythology` with `platforms: youtube` (a Short on every channel tagged `mythology`, today VedaVibe; with no such channel the job finds no account and is skipped) and group `story` with `platforms: instagram` (a Reel on every eligible Instagram account). Nothing goes to the story channel on YouTube. To re-post by hand use **Upload - YouTube / Instagram** with folder `mythology/<slug>-<run>`, video `final.mp4`, and group `story` + `instagram` or group `mythology` + `youtube`.
5. **report** - failure opens or comments the `pipeline-failure` issue, success closes it.

## Its own YouTube channel

Since 20 Dec the video has one: **VedaVibe** (`@VedaVibe-x1t`), stored as `YT_USER4` (1 and 2 are the story and
fact channels, 3 is the planned stickman channel on the Board). It was added like any other channel
([NotebookLM short > YouTube upload](/docs/notebooklm#3-youtube-upload-optional)): a Personal-mode project and a token
of the channel's own Google account, with `mythology` as its group:

```
YT_USER4_CLIENT_ID / YT_USER4_CLIENT_SECRET = the OAuth client of the channel's Personal-mode project
YT_USER4_REFRESH_TOKEN = token minted while logged in as the channel
YT_USER4_FOR = mythology
YT_USER4_NAME = VedaVibe
```

To renew the token later: `python pipeline/renew_secrets.py --only youtube --yt-user 4` (the client is kept in
`~/.ai-yt-channel/youtube/user4.json`). The workflow uploads the video there as a Short, with no series tag in the
title, next to the Instagram Reel. A second channel for the same video is one more `YT_USERn_*` set with
`YT_USERn_FOR = mythology`. How the group behaves:

- `mythology` is an opt-in group: only a channel whose `YT_USERn_FOR` names it gets these videos. A channel added
  without `YT_USERn_FOR` takes every other workflow's uploads (the folk-art stories, the fact Shorts) and not this
  one, so do not leave the secret out.
- The Maintain workflow starts writing `notes/told-mythology.txt` (the channel's titles) and, from the third video
  two days old, `notes/mythology.md` (its own audience notes), which this workflow then reads instead of
  `notes/story.md`; the [slot tuning](/docs/feedback#slot-tuning) judges the due time by this channel's views.
- On the dashboard the Board draws a `mythology` pill under the story lane with the channel behind it ("No YouTube
  account" when no channel is tagged). The channel's name and group come from its entry in the `DASHBOARD_ACCOUNTS`
  variable, `"YT_USER4": {"name": "VedaVibe", "for": ["mythology"]}`
  ([Dashboard](/docs/dashboard#how-accounts-map-to-secrets)).

To stop posting there, delete the channel's secrets or take `mythology` out of its `YT_USERn_FOR`.

## Run or re-render locally

```bash
pip install -r pipeline/requirements.txt -r pipeline/metaai/requirements.txt -r pipeline/mythology/requirements.txt
npm install -g agent-browser@0.45.0 && agent-browser install --with-deps   # Linux; Windows needs no --with-deps
export META_AI_DATR=... META_AI_ECTO_1_SESS=...                             # never commit these (or: --env path/to/.env)
python pipeline/mythology/make_video.py --topic "How Ganesha got his elephant head" --out work/ganesha
```

Everything is cached in the output folder, so a rerun resumes where it stopped. Useful options: `--redo s2` (repaint a whole scene) or `--redo s5:birds s1:bg` (one plate), `--scenes s1 s2` (render only these), `--no-render` (plan, paintings and voice only), `--fresh` (new plan, all paintings again), `--avoid file.txt` (one earlier title per line, for the auto pick), `--jobs 2` (parallel scene renders), `AGENT_BROWSER=/path/to/agent-browser` when the binary is not on `PATH`.

To tweak a story by hand, edit `plan.json` (narration, `narration_hi`, captions, layer positions, motions, cast looks) and rerun: only plates whose files are missing are painted again, so change the text freely and `--redo` the one plate you want repainted.
