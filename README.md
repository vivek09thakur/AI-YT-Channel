# AI YouTube Channel

GitHub Actions that make and post short videos by themselves: two NotebookLM fandom fact Shorts a day on the fact channel (a "why / how" question about Pokemon, Ben 10 or the MCU every time since 30 Dec 2026; science until then), two folk-art story Shorts a day on the story channel (stories that are not on the channel yet, 55 to 60 seconds, opening on a question), uploaded to YouTube and Instagram, and a Meta AI mythology Reel a day that goes to the story channel's Instagram account and to a YouTube channel of its own (group `mythology`), and a Meta AI fandom fact Reel a day for an Instagram page of its own (group `fact`). Every other day a Maintain workflow reads the YouTube analytics and writes notes the next videos are planned with. A dashboard watches it all and draws how every secret, workflow, output and channel connect; it lives in the GWUA repo (https://gwua-dashboard.vercel.app), not here.

Docs: https://gwua-dashboard.vercel.app/yt/docs

Local setup from scratch: `.\setup.ps1` (Windows) or `./setup.sh` (macOS / Linux); add `-Secrets secrets.env` / `--secrets secrets.env` to push a `NAME=value` file to the repo's Actions secrets with the gh CLI.