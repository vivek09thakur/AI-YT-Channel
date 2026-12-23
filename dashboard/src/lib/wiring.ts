// The wiring of the project as a graph: which secret or variable is read by which workflow, what each workflow writes to
// the videos branch, what reads that back (the guard, the topic pickers, the Maintain workflow, this dashboard) and where
// the videos end up. Hand-kept; the secret -> workflow pairs come from `secrets.NAME` / `vars.NAME` in the workflow
// files (one line per family: YT_USERn_* stands for YT_USER1_*, YT_USER2_* ...). The Wiring page overlays live data
// from GitHub (which secrets exist, which accounts are configured) on top of it.

export type WiringGroup = "nlm" | "story" | "stickman" | "mythology" | "fact";

export type InputDef = {
  id: string;
  /** Secret or variable name; `n` marks a numbered family. */
  name: string;
  type: "secret" | "variable";
  cluster: string;
  what: string;
  /** Where to get it. */
  link?: string;
  /** At least one input of this `oneOf` set is needed by the workflows that read it. */
  oneOf?: string;
  optional?: boolean;
  /** Dashboard environment on Vercel, not a repo secret: the live overlay cannot see it. */
  env?: boolean;
};

export type WorkflowKind = "generate" | "upload" | "action" | "check" | "maintain" | "deploy" | "service";

export type WorkflowNodeDef = {
  id: string;
  name: string;
  file: string;
  kind: WorkflowKind;
  group?: WiringGroup;
  when: string;
  what: string;
};

export type OutputDef = {
  id: string;
  name: string;
  place: "videos branch" | "artifact" | "issue" | "vercel";
  /** The stream of videos the file belongs to, when it belongs to one: it takes that stream's hue on the map. */
  stream?: WiringGroup;
  what: string;
};

export type EdgeKind = "reads" | "writes" | "calls" | "starts" | "posts" | "feedback" | "measures";

export type WiringEdge = { from: string; to: string; kind: EdgeKind; note?: string };

/** What the live overlay knows about an input: present, missing, or something it cannot tell (optional, Vercel env). */
export type Presence = { state: "set" | "missing" | "unknown"; short: string; label: string };

/** Card for secrets and variables that exist on GitHub but no workflow reads; built from live data, not from INPUTS. */
export const OTHER_CLUSTER = "Not used by any workflow";

export const CLUSTERS = [
  "LLM keys",
  "NotebookLM",
  "Meta AI session",
  "Voice",
  "Actions budget",
  "YouTube",
  "Instagram",
  "Vercel",
  "Dashboard env (Vercel)",
] as const;

export const INPUTS: InputDef[] = [
  { id: "GEMINI_API_KEY", name: "GEMINI_API_KEY", type: "secret", cluster: "LLM keys", what: "Google AI Studio, free tier", link: "https://aistudio.google.com/apikey", oneOf: "llm" },
  { id: "MISTRAL_API_KEY", name: "MISTRAL_API_KEY", type: "secret", cluster: "LLM keys", what: "Mistral", link: "https://console.mistral.ai/api-keys", oneOf: "llm" },
  { id: "CEREBRAS_API_KEY", name: "CEREBRAS_API_KEY", type: "secret", cluster: "LLM keys", what: "Cerebras, free tier", link: "https://cloud.cerebras.ai", oneOf: "llm" },
  { id: "META_AI_API", name: "META_AI_API", type: "secret", cluster: "LLM keys", what: "Meta Model API, paid", link: "https://dev.meta.ai", oneOf: "llm" },
  { id: "OPENROUTER_API_KEY", name: "OPENROUTER_API_KEY", type: "secret", cluster: "LLM keys", what: "OpenRouter, free default model", link: "https://openrouter.ai/settings/keys", oneOf: "llm" },
  { id: "OPENAI_API_KEY", name: "OPENAI_API_KEY", type: "secret", cluster: "LLM keys", what: "OpenAI, needs credits", link: "https://platform.openai.com/api-keys", oneOf: "llm" },
  { id: "ANTHROPIC_API_KEY", name: "ANTHROPIC_API_KEY", type: "secret", cluster: "LLM keys", what: "Anthropic, needs credits", link: "https://console.anthropic.com", oneOf: "llm" },

  { id: "NOTEBOOKLM_MASTER_TOKEN_JSON", name: "NOTEBOOKLM_MASTER_TOKEN_JSON", type: "secret", cluster: "NotebookLM", what: "master_token.json of a throwaway Google account, as one line" },

  { id: "META_AI_DATR", name: "META_AI_DATR", type: "secret", cluster: "Meta AI session", what: "datr cookie of a logged-in meta.ai tab", link: "https://www.meta.ai" },
  { id: "META_AI_ECTO_1_SESS", name: "META_AI_ECTO_1_SESS", type: "secret", cluster: "Meta AI session", what: "ecto_1_sess cookie of the same tab" },
  { id: "META_AI_ABRA_SESS", name: "META_AI_ABRA_SESS", type: "secret", cluster: "Meta AI session", what: "abra_sess cookie, when the tab has one", optional: true },

  { id: "AZURE_SPEECH_KEY", name: "AZURE_SPEECH_KEY", type: "secret", cluster: "Voice", what: "Azure Speech key; without it narration uses free edge-tts", optional: true },
  { id: "AZURE_SPEECH_REGION", name: "AZURE_SPEECH_REGION", type: "variable", cluster: "Voice", what: "Region of that Speech resource", optional: true },

  { id: "BILLING_TOKEN", name: "BILLING_TOKEN", type: "secret", cluster: "Actions budget", what: "Fine-grained token with Plan: read; the precheck stops a run that would not fit the month", link: "https://github.com/settings/personal-access-tokens", optional: true },
  { id: "ACTIONS_INCLUDED_MINUTES", name: "ACTIONS_INCLUDED_MINUTES", type: "variable", cluster: "Actions budget", what: "Included private-repo minutes, default 2000", optional: true },
  { id: "ACTIONS_ALLOW_OVERAGE", name: "ACTIONS_ALLOW_OVERAGE", type: "variable", cluster: "Actions budget", what: "1 = keep running on paid minutes", optional: true },

  { id: "YT_CLIENT_ID", name: "YT_CLIENT_ID", type: "secret", cluster: "YouTube", what: "Google OAuth client (Desktop app), shared by every channel" },
  { id: "YT_CLIENT_SECRET", name: "YT_CLIENT_SECRET", type: "secret", cluster: "YouTube", what: "Secret of that client" },
  { id: "YT_USERn_REFRESH_TOKEN", name: "YT_USERn_REFRESH_TOKEN", type: "secret", cluster: "YouTube", what: "One per channel, minted on your PC with yt_get_refresh_token.py (upload + analytics scopes)" },
  { id: "YT_USERn_FOR", name: "YT_USERn_FOR", type: "secret", cluster: "YouTube", what: "Which group posts there: nlm, story, stickman, mythology (the Meta AI mythology video's own channel) or a comma list; unset = every group but mythology, which a channel must name", optional: true },
  { id: "YT_USERn_NAME", name: "YT_USERn_NAME", type: "secret", cluster: "YouTube", what: "Channel name for the job summary and the report", optional: true },
  { id: "YT_USERn_PRIVACY", name: "YT_USERn_PRIVACY", type: "secret", cluster: "YouTube", what: "public, unlisted or private for that channel", optional: true },
  { id: "YT_USERn_CLIENT", name: "YT_USERn_CLIENT_ID / _SECRET", type: "secret", cluster: "YouTube", what: "Own OAuth client for channel n instead of the shared one", optional: true },
  { id: "YT_ACCOUNTS_JSON", name: "YT_ACCOUNTS_JSON", type: "secret", cluster: "YouTube", what: "JSON channel list instead of numbered secrets", optional: true },

  { id: "IG_USERn_ID", name: "IG_USERn_ID", type: "secret", cluster: "Instagram", what: "Id of the professional account" },
  { id: "IG_USERn_TOKEN", name: "IG_USERn_TOKEN", type: "secret", cluster: "Instagram", what: "Long-lived token with instagram_business_content_publish" },
  { id: "IG_USERn_FOR", name: "IG_USERn_FOR", type: "secret", cluster: "Instagram", what: "Which group posts there: nlm, story, stickman, fact (the page of the Meta AI fact video, which posts nowhere else) or a comma list; unset = every group but fact, which a page must name", optional: true },
  { id: "IG_USERn_NAME", name: "IG_USERn_NAME", type: "secret", cluster: "Instagram", what: "Page name for the job summary", optional: true },
  { id: "IG_GRAPH_HOST", name: "IG_GRAPH_HOST", type: "variable", cluster: "Instagram", what: "graph.facebook.com (default) or graph.instagram.com", optional: true },
  { id: "IG_ACCOUNTS_JSON", name: "IG_ACCOUNTS_JSON", type: "secret", cluster: "Instagram", what: "JSON account list instead of numbered secrets", optional: true },
  { id: "SECRETS_WRITE_TOKEN", name: "SECRETS_WRITE_TOKEN", type: "secret", cluster: "Instagram", what: "Fine-grained GitHub token, this repo only, Secrets: read and write; the extend job of the Maintain workflow (task secrets) stores a new Instagram token with it. Without it the Instagram tokens must be renewed by hand every 60 days", link: "https://github.com/settings/personal-access-tokens", optional: true },
  { id: "META_APP", name: "META_APP_ID + META_APP_SECRET", type: "secret", cluster: "Instagram", what: "The Meta app's App ID and App secret (App settings > Basic). With them debug_token answers for every token of the app: exact expiry dates in the ledger and the brief, and a Page token that Meta dates (a short-lived login was pasted) is refused before the swap", optional: true },

  { id: "VERCEL_TOKEN", name: "VERCEL_TOKEN", type: "secret", cluster: "Vercel", what: "Vercel account token; the deploy task of the Maintain workflow uploads dashboard/ with it", link: "https://vercel.com/account/tokens" },

  { id: "env:GITHUB_TOKEN", name: "GITHUB_TOKEN", type: "variable", cluster: "Dashboard env (Vercel)", what: "Fine-grained token: Actions read and write, Secrets / Variables / Contents / Issues read", env: true },
  { id: "env:GITHUB_REPO", name: "GITHUB_REPO", type: "variable", cluster: "Dashboard env (Vercel)", what: "owner/name of this repo", env: true },
  { id: "env:AUTH_SECRET", name: "AUTH_SECRET", type: "variable", cluster: "Dashboard env (Vercel)", what: "Signs the login cookie", env: true },
  { id: "env:GOOGLE_CLIENT", name: "GOOGLE_CLIENT_ID + GOOGLE_CLIENT_SECRET", type: "variable", cluster: "Dashboard env (Vercel)", what: "The Google OAuth client the sign-in page sends people to", env: true, link: "https://console.cloud.google.com/apis/credentials" },
  { id: "env:GOOGLE_USERS", name: "GOOGLE_USERS", type: "variable", cluster: "Dashboard env (Vercel)", what: "Who can sign in: the Google addresses, separated by commas", env: true },
  { id: "env:CRON_SECRET", name: "CRON_SECRET", type: "variable", cluster: "Dashboard env (Vercel)", what: "What Vercel's scheduler sends to /api/trigger every 15 min", env: true },
  { id: "DASHBOARD_ACCOUNTS", name: "DASHBOARD_ACCOUNTS", type: "variable", cluster: "Dashboard env (Vercel)", what: "Repo variable: account names and groups for the Board", optional: true },
];

export const WORKFLOW_NODES: WorkflowNodeDef[] = [
  { id: "wf:nlm", name: "Generate - NotebookLM fact short", file: "generate-notebooklm-short.yml", kind: "generate", group: "nlm", when: "Due 7 am and 9 am IST (slot tuning may move one), retried every 30 min until posted", what: "NotebookLM video overview on a topic an LLM picks, a science short and a Pokemon / Ben 10 / MCU one in turns; NotebookLM's own 9:16 short format" },
  { id: "wf:story", name: "Generate - Story video (folk art)", file: "generate-story-video.yml", kind: "generate", group: "story", when: "Due 7:30 am and 9:30 am IST (slot tuning may move one), retried every 30 min until posted", what: "35-45 s folk-art Short: a story not yet on the channel, narration, animation, captions" },
  { id: "wf:fact", name: "Generate - Fact video (Meta AI)", file: "generate-fact-video.yml", kind: "generate", group: "fact", when: "Due 6:30 am IST, retried every 30 min until posted; makes nothing while no Instagram page is tagged fact", what: "45-60 s flat-vector explainer planned by Meta AI through a temporary endpoint on the runner; a fandom fact every time (Ben 10, Pokemon, MCU). Uploaded to the Instagram page tagged fact and nowhere else (not to the fact channel since 20 Dec)" },
  { id: "wf:mythology", name: "Generate - Mythology video (Meta AI)", file: "generate-mythology-video.yml", kind: "generate", group: "story", when: "Due 8:30 am IST, retried every 30 min until posted", what: "45-60 s animated mythology Reel: Meta AI plans and paints, ffmpeg animates the cutouts. Uploaded to the Instagram accounts of group story and to the YouTube channels tagged mythology (VedaVibe); not to the story channel on YouTube since 20 Dec" },
  { id: "wf:stickman", name: "Generate - Stickman fact reel", file: "generate-stickman-reel.yml", kind: "generate", group: "stickman", when: "Due 8 am and 10 am IST, started by the dashboard's trigger and retried until posted; makes nothing while no account is tagged stickman", what: "35 s stick-figure fact reel" },
  { id: "wf:upload", name: "Upload - YouTube / Instagram", file: "upload-video.yml", kind: "upload", when: "Called by every generator, or by hand for a re-post", what: "Posts one video to every account whose *_FOR allows the group" },
  { id: "wf:reupload", name: "Maintain - reupload (low-view Shorts)", file: "maintain.yml", kind: "maintain", when: "Every hour from 12:02 to 6:02 pm IST: a channel acts at a random time of its own, after the day's own videos and never from 7 pm; or by hand (task = reupload; dry_run = only say what it would do)", what: "Gives a Short the feed never showed one more upload: a pipeline Short that is 1 to 3 days old and under 100 views is deleted from its YouTube channel and the same file is uploaded again. Each video once, at most 2 per channel and day; videos uploaded by hand are never touched" },
  { id: "wf:failure", name: "Report failure issue", file: ".github/actions/report-failure/action.yml", kind: "action", when: "Last step of every generator run", what: "One open pipeline-failure issue per workflow, a comment per failed run, closed by the next success" },
  { id: "wf:check", name: "Maintain - check (keys, minutes, Meta AI)", file: "maintain.yml", kind: "check", when: "By hand; task = check (both jobs), check-quotas or check-metaai", what: "Probes the LLM keys, the voice and the remaining Actions minutes; smoke-tests the Meta AI cookies on a runner" },
  { id: "wf:maintain", name: "Maintain - notes, slots, report, cleanup", file: "maintain.yml", kind: "maintain", when: "Notes 3:53 am IST every other day, slots 4:23 am IST daily, cleanup Mondays 2:00 am IST, or by hand (task = notes, report, slots or cleanup)", what: "Reads what the videos did and lets Meta AI write notes per channel for the generators; slots = moves a workflow's due time to the hour its channel's videos did best in and back when that did not work (notes/slots.json); report = the numbers only; cleanup = deletes media older than 14 days and rewrites the videos branch" },
  { id: "wf:deploy", name: "Maintain - deploy (dashboard)", file: "maintain.yml", kind: "deploy", when: "On a push to main that changes dashboard/, or by hand (task = deploy)", what: "Uploads dashboard/ to Vercel with the Vercel CLI" },
  { id: "wf:extend", name: "Maintain - secrets, extend job (Instagram tokens)", file: "maintain.yml", kind: "maintain", when: "6:05 am IST daily, first job of the secrets task; or by hand (task = secrets-extend; dry_run = report, write nothing)", what: "Keeps every Instagram token alive: a Facebook-login user token is swapped once for the connected Page's token (no expiry date), an Instagram-login token is refreshed with Meta (60 more days). A new token is probed, then written back into IG_USERn_TOKEN / IG_ACCESS_TOKEN / IG_ACCOUNTS_JSON with SECRETS_WRITE_TOKEN; keeps the status/instagram.json ledger of states and dates. Without SECRETS_WRITE_TOKEN it only probes and reports (warning Check-only) so the watch job still runs" },
  { id: "wf:watch", name: "Maintain - secrets, watch job (expiring logins)", file: "maintain.yml", kind: "check", when: "Right after the extend job in the same 6:05 am IST run, whatever that job ended with; or by hand (task = secrets-watch)", what: "Probes every login that can expire (Instagram, YouTube, Meta AI, NotebookLM, BILLING_TOKEN, SECRETS_WRITE_TOKEN, VERCEL_TOKEN) and publishes names, dates and renewal steps as status/secrets.json; the morning brief of Google-Workspace-Update-Automation reads it" },
  { id: "wf:dashboard", name: "Dashboard on Vercel", file: "dashboard/", kind: "service", when: "Always on; /api/trigger every 15 min from 6 am to 9 pm IST, acting inside each workflow's window after its due time", what: "This site: Board, Runs, Secrets, Wiring, Docs. Starts a guarded generator when GitHub's cron did not" },
];

export const OUTPUTS: OutputDef[] = [
  { id: "out:nlm", stream: "nlm", name: "nlm/ + nlm.json", place: "videos branch", what: "NotebookLM shorts and their index; the index drives the 2-a-day guard and the topic picker" },
  { id: "out:videos", stream: "story", name: "videos/ + videos.json", place: "videos branch", what: "Folk-art stories and their index; guard and story picker read it" },
  { id: "out:explainer", stream: "fact", name: "explainer/ + explainer.json", place: "videos branch", what: "Fact videos and their index; the index drives the 1-a-day guard and the topic picker" },
  { id: "out:mythology", stream: "mythology", name: "mythology/ + mythology.json", place: "videos branch", what: "Mythology videos and their index; the index drives the 1-a-day guard and the story picker" },
  { id: "out:stickman", stream: "stickman", name: "stickman/ + stickman.json", place: "videos branch", what: "Stickman reels and their index" },
  { id: "out:notes-story", stream: "story", name: "notes/story.md", place: "videos branch", what: "Audience notes for the channels of group story (folk-art story; the mythology video too while its own channel has no notes)" },
  { id: "out:notes-mythology", stream: "mythology", name: "notes/mythology.md + told-mythology.txt", place: "videos branch", what: "Audience notes and upload titles of the YouTube channels tagged mythology; written once such a channel exists (the notes from its third video two days old on)" },
  { id: "out:notes-nlm", stream: "nlm", name: "notes/nlm.md", place: "videos branch", what: "Audience notes for the channels of group nlm (the NotebookLM short; the fact video still reads them for hook and length)" },
  { id: "out:notes-stickman", stream: "stickman", name: "notes/stickman.md", place: "videos branch", what: "Audience notes for the channels of group stickman; written once a channel uploads with that group" },
  { id: "out:told-story", stream: "story", name: "notes/told-story.txt", place: "videos branch", what: "The title of every upload on the story channel, newest first. The indexes forget a folk-art story after two weeks and never held manual uploads; with this list a story that is on the channel is not told again. Written by every notes and slots run of Maintain (a told-<group>.txt per upload group)" },
  { id: "out:slots", name: "notes/slots.json", place: "videos branch", what: "The publishing slots in force: per workflow the configured and the active due times, watch or trial phase, and why. Written daily by Maintain (slots), read by every guard job and the dashboard trigger" },
  { id: "out:meter", name: "notes/meter.json", place: "videos branch", what: "The monetization meter: per YouTube channel the subscribers, public uploads and Shorts views of the last 90 days, long-form watch hours of the last 365 days, the 28-day pace and the distance to every Partner Program tier. Written by every notes and slots run of Maintain, shown on the dashboard's YouTube account tiles" },
  { id: "out:reuploads", name: "notes/reuploads.json", place: "videos branch", what: "The log of second uploads: per video the folder, the views of the first copy (deleted before the second went up) and the views of the second, followed for 8 days" },
  { id: "out:analytics", name: "analytics artifact", place: "artifact", what: "One JSON per channel: uploads with views, watch time, retention, traffic sources (30 days)" },
  { id: "out:issue", name: "pipeline-failure issue", place: "issue", what: "The open issue for a failing daily workflow" },
  { id: "out:site", name: "Vercel deployment", place: "vercel", what: "The production dashboard" },
  { id: "out:secrets-feed", name: "status/secrets.json", place: "videos branch", what: "Expiry feed: every login that can expire with state, date and renewal steps (never values); read by the 8 am brief" },
  { id: "out:ig-ledger", name: "status/instagram.json", place: "videos branch", what: "Ledger of the Instagram tokens: per account the state (permanent, extended, unchanged, unsupported, expired, not_written) and the exact expiry Meta answered with, or none for a Page token; names and dates only" },
];

const GENERATORS = ["wf:nlm", "wf:story", "wf:fact", "wf:mythology", "wf:stickman"];
const LLM_READERS = ["wf:nlm", "wf:story", "wf:stickman", "wf:check"];
const META_READERS = ["wf:fact", "wf:mythology", "wf:maintain", "wf:check"];
const YT_READERS = ["wf:upload", "wf:maintain"];
const LLM_KEYS = ["GEMINI_API_KEY", "MISTRAL_API_KEY", "CEREBRAS_API_KEY", "META_AI_API", "OPENROUTER_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"];

function fan(froms: string[], tos: string[], kind: EdgeKind, note?: string): WiringEdge[] {
  return froms.flatMap((from) => tos.map((to) => ({ from, to, kind, note })));
}

export const EDGES: WiringEdge[] = [
  ...fan(LLM_KEYS, LLM_READERS, "reads", "first usable key in order gemini, mistral, cerebras, meta, openrouter, openai, anthropic"),
  { from: "NOTEBOOKLM_MASTER_TOKEN_JSON", to: "wf:nlm", kind: "reads" },
  ...fan(["META_AI_DATR", "META_AI_ECTO_1_SESS", "META_AI_ABRA_SESS"], META_READERS, "reads"),
  ...fan(["AZURE_SPEECH_KEY", "AZURE_SPEECH_REGION"], ["wf:story", "wf:stickman", "wf:check"], "reads"),
  ...fan(["BILLING_TOKEN", "ACTIONS_INCLUDED_MINUTES", "ACTIONS_ALLOW_OVERAGE"], ["wf:story", "wf:stickman", "wf:check"], "reads"),
  ...fan(["YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_USERn_REFRESH_TOKEN", "YT_USERn_FOR", "YT_USERn_NAME", "YT_USERn_CLIENT", "YT_ACCOUNTS_JSON"], YT_READERS, "reads"),
  { from: "YT_USERn_PRIVACY", to: "wf:upload", kind: "reads" },
  ...fan(["IG_USERn_ID", "IG_USERn_TOKEN", "IG_USERn_FOR", "IG_USERn_NAME", "IG_GRAPH_HOST", "IG_ACCOUNTS_JSON"], ["wf:upload"], "reads"),
  // The generators pass the upload secrets through to the upload workflow and read *_FOR in their precheck to stop early when no account would take the video.
  ...fan(["YT_USERn_FOR", "IG_USERn_FOR"], GENERATORS, "reads", "precheck: stop before rendering when no account takes this group; the fact video's guard job makes nothing while no page is tagged fact"),
  { from: "VERCEL_TOKEN", to: "wf:deploy", kind: "reads" },
  ...fan(["YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_USERn_REFRESH_TOKEN", "YT_USERn_FOR", "YT_USERn_NAME", "YT_USERn_PRIVACY", "YT_USERn_CLIENT", "YT_ACCOUNTS_JSON"], ["wf:reupload"], "reads", "reads the channel's uploads, deletes a low-view Short and uploads it again"),
  ...fan(["IG_USERn_ID", "IG_USERn_TOKEN", "IG_USERn_NAME", "IG_ACCOUNTS_JSON", "YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_USERn_REFRESH_TOKEN", "YT_USERn_NAME", "YT_USERn_CLIENT", "YT_ACCOUNTS_JSON", "META_AI_DATR", "META_AI_ECTO_1_SESS", "NOTEBOOKLM_MASTER_TOKEN_JSON", "BILLING_TOKEN", "SECRETS_WRITE_TOKEN", "VERCEL_TOKEN"], ["wf:watch"], "reads", "probed for expiry; only names and dates leave the run"),
  { from: "wf:watch", to: "out:secrets-feed", kind: "writes" },
  ...fan(["IG_USERn_ID", "IG_USERn_TOKEN", "IG_USERn_NAME", "IG_ACCOUNTS_JSON"], ["wf:extend"], "reads", "identified and kept alive; a new token (the Page token, or Meta's refreshed one) is written back into IG_USERn_TOKEN / IG_ACCOUNTS_JSON"),
  { from: "SECRETS_WRITE_TOKEN", to: "wf:extend", kind: "reads", note: "gh secret set with it; without it the job only probes (check-only) and asks Meta for nothing" },
  ...fan(["META_APP"], ["wf:extend", "wf:watch"], "reads", "debug_token with the app token: exact dates, and no swap from a short-lived login"),
  { from: "wf:extend", to: "out:ig-ledger", kind: "writes" },
  { from: "out:ig-ledger", to: "wf:watch", kind: "feedback", note: "exact expiry per Instagram token instead of the 60-day estimate; same run, the extend job writes it first" },
  ...fan(["env:GITHUB_TOKEN", "env:GITHUB_REPO", "env:AUTH_SECRET", "env:GOOGLE_CLIENT", "env:GOOGLE_USERS", "env:CRON_SECRET", "DASHBOARD_ACCOUNTS"], ["wf:dashboard"], "reads"),

  ...fan(GENERATORS, ["wf:upload"], "calls", "after publishing"),
  ...fan(GENERATORS, ["wf:failure"], "calls", "last job, success or failure"),
  ...fan(["wf:dashboard"], ["wf:nlm", "wf:story", "wf:stickman"], "starts", "/api/trigger with auto=true when a due video is missing"),

  { from: "wf:nlm", to: "out:nlm", kind: "writes" },
  { from: "wf:story", to: "out:videos", kind: "writes" },
  { from: "wf:fact", to: "out:explainer", kind: "writes" },
  { from: "wf:mythology", to: "out:mythology", kind: "writes" },
  { from: "wf:stickman", to: "out:stickman", kind: "writes" },
  { from: "wf:maintain", to: "out:notes-story", kind: "writes" },
  { from: "wf:maintain", to: "out:notes-nlm", kind: "writes" },
  { from: "wf:maintain", to: "out:notes-stickman", kind: "writes" },
  { from: "wf:maintain", to: "out:notes-mythology", kind: "writes" },
  { from: "wf:maintain", to: "out:told-story", kind: "writes", note: "notes and slots tasks: the channel's upload titles" },
  { from: "wf:maintain", to: "out:analytics", kind: "writes", note: "notes and report tasks" },
  { from: "wf:maintain", to: "out:slots", kind: "writes", note: "slots task, daily" },
  { from: "wf:maintain", to: "out:meter", kind: "writes", note: "notes and slots tasks" },
  { from: "wf:failure", to: "out:issue", kind: "writes" },
  { from: "wf:reupload", to: "out:reuploads", kind: "writes" },
  { from: "wf:deploy", to: "out:site", kind: "writes" },
  { from: "wf:maintain", to: "out:videos", kind: "writes", note: "cleanup task: deletes story folders older than 7 days (only videos/ so far)" },

  { from: "out:nlm", to: "wf:nlm", kind: "feedback", note: "guard counts today; picker avoids earlier topics" },
  { from: "out:videos", to: "wf:story", kind: "feedback", note: "guard counts today; picker avoids earlier stories" },
  { from: "out:explainer", to: "wf:fact", kind: "feedback", note: "guard counts today; picker avoids earlier topics" },
  { from: "out:mythology", to: "wf:mythology", kind: "feedback", note: "guard counts today; picker avoids earlier stories" },
  { from: "out:stickman", to: "wf:stickman", kind: "feedback", note: "guard counts today; picker avoids earlier facts" },
  { from: "out:notes-story", to: "wf:story", kind: "feedback", note: "audience notes go into the story prompt" },
  { from: "out:notes-story", to: "wf:mythology", kind: "feedback", note: "audience notes go into the plan prompt, until notes/mythology.md exists" },
  { from: "out:notes-mythology", to: "wf:mythology", kind: "feedback", note: "its own channel's notes go into the plan prompt; nothing on the title list is told again" },
  ...fan(["out:told-story"], ["wf:story", "wf:mythology"], "feedback", "picker and dedupe steps: nothing on this list is told again"),
  { from: "out:notes-nlm", to: "wf:nlm", kind: "feedback", note: "audience notes go into the topic prompt" },
  { from: "out:notes-nlm", to: "wf:fact", kind: "feedback", note: "audience notes go into the topic and script prompts" },
  { from: "out:notes-stickman", to: "wf:stickman", kind: "feedback", note: "audience notes go into the fact pick" },
  ...fan(["out:nlm", "out:videos", "out:explainer", "out:mythology", "out:stickman"], ["wf:maintain"], "feedback", "matches uploads to the pipeline and genre that made them"),
  ...fan(["out:nlm", "out:videos", "out:explainer", "out:mythology", "out:stickman", "out:issue"], ["wf:dashboard"], "feedback", "what posted today, open failure issues"),
  { from: "out:notes-story", to: "wf:maintain", kind: "feedback", note: "previous notes, so the new ones build on them" },
  { from: "out:notes-nlm", to: "wf:maintain", kind: "feedback", note: "previous notes, so the new ones build on them" },
  { from: "out:notes-stickman", to: "wf:maintain", kind: "feedback", note: "previous notes, so the new ones build on them" },
  { from: "out:notes-mythology", to: "wf:maintain", kind: "feedback", note: "previous notes, so the new ones build on them" },
  ...fan(["out:slots"], GENERATORS, "feedback", "guard job: the due times in force today"),
  ...fan(["out:nlm", "out:videos", "out:mythology", "out:stickman"], ["wf:reupload"], "feedback", "the index says which videos a pipeline made; the folder holds the file that is uploaded again"),
  { from: "out:reuploads", to: "wf:reupload", kind: "feedback", note: "which videos already had their second upload, and which are still owed one" },
  { from: "out:slots", to: "wf:reupload", kind: "feedback", note: "the due times in force: it waits until the day's own videos are out" },
  { from: "out:slots", to: "wf:dashboard", kind: "feedback", note: "due times in force, for the trigger and the board" },
  { from: "out:slots", to: "wf:maintain", kind: "feedback", note: "the watch or trial state of every workflow" },
  { from: "out:meter", to: "wf:dashboard", kind: "feedback", note: "the meter on the YouTube account tiles" },
];

export const EDGE_WORDS: Record<EdgeKind, string> = {
  reads: "read by",
  writes: "writes",
  calls: "calls",
  starts: "starts",
  posts: "posts to",
  feedback: "read back by",
  measures: "measured by",
};

export const KIND_WORDS: Record<WorkflowKind, string> = {
  generate: "Generation workflow",
  upload: "Upload workflow",
  action: "Composite action, a job inside each generator",
  check: "Check, a task of the Maintain workflow",
  maintain: "Maintenance, a task of the Maintain workflow",
  deploy: "Deploy, a task of the Maintain workflow",
  service: "Service",
};

/** Expands `YT_USERn_X` to the concrete names that exist, so the live overlay can count them. */
export function familyMembers(def: InputDef, names: Iterable<string>): string[] {
  if (def.id === "YT_USERn_CLIENT") {
    const re = /^YT_USER\d+_CLIENT_(ID|SECRET)$/;
    return [...names].filter((n) => re.test(n));
  }
  if (!def.name.includes("USERn_")) return [...names].filter((n) => n === def.name);
  const re = new RegExp(`^${def.name.replace("USERn_", "USER\\d+_")}$`);
  return [...names].filter((n) => re.test(n));
}

/** Live state of one input given the secret and variable names GitHub lists; `anyLlm` says whether some LLM key exists. */
export function presenceOf(def: InputDef, secrets: Set<string>, variables: Set<string>, anyLlm: boolean): Presence {
  if (def.env) return { state: "unknown", short: "Vercel", label: "set on Vercel, not visible from here" };
  const names = def.type === "variable" ? variables : secrets;
  const members = familyMembers(def, names);
  if (def.name.includes("USERn")) {
    const count = def.id === "YT_USERn_CLIENT" ? new Set(members.map((m) => m.replace(/_CLIENT_(ID|SECRET)$/, ""))).size : members.length;
    if (count) return { state: "set", short: `${count} set`, label: `${count} account${count > 1 ? "s" : ""} have it` };
    return def.optional ? { state: "unknown", short: "none", label: "no account has it (optional)" } : { state: "missing", short: "none", label: "no account has it" };
  }
  if (members.length) return { state: "set", short: "set", label: def.type === "variable" ? "variable is set" : "secret is set" };
  if (def.oneOf === "llm") return anyLlm ? { state: "unknown", short: "not set", label: "not set; another LLM key is" } : { state: "missing", short: "missing", label: "no LLM key is set" };
  return def.optional ? { state: "unknown", short: "not set", label: "not set (optional)" } : { state: "missing", short: "missing", label: "missing" };
}

/** Counts for a page summary: how many repo inputs are set or missing (Vercel env ones cannot be seen). */
export function inputTally(secrets: Iterable<string>, variables: Iterable<string>): { set: number; missing: number; total: number } {
  const s = new Set(secrets);
  const v = new Set(variables);
  const anyLlm = INPUTS.some((i) => i.oneOf === "llm" && s.has(i.name));
  const repo = INPUTS.filter((i) => !i.env);
  const states = repo.map((i) => presenceOf(i, s, v, anyLlm).state);
  return { set: states.filter((x) => x === "set").length, missing: states.filter((x) => x === "missing").length, total: repo.length };
}
