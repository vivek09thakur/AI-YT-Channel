# Bhajan short

GitHub Action (`.github/workflows/generate-bhajan-short.yml`) that makes a 45-60 s devotional short, 1080x1920, three mornings a week for the **story channel** (every account tagged for group **`story`**): a few verses of a stotra people are searching for this week, recited by a Hindi voice with the Devanagari lines and their English meaning on screen, over a synthesised tanpura drone and temple bells, on devotional art **Meta AI** paints. It needs no LLM key and no video model; the browser session, the chroma keyer and the ffmpeg rig are the [Mythology video](/docs/mythology)'s (`pipeline/mythology/make_video.py` is imported, not copied).

Why recited and not sung: the idea was a trending bhajan (Hanuman Chalisa, Vishnu Sahasranama, Shiv Tandav...) over devotional pictures. The recordings everyone knows are copyrighted. YouTube's licensed Shorts sounds exist only inside the YouTube app (the Data API has no way to attach one, and driving the app with a script is against its terms), and a recording baked into an upload gets a Content ID claim: the Short stays up but the revenue goes to the label, which is exactly what the channel is working toward. The verses themselves are centuries old (Tulsidas, Adi Shankara, the Puranas, the Gita, the Vedas) and in the public domain, so the short recites them: a neutral Hindi voice (edge-tts, `hi-IN-MadhurNeural`) speaks the words, not a singer, and the music is made from numbers in `pipeline/bhajan/bed.py`, so nothing in the file can be matched to a recording.

| | Mythology video | Bhajan short |
|---|---|---|
| Workflow | `generate-mythology-video.yml` | `generate-bhajan-short.yml` |
| Scripts | `pipeline/mythology/*.py` | `pipeline/bhajan/*.py` (+ `pipeline/mythology/make_video.py` as a library) |
| Words | Meta AI writes a 5-scene story | fixed catalogue, `pipeline/bhajan/catalog.py`: 10 stotras, 87 verses with meanings |
| Pictures | 10-15 paintings, several figures a scene | 3 backgrounds + 3 full-length deity plates |
| Output on `videos` branch | `mythology/`, `mythology.json` | `bhajan/`, `bhajan.json`, `bhajan/README.md` |
| Schedule | daily, 12:30 pm IST, slot tuning | Tuesday, Thursday, Saturday, 6:00 am IST, fixed |

## The catalogue

`pipeline/bhajan/catalog.py` holds, per stotra: the verses (`hi` = one or two Devanagari lines as shown on screen, `en` = the meaning), the deity and author, the weekdays the deity is worshipped on (Monday Shiva; Tuesday and Saturday Hanuman; Wednesday Ganesha and Krishna; Thursday Vishnu and Rama; Friday the Goddess; Sunday Surya), the YouTube search that measures how it trends, the greeting the short ends on (जय श्री राम...), an accent colour, and the art directions: a fixed description of the deity, three poses and three settings. A "verse" is one unit of recitation of 8-12 s: two chaupais of the Chalisa, one shloka of a stotram.

| Stotra | Verses | Deity | Days |
|---|---|---|---|
| Hanuman Chalisa (2 opening dohas, the 40 chaupais in pairs, the closing doha) | 23 | Hanuman | Tue, Sat |
| Vishnu stotram (Shantakaram, Mangalam Bhagavan Vishnu, Kayena vacha, Om namo bhagavate vasudevaya) | 8 | Vishnu | Wed, Thu |
| Shiva stotram (Karpuragauram, Mahamrityunjaya, Lingashtakam, Rudrashtakam opening) | 8 | Shiva | Mon, Sat |
| Krishna stotram (Vasudevasutam, Madhurashtakam, Mukam karoti, Gita 4.7-8, the Mahamantra) | 8 | Krishna | Wed, Thu |
| Ganesh stotram (Vakratunda, Gajananam, Shuklambaradharam, Ganesh Gayatri) | 6 | Ganesha | Tue, Wed |
| Durga stotram (Ya devi sarvabhuteshu, Sarvamangala mangalye, Argala, Jayanti mangala kali) | 7 | Durga | Tue, Fri |
| Mahalakshmi stotram (Mahalakshmi Ashtakam, Lakshmi Gayatri) | 6 | Lakshmi | Fri |
| Shri Ram stuti (Shri Ramchandra kripalu, Rama Raksha shlokas) | 8 | Rama | Tue, Thu, Sun |
| Surya mantra (Gayatri, Japakusuma, Aditya Hridayam) | 5 | Surya | Sun |
| Morning prayers (Karagre vasate, Samudravasane, Guru stotra, the Shanti mantras) | 8 | - | every day |

To add a stotra copy an entry, keep every `hi` to two lines at most (the panel has room for two; `pipeline/tests/test_bhajan.py` checks it) and add the id to the `stotra` choice list in the workflow file (the same test checks they match).

## The pick

Every scheduled run (and a manual one without `stotra`) scores the ten stotras and takes the best:

- **trend**, 0 to 3 points: with the story channel's YouTube token (`YT_USERn_*`, read-only here) the run asks search.list for the ten most watched videos of the last 7 days in India for each stotra's query and adds their views; the most watched stotra gets 3, the least 0, log scale in between (about 1,000 quota units a run of the 10,000 a day). Without a token everything gets 0 here and the weekday decides.
- **weekday**, 0 to 3 points: the deity's day. On a Tuesday Hanuman starts with 3.
- **recency**: a stotra this channel did in the last 5 days loses 6 points, in the last 12 days 3, in the last 21 days 1 (`bhajan.json` on the `videos` branch is the memory).

Then the **verses**: the short continues where the last short of that stotra stopped (Chaupai 1-5, then 6-10, ... wrapping to the start), as many as fit 42-58 s of voice and pauses; when the stotra ends before 42 s the window grows backwards so the closing verses are heard with the ones before them. So a stotra is covered as a series over a few weeks, and the title carries the range: "हनुमान चालीसा | Hanuman Chalisa Chaupai 1-5 with Meaning".

## Run it by hand

Actions > **Generate - Bhajan short (Meta AI)** > Run workflow:

- `stotra` - empty = the pick above; or one of the ten ids
- `start` - 0-based index of the first verse; empty = continue after the last short of that stotra (`bhajan.json`). For the Chalisa, 0 and 1 are the opening dohas, 2 is Chaupai 1
- `voice` - `hi-IN-MadhurNeural` (male, default), `hi-IN-SwaraNeural` (female) or `en-US-BrianMultilingualNeural`
- `upload` - `auto` = every account allowed for group `story`; `off` = publish to the `videos` branch only
- `yt_privacy` - `public`, `unlisted`, `private`

Scheduled on Tuesday, Thursday and Saturday, due 6:00 am IST: the morning-prayer hour, 90 minutes before the story channel's 7:30 am folk-art Short. The cron ticks every 30 minutes from 5:42 am to 9:12 am IST on those days (`12,42 0-3 * * 2,4,6`, UTC); the same guard job as the other generators (`pipeline/published_today.py` on `bhajan.json`, target 1, 150-minute window) lets a tick work only while the day's short is due and still missing, so a tick that failed on Meta AI is retried by the next one and nothing is made before 6 am or after 8:30 am. The due time is fixed: the [slot tuning](/docs/feedback#slot-tuning) assumes a daily schedule and leaves this workflow alone, and the dashboard's trigger does not start it (GitHub's cron only). Manual runs ignore the guard. To pause it, comment out the `schedule:` block at the top of the workflow file.

## Pipeline

1. **precheck** - the two Meta AI cookie secrets exist; at least one upload account for group `story` (the run cancels itself with the reason in the summary when there is none; skipped for `upload=off`).
2. **make** (about 10-15 min)
   - installs `edge-tts`, `Pillow` (with `libfribidi0` so it shapes Devanagari: conjuncts and matras come out wrong without it, and the run stops if raqm is missing), `numpy`, `metaai-sdk`, `agent-browser` and ffmpeg; downloads `bhajan.json` from the `videos` branch as the history
   - **pick and voice**: scores the stotras, chooses the verse window, speaks every verse with edge-tts (`pipeline/speech.py`, calm tone, 12 % slower, a touch lower; word timings kept) and the greeting, and lays them on one track: 0.9 s lead-in, 1 s pause between verses, the greeting 0.7 s after the last verse, 3.2 s outro. Cached under `work/audio/`, the decisions in `work/plan.json`
   - **bed** (`pipeline/bhajan/bed.py`): a tanpura tuned to the voice's register (Pa, Sa, Sa, low Sa plucked in a 4.4 s cycle, additive synthesis with the jawari sweep of the harmonics), a soft three-sine pad under it, temple bells from `pipeline/bells.py` rung in the pauses (one at the start, one in each gap of 5 s or more, one near the end), a little stone-hall echo on the voice. Levels are set with ffmpeg's ebur128: voice -16 LUFS, bed 13 dB under it, final mix around -16 LUFS with 1 dB of headroom
   - **paintings**: three scenes (two verses each, at most three paintings a short). For each Meta AI paints the setting with no figure in it and the deity full-length on a flat chroma-green plate, in a luminous devotional style (saturated colour, gold light, maroon and saffron); the deity description from the catalogue is appended to every prompt so the figure stays the same across scenes. Plates that fail the mythology pipeline's checks (green drift, green halo, cast shadow, figure off the edge) are repainted up to twice. `--placeholder` draws test plates instead, for local runs without cookies
   - **cutouts and text**: the green is keyed out with PIL, a shadow and the ray texture are made with numpy; Pillow renders the title band (name in Devanagari over "Hanuman Chalisa · Chaupai 1-5 · with meaning"), one PNG strip per verse (row 0 the plain panel, row k the panel with word k in the accent colour, Noto Sans Devanagari Bold 58 px and Poppins 34 px for the meaning, shrunk to fit) and the closing card (greeting, transliteration, "Follow for the next verses")
   - **render**: each scene from its background (slow push), the turning rays behind the deity's head (an 800 px texture turned every frame and blown up, the same look at a third of the cost), twelve drifting light motes, the deity breathing (sub-pixel `perspective` shift) with its shadow, the title band, the verse panel cropping the row of the word being spoken (`gte`/`lt` on the edge-tts word times) and the outro card; the three scenes in parallel, cross-faded (0.6 s) and muxed with the mix, `-t` to the planned length. `thumb.jpg` is the first scene's frame with the title; `meta.json` carries the title, the verses with their meanings in the description ("Verses by Tulsidas (public domain). Voice: Hindi text-to-speech; music: synthesised tanpura and bells."), `#shorts` + the stotra's tags via `pipeline/social.py`, category and the range for the publisher
   - artifacts: `bhajan-final` (`final.mp4`, `thumb.jpg`, `meta.json`, `plan.json`) and `bhajan-rig` (the paintings, cutouts and strips; deleted by the publish job once the video is on the branch, kept 7 days on a failed run)
3. **publish** - `publish_bhajan.py` copies the files to `bhajan/<slug>-<run>/` on the `videos` branch and rebuilds `bhajan.json` (stotra, verse range, labels, date: the memory of the pick) and `bhajan/README.md`.
4. **upload** - `upload-video.yml` with group `story`: YouTube Short + Instagram Reel on every eligible account. To re-post by hand use **Upload - YouTube / Instagram** with folder `bhajan/<slug>-<run>`, video `final.mp4`, group `story`.
5. **report** - failure opens or comments the `pipeline-failure` issue, success closes it.

The Maintain workflow's cleanup prunes `bhajan/` folders older than 14 days like the other media folders and keeps the `bhajan.json` entries (marked `pruned`), so the pick's memory survives.

## Run or re-render locally

```bash
pip install -r pipeline/requirements.txt -r pipeline/metaai/requirements.txt -r pipeline/mythology/requirements.txt
# Pillow needs raqm + fribidi for Devanagari: Linux `apt install libfribidi0`; on Windows drop libfribidi-0.dll next to python.exe
python pipeline/bhajan/make_short.py --out work/hc --stotra hanuman-chalisa --start 2 --placeholder --no-trending   # no Meta AI, test plates
export META_AI_DATR=... META_AI_ECTO_1_SESS=...                                                                     # or --env path/to/.env
python pipeline/bhajan/make_short.py --out work/hc --history bhajan.json                                            # the real thing
```

Everything is cached in `--out` (`audio/`, `rig/`, `clips/`, `plan.json`), so a rerun resumes. `--weekday 1` pretends it is Tuesday for the pick, `--voice hi-IN-SwaraNeural` for the female voice, `--jobs 3` renders the scenes in parallel. Tests: `python -m unittest pipeline.tests.test_bhajan`.
