# AI YouTube Channel

GitHub Actions that make and post short videos by themselves: two NotebookLM fact Shorts a day on the fact channel, two folk-art story Shorts a day on the story channel (stories that are not on the channel yet, 35 to 45 seconds, the hook in the first two seconds), uploaded to YouTube and Instagram, and a Meta AI mythology Reel a day that goes to the story channel's Instagram account and to a YouTube channel of its own (group `mythology`), and a Meta AI fandom fact Reel a day for an Instagram page of its own (group `fact`; paused until that page is set up). Every other day a Maintain workflow reads the YouTube analytics and writes notes the next videos are planned with. A small dashboard watches it all and draws how every secret, workflow, output and channel connect.

Docs: https://ai-yt-channel-dashboard.vercel.app/docs

Local setup from scratch: `.\setup.ps1` (Windows) or `./setup.sh` (macOS / Linux); add `-Secrets secrets.env` / `--secrets secrets.env` to push a `NAME=value` file to the repo's Actions secrets with the gh CLI.