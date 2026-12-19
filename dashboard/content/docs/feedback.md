# Audience feedback

The **notes** task of the **Maintain - Notes, analytics, cleanup** workflow closes the loop between what the channels publish and what the writers plan next. Every other day it reads the YouTube analytics of every upload channel, works out which kinds of videos kept viewers and which did not, lets **Meta AI** (the same free meta.ai browser session the fact and mythology videos use, so no LLM tokens) write a short page of notes per channel, and stores the notes on the `videos` branch. The next generation runs download their channel's notes and put them into the topic and script prompts. The notes are advice to the model: the word budgets, formats and voices stay as they are. The one thing the loop changes by itself is the **publishing time**: the daily **slots** task below moves a workflow's due time to the hour its channel's videos did best in, and moves it back when that did not work.

## What it does, step by step

1. **Read the analytics.** `pipeline/yt_analytics.py` (the same reader as the workflow's `report` task, which stops after this step) lists the latest uploads of each YouTube account from the upload secrets: views, likes, comments, length and, once the YouTube Analytics API is enabled on the OAuth client's project, watch time, % watched, where viewers drop off and where the views came from. Default: the last 60 uploads per channel over the last 28 days. `pipeline/ig_analytics.py` does the same for every Instagram account (`IG_USERn_ID` + `IG_USERn_TOKEN`): views, reach, saves, shares and average watch time per Reel, posting hour vs views; it goes into the run summary and `analytics/instagram/` in the artifact, not into the notes or the slot tuning.
2. **Tag every video with what made it.** `pipeline/learn_feedback.py` matches each title against the indexes on the `videos` branch: `videos.json` = folk-art story, `mythology.json` = Meta AI mythology, `nlm.json` = NotebookLM fact (with the genre the topic picker chose), `explainer.json` / `facts.json` = Meta AI fact video, `stickman.json` = stickman fact reel. Videos younger than 2 days are left out so the counts had time to settle.
3. **Build a digest per upload group.** The groups are whatever the channels name in `YT_USERn_FOR` (today `story`, where the folk-art story and mythology workflows post, and `nlm`, NotebookLM short and fact video; `stickman` once a channel uploads for the stickman reel). A channel without a `FOR` receives every workflow's uploads, so it joins every group a workflow uploads with (read from the `upload-video.yml` calls in `.github/workflows`). Per group: per-video rows plus medians by format (9:16 against 16:9), length bucket (under 45 s, 45-59, 60-69, 70-79, 80+), pipeline, genre and uploads-that-day (1-2 against 3+), and the top and bottom titles. Fewer than 3 videos in a group: no notes yet, the group is skipped with a line in the run summary. Two groups fed by the same channels get the same notes, asked for once.
4. **Write the notes.** Meta AI gets the digest and the previous notes and answers with one JSON object: `works` (3-6 lines with numbers), `avoid` (2-5), `titles` (2-4, quoting real titles), `length` (one line), `next_topics` (4-6 fresh subjects in the style of the winners), `summary` (one sentence). The answer is checked (every line under 160 characters, nothing empty) and asked again up to three times. When Meta AI is off, logged out or gives nothing usable, the notes come from fixed rules instead: only differences backed by at least 3 videos a side are reported, so a note file is always written and never invents a pattern from two videos.
5. **Publish.** `notes/<group>.md` for every group (the compact text the prompts get, at most 1,500 characters), `notes/<group>.json` (notes plus the full digest) and a dated copy under `notes/history/` go to the `videos` branch. Unchanged notes are not committed. The same files are also attached to the run as the `audience-notes` artifact together with the analytics JSON, and the run summary shows the notes in full.
6. **List what is on the channels.** `pipeline/told.py` writes `notes/told-<group>.txt`: the title of every upload on the group's channels, newest first, hashtags and the series tag removed (the reader in step 1 pages through the whole uploads playlist for it). This runs with the notes task and with the daily slots task, so the list is at most a day old. It exists because the indexes forget: `videos.json` drops a folk-art story after two weeks and manual uploads were never in one, and on the story channel fourteen stories went out two or three times within a month. The story picker and its dedupe steps read `notes/told-story.txt` next to the indexes (see [Story video](/docs/story)); the other pickers still read their index only.

## How the generators use the notes

Each generation workflow downloads the file of the group it uploads with right before planning (story and mythology: `notes/story.md`; NotebookLM short and fact video: `notes/nlm.md`; stickman reel: `notes/stickman.md`) and passes it as `--feedback`. `pipeline/feedback.py` strips the headings, cuts at 1,800 characters and adds one prompt section: "Audience feedback from this channel's YouTube analytics ... prefer the kinds of subjects, angles and hooks that worked, stay away from the kinds that did not. The word budget above stays the hard limit." The run log shows `audience notes: N lines, written DATE` when a file was used, or `no audience notes yet (Maintain workflow has not run)` / `audience notes: none` when there is nothing, in which case the run behaves exactly as before. The notes steer the choice of topic and the writing of the script; they cannot change the length target, the format, the voice or the schedule.

Once the topic is decided, the script prompt gets the notes without the `Try next` list (those are other titles, and Meta AI once wrote the spinning-coin script for an Omnitrix topic because of it) with a line that the stated topic stays the subject; a script or plan that mentions none of the topic's words is rejected and asked again (`feedback.off_topic`, up to three tries), so a video can no longer come out about a title from the notes.

What each one does with them:

- **Story video (folk art):** `pick_story.py` reads them when choosing the next tale and writing the script. Its length (70-85 words) and its hook rule (first sentence of 4 to 8 words) are fixed in the picker and win over a length the notes suggest.
- **Mythology video:** `make_video.py` reads them when choosing the story; the plan gets them without the ideas list and is checked against the story.
- **NotebookLM short:** `pick_topic.py` reads them when choosing the topic (on top of the genre weights: physics, space and science 3, technology and ai 1).
- **Fact video:** `make_video.py` reads them when choosing the topic; the script gets them without the ideas list and is checked against the topic.
- **Stickman reel:** `pick_fact.py` reads them when choosing the fact and writing the narration.

## Slot tuning

The **slots** task (`pipeline/tune_slots.py`, daily at 4:23 am IST, `53 22 * * *`) answers one question per workflow: is there an hour of the day in which this channel's videos get clearly more views than the slot the workflow publishes in now? If so it moves the slot there for a trial, checks whether the trial worked, and keeps or undoes the move. Everything it decides is written to `notes/slots.json` on the `videos` branch; the guard job of every generator (`published_today.py --slots <id>`) and the dashboard's `/api/trigger` read that file and use its due times instead of the `DUE_UTC` in the workflow file. The workflow files are never edited.

The loop, per workflow:

1. **Watch, 3 days.** Every video the workflow's channels published in the last 3 IST days (from any workflow, manual uploads too, at least 20 hours old so the counts had time) is bucketed by the hour it went live. The hour with the highest median views wins a trial when it has at least 2 videos on at least 2 different days, a median of at least 20 views, beats the median of the workflow's nearest own slot (its videos within 3 hours after the due time) by 25 % or more, lies inside the hours the crons cover (6 am to 8 pm IST, so the retries still exist), is 30 minutes clear of every other workflow's slot and 2 hours clear of the workflow's own other slot, leaves 30 minutes before the workflow's latest start where it has one (`LAST_START_UTC`; the story workflow: 4:00 pm IST, so its slot is never moved to 4 pm or later), and is not cooling down from a failed trial. The due time nearest to that hour moves; the other stays. Otherwise the slot stays and the summary says why ("best hour is its own", "too few videos", "30 min from the fact video's slot" and so on).
2. **Trial, 3 days.** After 3 days the workflow's own videos published in the new slot are compared with the median the old slot had (the reference, kept in the file). Worked (median at least the reference and above 0): the slot stays and the watch starts again from there, so a slot can move more than once. Did not work, or fewer than 2 own videos even after 6 days (the retries kept failing, for example): back to the configured `DUE_UTC` of the workflow file, the original slot, and that hour is not tried again for 14 days.
3. **Fall back by itself.** The guard and the dashboard trust `notes/slots.json` only while it is less than 4 days old. If Maintain stops running the configured slots apply again without anyone doing anything; the guard log says `slot tuning: notes/slots.json is N h old, configured due times apply`.

Where to see it: the Maintain run summary (one table, per workflow configured and active times, phase and the day's decision), `notes/slots.json` (also the `publishing-slots` artifact of the run; `history` keeps the last 30 decisions), the guard log of every generator run (`slot tuning (trial): due at 02:00, 07:30 UTC (7:30 am, 1:00 pm IST) instead of the configured 02:00, 10:00`) and the dashboard board, where a moved workflow shows its active due time with the configured one next to it.

To switch it off set the repository variable `SLOT_TUNING` to `off`: the next daily run puts every workflow back on its configured slot, forgets the trial state and keeps writing the file (so nothing goes stale); delete the variable to let it learn again. The `reset_slots` input of a manual run (task = slots) does the same once. Changing a `DUE_UTC` in a workflow file also resets that workflow's state on the next run, so edited slots are respected right away.

The configured times themselves were set from the same kind of data on 20 Dec, over the 46 story Shorts of 25 Nov to 18 Dec instead of 3 days. **Story channel:** the hour made no difference as long as the Short was out before 4:30 pm IST. In the week the feed was showing them (11 to 17 Dec), 15 of 15 Shorts published before 4:30 pm got 300+ views (median 967; 7:55 am, 12:30 pm and 3:18 to 4:29 pm alike; on the 4 days with a morning and an afternoon folk-art Short each won twice), and 0 of 7 published after 4:30 pm did (median 8). So the morning slot stayed at 7:30 am, the afternoon slot moved from 3:30 to 3:00 pm (a run takes 21 to 60 minutes from the due time to the upload, which put the old slot between 3:51 and 4:30 pm) and no story run starts after 4:00 pm. All seven late uploads came from the mythology workflow and were the third or later upload of their day, so "late in the day" cannot be told apart completely from "one upload too many"; but the same workflow's four uploads before 4:30 pm got 338 to 986 views, and a third upload of the day at 3:54 and at 4:05 pm did get its 1,000. No folk-art Short has gone out after 4:30 pm, and the latest start keeps it that way. **Fact channel:** no hour stands out (14 days with a morning and an afternoon NotebookLM short: morning ahead on 6, afternoon on 8; the 7 am hour has a median of 68 views over 14 Shorts, the 3 pm hour 42 over 21, and no evening cliff shows in its 3 late uploads), so its times stayed as they were.

Limits: it moves whole slots to whole hours (the crons run on fixed minutes, so a due time of 1:00 pm means the first try at 1:22 pm); it reads views only, not retention; 3 days of data are thin, which is why the 25 % margin, the 2-videos-on-2-days rule and the 20-views floor exist; and a channel that uploads for several workflows credits every hour's views to all of them, so two workflows on one channel are kept 30 minutes apart rather than judged separately.

## Monetization meter

Every YouTube query of the Maintain workflow (the notes, slots and report tasks) ends with a meter per channel: how far it is from each YouTube Partner Program tier. The gates (checked 18 Dec 2026) are subscribers **and** 3 public uploads in the last 90 days **and** either public Shorts views in the last 90 days or public watch hours in the last 365 days:

| Tier | Subscribers | Shorts views, 90 days | or watch hours, 365 days |
|---|---:|---:|---:|
| Fan funding (memberships, Super Thanks, shopping) | 500 | 3M | 3,000 |
| Ads | 1,000 | 10M | 4,000 |
| Ads from 1 Feb 2027 | 1,000 | 20M | 8,000 |

YouTube counts Shorts views as the views of public Shorts in the Shorts feed and watch hours as the hours of long-form videos only, so the meter takes the Shorts views from the Analytics API's `insightPlaybackLocationType` (`SHORTS_FEED`) and the hours from `creatorContentType` (everything but `SHORTS`); when the API labels no content as Shorts although the feed had views (seen live on both channels), it falls back to the watch time outside the Shorts feed for the hours and says so (`method: playback_location` in the JSON, a note in the report). For channels that post Shorts the views gate is the one that matters. `pipeline/yt_analytics.py` asks for those numbers over the last 90 and 365 days and the last 28 days of both plus the subscribers gained, takes the subscriber count and the uploads from the Data API, and works out per tier the share of each gate, the overall share (the subscribers gate, the uploads gate and the better of the two reach gates, whichever is furthest behind), the daily pace the rolling gates need (3M in 90 days is 33,333 Shorts views a day, sustained) and how many days each gate is away at the current pace (never, when the pace sustained over the whole window would still fall short). Without the Analytics API the meter is an estimate from the public counts (the lifetime views of the videos published in the window stand in for the window; watch hours and subscriber pace unknown) and says so.

Where to see it: the **Monetization meter** section of each channel in the Maintain run summary (headline, pace, one table of the gates against the three tiers); `notes/meter.json` on the `videos` branch, written by the notes and slots tasks (so at most a day old; the read-only report task only shows it) with the numbers, pace and tiers of every channel; and the dashboard board, where a YouTube account tile reads "7 % to fan funding" and the account's panel has a bar per tier, the four gates of the next tier with the pace and the days to each, and when the file was written.

## Weekly compilation

The meter's watch-hour gate (3,000 h for fan funding, 4,000 h for ads) is one the Shorts-only channels can never move: time watched in the Shorts feed is not counted. The **Generate - Weekly compilation (folk tales)** workflow (`generate-compilation-video.yml`, `pipeline/compile_week.py`) gives the story channel a long-form video every Sunday at 10:00 am IST without making anything new:

1. **pick**: the last 7 days of `videos.json` (folk-art Shorts) and `mythology.json` on the `videos` branch, minus pruned entries. The story channel's view counts (read with the same upload tokens, Data API only; without them the newest stories rank first) put the best stories first, folk-art before mythology on a tie; a story both pipelines told is kept once. Up to 10 stories and 12 minutes, at least 4 stories and 3 minutes, otherwise the run ends green with a "no compilation this week" note. The picked folders are added to a sparse checkout of the branch, nothing else is downloaded.
2. **build**: ffmpeg puts every Short, scaled to the full 1080 height, over a blurred and darkened frame of itself, with a side panel on the left (story i of n, the title) and the right (series, "a new story every day", subscribe), fades the picture and the sound in and out and matches the loudness (`loudnorm` to -16 LUFS); the segments are concatenated without a second encode. The thumbnail is the count and FOLK TALES over a blur of the top story's poster with up to three of the stories' own posters as cards. `meta.json` gets the title ("7 Indian Folk Tales: <top story> & More Stories"), a description with chapter times, the hashtags the stories used most and an owner comment.
3. **publish**: `compilations/<slug>-<run>/meta.json` + `thumb.jpg` and an entry in `compilations.json` on the branch. The MP4 itself is 50-150 MB, over GitHub's 100 MB file limit, so it stays in the run artifact `compilation-final` (14 days); the upload job takes it from there, and a re-upload later means re-running the workflow. The Monday cleanup prunes compilation folders like the other media and marks the index entries.
4. **upload**: `upload-video.yml` with `platforms=youtube`, `yt_kind=video` (no #Shorts, youtu.be link, the thumbnail set) and no series tag, to the accounts of group `story`.

The weekly video also gives the channel browse and suggested traffic, which Shorts rarely get, and a place for the subscribe ask (the panel, the description, the owner comment) to land with people who watch for minutes rather than seconds. Run it by hand with `upload=off` to build and inspect the artifact without posting, or with `sources=folk` / `mythology` and other `days` / `max_videos` / `min_videos` to shape it.

## Adding a channel

Nothing in the loop is tied to a channel name. A channel is in it as soon as its upload secrets exist (see the [Overview](/docs#upload-accounts)):

- A second channel for an existing group (`YT_USER3_FOR=story`): its videos join the `story` digest and notes from the next notes run; the story and mythology workflows upload to both channels and already read `notes/story.md`. The first line of the notes lists every channel they came from.
- A channel for a new workflow (`YT_USER3_FOR=stickman`): the notes run finds the group from the secret and writes `notes/stickman.md` once that channel has 3 videos at least 2 days old; the stickman workflow downloads that file.
- A channel with no `FOR`: it takes every workflow's uploads, so its videos count in every workflow group's notes.
- A new workflow of your own: upload with `upload-video.yml` and a `group` of your choice, download `notes/<group>.md` from the `videos` branch before planning and pass it as `--feedback` through `pipeline/feedback.py` (the three lines the stickman workflow uses). The notes run reads the group from the workflow file, so a channel without `FOR` covers it too.

A group named by a channel that no workflow uploads with gets its notes anyway (a `::notice::` in the run says so); a group that no channel names gets none.

## Schedule and running it by hand

Notes are scheduled at 3:53 am IST every other day (`23 22 */2 * *`), a few hours before the first generation slot of the day, so new notes are in place before the 7 am videos; the slot tuning runs daily at 4:23 am IST (`53 22 * * *`), a notes run does the slots as well. Notes take about 6 minutes with Meta AI (installing the browser stack is most of it) and about 1 minute without; a slots-only run about 1 minute.

By hand (Actions > Maintain - Notes, analytics, cleanup > Run workflow, `task` = notes; `task` = slots runs the slot tuning only; `task` = report gives the analytics only, read-only, nothing written to the `videos` branch):

| Input | Default | What |
|---|---|---|
| `days` | 28 | analytics period in days, ending yesterday (0 = since the first upload) |
| `videos` | 60 | latest uploads to look at per channel |
| `use_meta` | on | let Meta AI write the notes; off = rule-based notes only, no browser |
| `reset_slots` | off | put every workflow back on its configured slot and forget the trial state (task = notes or slots) |

Scheduled runs always use Meta AI. A run with `use_meta` off is the quick way to check that the analytics and the indexes line up before trusting the Meta AI notes.

## Reading a notes file

```
Audience notes for IExplainHinduism, written 2026-12-01 from 23 videos (views + retention; meta-ai).
Short mythology Shorts with a question hook lead; long folk tales and third uploads of the day trail.

Works:
- 45-59 s videos lead (median 310 views over 9)
- ...
Avoid:
- more than 2 uploads a day (median 40 views against 210 on calmer days)
- ...
Title style:
- "Why did Hanuman burn Lanka?" (980 views, 52 s)
Try next:
- ...
Length: 45-59 s did best (median 310 views); stay at the short end of the budget
```

The first line says which channel, when, from how many videos, whether retention data was available (`public view counts` means the Analytics API is still off) and who wrote it (`meta-ai` or `rule-based`). The `.json` next to it holds the full digest (every medians table and the per-video rows), which is the place to look when a note seems off. `history/` keeps one dated JSON per run, so a change of advice can be traced to the numbers that caused it.

## Secrets it uses

| Name | Needed? | Used for |
|---|---|---|
| the YouTube upload secrets (`YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_USERn_REFRESH_TOKEN` ..., see the [Overview](/docs#upload-accounts)) | yes | reading each channel's analytics; the tokens already carry the analytics scope |
| META_AI_DATR, META_AI_ECTO_1_SESS (META_AI_ABRA_SESS optional) | for Meta AI notes | the meta.ai browser session; without them the notes are rule-based |
| `GITHUB_TOKEN` (provided by Actions) | yes | reading the indexes and pushing `notes/` to the `videos` branch |
| `SLOT_TUNING` (repository variable, not a secret) | no | `off` switches the slot tuning off and puts the configured slots back; unset or anything else = on |

The YouTube Analytics API has to be enabled once on the OAuth client's Google Cloud project (APIs & Services > Library > YouTube Analytics API; the run log prints the link). Until then the notes are built from public counts only: views, likes and comments, with no watch-time or drop-off findings.

## Limits

- Three videos a group before any notes are written; the first useful notes need a week or two of uploads.
- Titles are matched against the indexes with punctuation and `#Shorts` removed; a video uploaded by hand with a changed title stays untagged (it still counts in the format and length tables, just not in the per-pipeline ones).
- Meta AI's notes are checked for shape, not for truth. The rule-based numbers in the `.json` are the reference; the Meta AI text is advice to a writer, nothing more.
- Instagram is not read; the notes come from YouTube only, and the Reels on Instagram get the same videos.
