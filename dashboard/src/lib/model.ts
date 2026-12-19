
/** Upload group: the value of an account's `*_FOR` secret. Several workflows can post through the same group. */
export type Group = "nlm" | "story" | "stickman";
export type WorkflowId = "nlm" | "story" | "stickman" | "fact" | "mythology";
export type Platform = "youtube" | "instagram";

export type WorkflowDef = {
  id: WorkflowId;
  /** Which accounts receive its videos (`*_FOR`). The fact video shares `nlm` with the NotebookLM short, the mythology video `story` with the folk-art story. */
  group: Group;
  /** The workflow's name in Actions (issue titles from the report-failure action carry it in brackets). */
  name: string;
  /** The name without its "Generate - " prefix: the tile title on the Board and the section title on Runs. */
  title: string;
  lane: string;
  subtitle: string;
  file: string;
  index: string;
  /** Configured IST due times (DUE_UTC of the workflow file). The ones in force today come from lib/slots.ts. */
  dueIST: string[];
  /** IST time after which no run is started, whatever is due (LAST_START_UTC of the workflow file, the guard's --not-after). Default: the end of the day in lib/slots.ts. */
  lastStartIST?: string;
  /** Minutes past the hour of its cron ticks (UTC hours 1 to 15, every 30 min); each workflow has its own so the pushes stay apart. */
  tickMinutes: number[];
  target: number;
  video: string;
  needs: string;
  /** Started by /api/trigger inside its windows (the workflow has a guard job and an `auto` input). False = GitHub's cron only. */
  trigger: boolean;
  /** Skipped by the schedule and the trigger while no configured upload account is tagged for this group; lifts itself
   * once one exists. Shown as paused on the dashboard and left out of the daily totals until then. Manual runs still work. */
  pausedUntilAccount?: boolean;
  /** Switched off by decision: the workflow file has no schedule and a daily target of 0, the trigger never starts it,
   * the dashboard shows it paused with this sentence and leaves it out of the daily totals. Manual runs still work. */
  paused?: string;
};

// Two videos a day per guarded workflow, due in the morning (7 to 8 am IST) and the afternoon (3 to 4 pm IST); the Meta
// AI fact video adds one at 11:30 am on the fact channel. The story's afternoon slot shares 3:00 pm with the NotebookLM
// short of the other channel (own concurrency groups, and every push to the videos branch retries). The story channel's
// third upload, the Meta AI mythology short at 12:30 pm, is paused
// since 19 Dec: three uploads a day did not hold the channel's Shorts-feed reach (about 1,000 views a Short from 11 to
// 16 Dec, 7 to 136 on 18 and 19 Dec). These are the configured times. Since 19 Dec the Maintain workflow's slot
// tuning (pipeline/tune_slots.py) may move a due time to the hour the channel's videos did best in and move it back when
// that did not work; lib/slots.ts reads its notes/slots.json and gives the trigger and the board the times in force. The
// crons of every workflow tick every 30 minutes from about 6:40 am to 9:20 pm IST on its own minutes, so any chosen hour
// is covered; the guard job lets a tick work only once the due time has passed.
export const WORKFLOWS: WorkflowDef[] = [
  {
    id: "nlm",
    group: "nlm",
    name: "Generate - NotebookLM fact short",
    title: "NotebookLM fact short",
    lane: "Fact",
    subtitle: "NotebookLM video overview",
    file: "generate-notebooklm-short.yml",
    index: "nlm.json",
    dueIST: ["07:00", "15:00"],
    tickMinutes: [7, 37],
    target: 2,
    video: "reel.mp4",
    needs: "NOTEBOOKLM_MASTER_TOKEN_JSON",
    trigger: true,
  },
  {
    id: "story",
    group: "story",
    name: "Generate - Story video (folk art)",
    title: "Story video (folk art)",
    lane: "Mythology",
    subtitle: "Folk-art narrated Short",
    file: "generate-story-video.yml",
    index: "videos.json",
    // From the channel's own uploads (20 Dec): the hour made no difference before 4:30 pm IST (15 of 15 Shorts with 300+
    // views in the week of 11 to 17 Dec) and nothing published after it was shown (0 of 7). A run needs 21 to 60 minutes
    // from the due time to the upload, so the afternoon story is due at 3:00 pm and no run starts after 4:00 pm.
    dueIST: ["07:30", "15:00"],
    lastStartIST: "16:00",
    tickMinutes: [17, 47],
    target: 2,
    video: "shorts.mp4",
    needs: "one LLM key",
    trigger: true,
  },
  {
    id: "fact",
    group: "nlm",
    name: "Generate - Fact video (Meta AI)",
    title: "Fact video (Meta AI)",
    lane: "Fact",
    subtitle: "Meta AI flat-vector explainer",
    file: "generate-fact-video.yml",
    index: "explainer.json",
    dueIST: ["11:30"],
    tickMinutes: [22, 52],
    target: 1,
    video: "final.mp4",
    needs: "Meta AI cookies",
    trigger: true,
  },
  {
    id: "mythology",
    group: "story",
    name: "Generate - Mythology video (Meta AI)",
    title: "Mythology video (Meta AI)",
    lane: "Mythology",
    subtitle: "Meta AI painted cutouts",
    file: "generate-mythology-video.yml",
    index: "mythology.json",
    dueIST: ["12:30"],
    tickMinutes: [22, 52],
    target: 1,
    video: "final.mp4",
    needs: "Meta AI cookies",
    trigger: true,
    // Its schedule is commented out and DAILY_TARGET is '0' in .github/workflows/generate-mythology-video.yml; to bring it
    // back, restore both there and remove this line.
    paused: "Paused since 19 Dec: the story channel posts the two folk-art Shorts only (these shorts had a median of 13 views and retold stories the folk-art workflow had just posted)",
  },
  {
    id: "stickman",
    group: "stickman",
    name: "Generate - Stickman fact reel",
    title: "Stickman fact reel",
    lane: "Explainer",
    subtitle: "Stick-figure fact reel",
    file: "generate-stickman-reel.yml",
    index: "stickman.json",
    dueIST: ["08:00", "16:00"],
    tickMinutes: [27, 57],
    target: 2,
    video: "reel.mp4",
    needs: "one LLM key",
    trigger: true,
    // No upload account for this group yet (YT_USER3 / IG_USER3), so every run cancelled itself. The pause lifts on its
    // own once one is configured; the cron in .github/workflows/generate-stickman-reel.yml still has to be uncommented.
    pausedUntilAccount: true,
  },
];

export const GROUPS: Group[] = [...new Set(WORKFLOWS.map((w) => w.group))];

export const PLATFORMS: Record<Platform, { label: string; short: string; prefix: string }> = {
  youtube: { label: "YouTube", short: "YT", prefix: "YT_USER" },
  instagram: { label: "Instagram", short: "IG", prefix: "IG_USER" },
};

export type FieldKind = "secret" | "text" | "group" | "privacy" | "name";
export type FieldDef = {
  suffix: string;
  label: string;
  kind: FieldKind;
  required?: boolean;
  sharedFallback?: string;
  help?: string;
};

export const ACCOUNT_FIELDS: Record<Platform, FieldDef[]> = {
  youtube: [
    { suffix: "NAME", label: "Channel name", kind: "name", help: "Shown here and in the upload job summary" },
    { suffix: "FOR", label: "Posts videos from", kind: "group" },
    {
      suffix: "REFRESH_TOKEN",
      label: "Refresh token",
      kind: "secret",
      required: true,
      help: "python pipeline/notebooklm/yt_get_refresh_token.py --client-id ID --client-secret SECRET, logged in as this channel",
    },
    { suffix: "CLIENT_ID", label: "OAuth client id", kind: "secret", sharedFallback: "YT_CLIENT_ID", help: "Leave empty to use the shared YT_CLIENT_ID" },
    { suffix: "CLIENT_SECRET", label: "OAuth client secret", kind: "secret", sharedFallback: "YT_CLIENT_SECRET", help: "Leave empty to use the shared YT_CLIENT_SECRET" },
    { suffix: "PRIVACY", label: "Upload privacy", kind: "privacy", help: "Empty = the workflow's yt_privacy input (public)" },
  ],
  instagram: [
    { suffix: "NAME", label: "Page name", kind: "name", help: "Shown here and in the upload job summary" },
    { suffix: "FOR", label: "Posts videos from", kind: "group" },
    { suffix: "ID", label: "Instagram account id", kind: "secret", required: true, help: "Numeric id of the professional account (guide section 2)" },
    { suffix: "TOKEN", label: "Access token", kind: "secret", required: true, help: "Long-lived token with instagram_business_content_publish" },
  ],
};

export const LEGACY: Record<Platform, { key: string; fields: FieldDef[] }> = {
  youtube: {
    key: "YT_DEFAULT",
    fields: [
      { suffix: "YT_FOR", label: "Posts videos from", kind: "group" },
      { suffix: "YT_REFRESH_TOKEN", label: "Refresh token", kind: "secret", required: true },
    ],
  },
  instagram: {
    key: "IG_DEFAULT",
    fields: [
      { suffix: "IG_FOR", label: "Posts videos from", kind: "group" },
      { suffix: "IG_USER_ID", label: "Instagram account id", kind: "secret", required: true },
      { suffix: "IG_ACCESS_TOKEN", label: "Access token", kind: "secret", required: true },
    ],
  },
};

export const SHARED_YT = ["YT_CLIENT_ID", "YT_CLIENT_SECRET"];

export type CatalogueItem = {
  name: string;
  type: "secret" | "variable";
  required: string;
  what: string;
  link?: string;
};

export const CATALOGUE: { section: string; items: CatalogueItem[] }[] = [
  {
    section: "Generation",
    items: [
      { name: "NOTEBOOKLM_MASTER_TOKEN_JSON", type: "secret", required: "Fact short", what: "NotebookLM login, one line" },
      { name: "META_AI_DATR", type: "secret", required: "fact + mythology video, Maintain notes", what: "meta.ai cookie datr (free, no tokens)", link: "https://www.meta.ai" },
      { name: "META_AI_ECTO_1_SESS", type: "secret", required: "fact + mythology video, Maintain notes", what: "meta.ai cookie ecto_1_sess" },
      { name: "META_AI_ABRA_SESS", type: "secret", required: "optional", what: "meta.ai cookie abra_sess, when present" },
      { name: "GEMINI_API_KEY", type: "secret", required: "one LLM key", what: "Google AI Studio, free", link: "https://aistudio.google.com/apikey" },
      { name: "MISTRAL_API_KEY", type: "secret", required: "one LLM key", what: "Mistral", link: "https://console.mistral.ai/api-keys" },
      { name: "CEREBRAS_API_KEY", type: "secret", required: "one LLM key", what: "Cerebras, free tier", link: "https://cloud.cerebras.ai" },
      { name: "META_AI_API", type: "secret", required: "one LLM key", what: "Meta Model API, paid", link: "https://dev.meta.ai" },
      { name: "OPENROUTER_API_KEY", type: "secret", required: "one LLM key", what: "OpenRouter, free default model", link: "https://openrouter.ai/settings/keys" },
      { name: "OPENAI_API_KEY", type: "secret", required: "one LLM key", what: "OpenAI, needs credits", link: "https://platform.openai.com/api-keys" },
      { name: "ANTHROPIC_API_KEY", type: "secret", required: "one LLM key", what: "Anthropic, needs credits", link: "https://console.anthropic.com" },
      { name: "AZURE_SPEECH_KEY", type: "secret", required: "optional", what: "Azure voice, else free edge-tts" },
      { name: "AZURE_SPEECH_REGION", type: "variable", required: "with Azure key", what: "Azure region, e.g. centralindia" },
      { name: "BILLING_TOKEN", type: "secret", required: "optional", what: "Stops a run when Actions minutes run out", link: "https://github.com/settings/personal-access-tokens" },
      { name: "ACTIONS_INCLUDED_MINUTES", type: "variable", required: "optional", what: "Monthly minutes, default 2000" },
      { name: "ACTIONS_ALLOW_OVERAGE", type: "variable", required: "optional", what: "1 = keep running on paid minutes" },
      { name: "SLOT_TUNING", type: "variable", required: "optional", what: "off = Maintain puts every workflow back on its configured due time daily and stops moving them (notes/slots.json)" },
    ],
  },
  {
    section: "Uploads",
    items: [
      { name: "YT_CLIENT_ID", type: "secret", required: "for YouTube", what: "Google OAuth client, shared by every channel" },
      { name: "YT_CLIENT_SECRET", type: "secret", required: "for YouTube", what: "Secret of that client" },
      { name: "IG_GRAPH_HOST", type: "variable", required: "optional", what: "graph.facebook.com or graph.instagram.com" },
      { name: "YT_ACCOUNTS_JSON", type: "secret", required: "alternative", what: "JSON channel list, not shown on the board" },
      { name: "IG_ACCOUNTS_JSON", type: "secret", required: "alternative", what: "JSON account list, not shown on the board" },
      { name: "SECRETS_WRITE_TOKEN", type: "secret", required: "Secrets - Renew and watch", what: "Fine-grained token, this repo, Secrets read and write: a new Instagram token (Page token or refreshed token) is written back with it", link: "https://github.com/settings/personal-access-tokens" },
      { name: "META_APP_ID", type: "secret", required: "optional", what: "The Meta app's App ID (App settings > Basic); with META_APP_SECRET, debug_token answers for every token of the app: exact expiry dates, and a short-lived login is refused before the Page-token swap" },
      { name: "META_APP_SECRET", type: "secret", required: "optional", what: "The Meta app's App secret (App settings > Basic), used only together with META_APP_ID for debug_token" },
    ],
  },
  {
    section: "Dashboard",
    items: [{ name: "VERCEL_TOKEN", type: "secret", required: "Deploy dashboard", what: "Vercel account token for the deploy workflow", link: "https://vercel.com/account/tokens" }],
  },
];

export const KNOWN_NAMES = new Set([
  ...CATALOGUE.flatMap((s) => s.items.map((i) => i.name)),
  ...Object.values(LEGACY).flatMap((l) => l.fields.map((f) => f.suffix)),
]);

export const ACCOUNT_KEY_RE = /^(YT_USER|IG_USER)(\d+)_([A-Z_]+)$/;

export function parseGroups(raw: string | undefined | null): Group[] {
  if (!raw) return [];
  const parts = raw
    .split(/[,\s]+/)
    .map((s) => s.trim().toLowerCase())
    .filter(Boolean);
  if (parts.includes("all")) return [];
  return parts.filter((p): p is Group => (GROUPS as string[]).includes(p));
}
