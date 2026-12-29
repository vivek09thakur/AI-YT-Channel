# TODO

## Open

### Account secrets (repo > Settings > Secrets and variables > Actions)

Tokens come from the account owner's login (Instagram: Meta Business account / app tester; YouTube: OAuth consent on the channel's Google account, shared `YT_CLIENT_ID` / `YT_CLIENT_SECRET`, owner added as GCP test user).

- [ ] **IG_USER2 - Pauranik Katha (`story`)**: `IG_USER2_ID`, `IG_USER2_TOKEN`, `IG_USER2_FOR=story`, `IG_USER2_NAME=Pauranik Katha`
- [ ] **YT_USER3 - stickman channel (`stickman`)**: `YT_USER3_REFRESH_TOKEN`, `YT_USER3_FOR=stickman`, `YT_USER3_NAME=<channel name>`
- [ ] Test each new account once with Actions > **Upload - YouTube / Instagram** (group = its group, platform = its platform, `yt_privacy=private` first)

### Repo

- [ ] Fill the `DASHBOARD_ACCOUNTS` repo variable with each account's name and workflow groups so the board draws solid arrows (`gh variable set DASHBOARD_ACCOUNTS`, format in the [dashboard docs](https://gwua-dashboard.vercel.app/yt/docs/dashboard))
- [ ] Rotate the dashboard credentials: new fine-grained PAT (`Actions` read and write for the trigger; read-only `Secrets`, `Variables`, `Contents`, `Issues`) and a new `DASHBOARD_USERS` password; update the local `.env.local` (repo root, git-ignored) and the Vercel project `gwua-dashboard` (in the GWUA repo's `dashboard/`: `vercel env add GITHUB_TOKEN production --sensitive --force`), then revoke the old PAT. Mint `SECRETS_WRITE_TOKEN` (this repo only, `Secrets` read and write, nothing else) as its own token for the extend job of **Maintain** (task secrets) at the same time, so the write permission stops living in the dashboard's token
- [ ] Regenerate any other tokens that were ever pasted into chat or committed

## Done

- [x] Brainrot trial on the fact reel's page (30 Dec 2026): every scheduled reel is a 30 to 40 second rhyme that a made-up hero tells himself, with a nonsense catchword chanted over a beat (`pipeline/explainer/brainrot.py`: hero, story shape and rhyme by Meta AI; `beat.py`: the beat, synthesised with numpy; the low-poly stage as it was). `generate-fact-video.yml` follows the repository variable `FACT_GENRE`, `brainrot` while it is not set; `FACT_GENRE` = `fandom` ends the trial. What to compare with: the eight fandom reels of 21 to 28 Dec had a median of 10.5 likes on the page (47, 35, 25, 14, 7, 1, 0, 0); views are only in the Instagram app, the token cannot read insights
- [x] The fact channel (crocodile.explains) is a fandom channel (30 Dec 2026): every NotebookLM short is a "why / how" question about Pokemon, Ben 10 or the MCU, weighted 3 : 2 : 2 and never the franchise that went out last (`pipeline/notebooklm/pick_topic.py`, `--genre fandom`, the default of `generate-notebooklm-short.yml`). Up to 28 Dec its nine fandom Shorts had a median of 134 views on YouTube against 39.5 for the 48 science ones, with Pokemon far ahead (1014, 980, 341) and Ben 10 behind (36, 15, 3). The way back: `GENRE` and the default of the `genre` input in the workflow file to `auto`
- [x] Fact video played as a low-poly 3D scene (27 Dec 2026): a three.js stage in the look of the `/low-poly` skill of [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills) (MIT) in `.github/skills/low-poly` (13 places, people and creatures from recipes, 62 props, 50 actions, pixel captions), a stage plan written by Meta AI in one prompt (`pipeline/prompt/CONTRACT_LOWPOLY.md`) and made playable by `pipeline/explainer/lowpoly_plan.py`, checked, rendered and given its poster by `pipeline/explainer/lowpoly.py`, `make_video.py --style lowpoly|flat`. Lighter than the flat style it replaces: 4 Meta AI prompts a video instead of 13 to 15, make job 3.5 to 4 minutes instead of 6 to 7. A low-poly picture that fails is made flat in the same run; `FACT_STYLE = flat` is the way back. Tested with real runs 51984329863, 51987336727, 51988621764 (low-poly) and 51985087054 (flat) ([Fact video](https://gwua-dashboard.vercel.app/yt/docs/fact#two-styles))
- [x] Stickman fact reel drawn by the stick-figure engine (27 Dec 2026): the canvas engine of the `/stick-figure` skill of [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills) (MIT) in `.github/skills/stick-figure`, with our kit, example, checker (`pipeline/stick/generate_figure_reel.py`: the shots are run in headless Chrome and what they draw is measured), renderer, cover and sound. Our voice and our opening stay; the voice's word times drive the captions. The Remotion kit stays wired as the way back: workflow input `engine: classic`, or repository variable `STICKMAN_ENGINE = classic` for the scheduled runs (docs: Stickman fact reel > Two engines)
- [x] Dashboard moved out of this repo (24 Dec 2026): it lives in the GWUA repo's `dashboard/`, one site for both projects (https://gwua-dashboard.vercel.app, docs under `/yt/docs`). Gone here: `dashboard/`, the deploy task of **Maintain**, `.vercelignore`, the dashboard step of `setup.ps1` / `setup.sh`, the Vercel token in the secrets watch. The old Vercel project `ai-yt-channel-dashboard` and the repo secret `VERCEL_TOKEN` are deleted. The stickman reel is started by its own GitHub schedule, as the other four generators are; the new site's `/api/trigger` backs them up (`CRON_SECRET` set there on 25 Dec 2026; the first call with it succeeded)

- [x] **IG_USER3 - daily fact challenge, `@daily.facts.challenge` (`stickman`)**: the stickman reel's Instagram page. `IG_USER3_ID`, `IG_USER3_TOKEN`, `IG_USER3_FOR=stickman`, `IG_USER3_NAME=daily fact challenge` set on 23 Dec (the page was already recorded in `DASHBOARD_ACCOUNTS`), which lifts the reel's pause: the dashboard's trigger starts it from 24 Dec, due 8:00 am and 10:00 am IST. The `schedule:` block of `generate-stickman-reel.yml` is still commented out. The token was typed into a chat once: generate a new one on the Meta app and replace `IG_USER3_TOKEN` (docs: Stickman fact reel > Schedule and guard)
- [x] **IG_USER4 - DailyWizs, `@tellingsomefact` (`fact`)**: the only place the Meta AI fact video posts (fandom topics: Ben 10, Pokemon, MCU). `IG_USER4_ID`, `IG_USER4_TOKEN`, `IG_USER4_FOR=fact`, `IG_USER4_NAME=DailyWizs` set on 20 Dec and recorded in `DASHBOARD_ACCOUNTS`. The token was typed into a chat once: generate a new one on the Meta app and replace `IG_USER4_TOKEN` (docs: Fact video > Its own Instagram page)
- [x] **YT_USER4 - VedaVibe (`mythology`)**: the Meta AI mythology video's own YouTube channel (`@VedaVibe-x1t`). Personal-mode client, token, `YT_USER4_FOR=mythology`, `YT_USER4_NAME=VedaVibe` set on 20 Dec and recorded in `DASHBOARD_ACCOUNTS` (docs: Mythology video > Its own YouTube channel)
- [x] `VERCEL_TOKEN` repo secret added; Deploy dashboard run 3 deployed `185a176` by itself (Vercel Git integration already disconnected, so the workflow is the only deploy path)
- [x] Docs moved into the dashboard: `dashboard/content/docs/*.md` rendered at `/docs` (public, no sign-in), section rail, GitHub-compatible anchors; every README is now a title, one line and a link. The Mermaid account map was dropped in favour of the Board
- [x] External trigger switched on: `CRON_SECRET` set on Vercel, schedule `daily-videos` active, first run started by it on 23 Nov 9:19 am (NotebookLM run 11)
- [x] Dashboard moved into `dashboard/` on `main` (one branch for everything); deployed by the Deploy dashboard workflow (Vercel CLI, Root Directory `dashboard`, root `.vercelignore`) instead of Vercel's Git integration, which reacted to every bot push; the separate `dashboard` branch is gone (old copies in local `dashboard-branch-backup` and `dashboard-full-backup` branches)
- [x] Dashboard deployed on Vercel (env vars in Production)
- [x] Dashboard: read-only board of workflows -> accounts with today's posts and upload results, runs page, secrets page with a section sidebar, password login, `/api/trigger` for Vercel's scheduler
- [x] README: Mermaid diagram of workflow group -> `YT_USERn` / `IG_USERn`
- [x] README / account guide: full secrets and variables reference, schedules, routing, costs, known limits (`ca1888d`)
- [x] Fresh `main` history (single root commit, same tree); old history in local `main-backup` + `E:\Projects\AI-YT-Channel-old-history.bundle`
- [x] Folk-art story video pipeline (kit, engine, contract, generator, render, workflow)
- [x] NotebookLM short: precheck, captions, YouTube / Instagram upload, docs
- [x] Multi-account upload with `_FOR` groups and `_NAME` labels
- [x] Robustness: retry cron slots, upload retries, failure issue (`6f85b81`)
- [x] Stickman fact reel: kit, stick rig, fact shape, workflow (2/day, group `stickman`), docs (`f431e12`)
- [x] Upload workflow: platform dropdown fix, group / account naming explained (`440061d`)
- [x] Story video default voice `en-GB-RyanNeural` (`fd28acd`)
