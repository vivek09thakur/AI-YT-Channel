# Audience feedback

The **notes** task of the **Maintain - Audience notes, analytics, cleanup** workflow closes the loop between what the channels publish and what the writers plan next. Every other day it reads the YouTube analytics of every upload channel, works out which kinds of videos kept viewers and which did not, lets **Meta AI** (the same free meta.ai browser session the fact and mythology videos use, so no LLM tokens) write a short page of notes per channel, and stores the notes on the `videos` branch. The next generation runs download their channel's notes and put them into the topic and script prompts. Nothing is changed automatically beyond that: the notes are advice to the model, the word budgets and schedules stay as they are.

## What it does, step by step

1. **Read the analytics.** `pipeline/yt_analytics.py` (the same reader as the workflow's `report` task, which stops after this step) lists the latest uploads of each YouTube account from the upload secrets: views, likes, comments, length and, once the YouTube Analytics API is enabled on the OAuth client's project, watch time, % watched, where viewers drop off and where the views came from. Default: the last 60 uploads per channel over the last 28 days.
2. **Tag every video with what made it.** `pipeline/learn_feedback.py` matches each title against the indexes on the `videos` branch: `videos.json` = folk-art story, `mythology.json` = Meta AI mythology, `nlm.json` = NotebookLM fact (with the genre the topic picker chose), `explainer.json` / `facts.json` = Meta AI fact video, `stickman.json` = stickman fact reel. Videos younger than 2 days are left out so the counts had time to settle.
3. **Build a digest per upload group.** The groups are whatever the channels name in `YT_USERn_FOR` (today `story`, where the folk-art story and mythology workflows post, and `nlm`, NotebookLM short and fact video; `stickman` once a channel uploads for the stickman reel). A channel without a `FOR` receives every workflow's uploads, so it joins every group a workflow uploads with (read from the `upload-video.yml` calls in `.github/workflows`). Per group: per-video rows plus medians by format (9:16 against 16:9), length bucket (under 45 s, 45-59, 60-69, 70-79, 80+), pipeline, genre and uploads-that-day (1-2 against 3+), and the top and bottom titles. Fewer than 3 videos in a group: no notes yet, the group is skipped with a line in the run summary. Two groups fed by the same channels get the same notes, asked for once.
4. **Write the notes.** Meta AI gets the digest and the previous notes and answers with one JSON object: `works` (3-6 lines with numbers), `avoid` (2-5), `titles` (2-4, quoting real titles), `length` (one line), `next_topics` (4-6 fresh subjects in the style of the winners), `summary` (one sentence). The answer is checked (every line under 160 characters, nothing empty) and asked again up to three times. When Meta AI is off, logged out or gives nothing usable, the notes come from fixed rules instead: only differences backed by at least 3 videos a side are reported, so a note file is always written and never invents a pattern from two videos.
5. **Publish.** `notes/<group>.md` for every group (the compact text the prompts get, at most 1,500 characters), `notes/<group>.json` (notes plus the full digest) and a dated copy under `notes/history/` go to the `videos` branch. Unchanged notes are not committed. The same files are also attached to the run as the `audience-notes` artifact together with the analytics JSON, and the run summary shows the notes in full.

## How the generators use the notes

Each generation workflow downloads the file of the group it uploads with right before planning (story and mythology: `notes/story.md`; NotebookLM short and fact video: `notes/nlm.md`; stickman reel: `notes/stickman.md`) and passes it as `--feedback`. `pipeline/feedback.py` strips the headings, cuts at 1,800 characters and adds one prompt section: "Audience feedback from this channel's YouTube analytics ... prefer the kinds of subjects, angles and hooks that worked, stay away from the kinds that did not. The word budget above stays the hard limit." The run log shows `audience notes: N lines, written DATE` when a file was used, or `no audience notes yet (Maintain workflow has not run)` / `audience notes: none` when there is nothing, in which case the run behaves exactly as before. The notes steer the choice of topic and the writing of the script; they cannot change the length target, the format, the voice or the schedule.

Once the topic is decided, the script prompt gets the notes without the `Try next` list (those are other titles, and Meta AI once wrote the spinning-coin script for an Omnitrix topic because of it) with a line that the stated topic stays the subject; a script or plan that mentions none of the topic's words is rejected and asked again (`feedback.off_topic`, up to three tries), so a video can no longer come out about a title from the notes.

What each one does with them:

- **Story video (folk art):** `pick_story.py` reads them when choosing the next tale and writing the script.
- **Mythology video:** `make_video.py` reads them when choosing the story; the plan gets them without the ideas list and is checked against the story.
- **NotebookLM short:** `pick_topic.py` reads them when choosing the topic (on top of the genre weights: physics, space and science 3, technology and ai 1).
- **Fact video:** `make_video.py` reads them when choosing the topic; the script gets them without the ideas list and is checked against the topic.
- **Stickman reel:** `pick_fact.py` reads them when choosing the fact and writing the narration.

## Adding a channel

Nothing in the loop is tied to a channel name. A channel is in it as soon as its upload secrets exist (see the [Overview](/docs#upload-accounts)):

- A second channel for an existing group (`YT_USER3_FOR=story`): its videos join the `story` digest and notes from the next notes run; the story and mythology workflows upload to both channels and already read `notes/story.md`. The first line of the notes lists every channel they came from.
- A channel for a new workflow (`YT_USER3_FOR=stickman`): the notes run finds the group from the secret and writes `notes/stickman.md` once that channel has 3 videos at least 2 days old; the stickman workflow downloads that file.
- A channel with no `FOR`: it takes every workflow's uploads, so its videos count in every workflow group's notes.
- A new workflow of your own: upload with `upload-video.yml` and a `group` of your choice, download `notes/<group>.md` from the `videos` branch before planning and pass it as `--feedback` through `pipeline/feedback.py` (the three lines the stickman workflow uses). The notes run reads the group from the workflow file, so a channel without `FOR` covers it too.

A group named by a channel that no workflow uploads with gets its notes anyway (a `::notice::` in the run says so); a group that no channel names gets none.

## Schedule and running it by hand

Scheduled at 3:53 am IST every other day (`23 22 */2 * *`), a few hours before the first generation slot of the day, so new notes are in place before the 7 am videos. It takes about 6 minutes with Meta AI (installing the browser stack is most of it) and about 1 minute without.

By hand (Actions > Maintain - Audience notes, analytics, cleanup > Run workflow, `task` = notes; `task` = report gives the analytics only, read-only, nothing written to the `videos` branch):

| Input | Default | What |
|---|---|---|
| `days` | 28 | analytics period in days, ending yesterday (0 = since the first upload) |
| `videos` | 60 | latest uploads to look at per channel |
| `use_meta` | on | let Meta AI write the notes; off = rule-based notes only, no browser |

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

The YouTube Analytics API has to be enabled once on the OAuth client's Google Cloud project (APIs & Services > Library > YouTube Analytics API; the run log prints the link). Until then the notes are built from public counts only: views, likes and comments, with no watch-time or drop-off findings.

## Limits

- Three videos a group before any notes are written; the first useful notes need a week or two of uploads.
- Titles are matched against the indexes with punctuation and `#Shorts` removed; a video uploaded by hand with a changed title stays untagged (it still counts in the format and length tables, just not in the per-pipeline ones).
- Meta AI's notes are checked for shape, not for truth. The rule-based numbers in the `.json` are the reference; the Meta AI text is advice to a writer, nothing more.
- Instagram is not read; the notes come from YouTube only, and the Reels on Instagram get the same videos.
