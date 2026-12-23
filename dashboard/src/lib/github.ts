import "server-only";
import { Agent, fetch as fetchWith } from "undici";
import { env } from "./env";
import { METER_FILE, parseMeter, type MeterFile } from "./meter";
import { notesFile, parseNotes, type NotesFile } from "./notes";
import { RETRY_FILE, SLOTS_FILE, type RetryNote, type SlotsFile } from "./slots";

const API = "https://api.github.com";

export class GitHubError extends Error {
  constructor(public status: number, message: string, public path: string) {
    super(message);
  }
}

type Init = { method?: string; body?: string; headers?: Record<string, string>; raw?: boolean; allow404?: boolean };

// Shared on globalThis: in development each route gets its own copy of this module, and the pool and the cache
// below are only useful when every route uses the same ones.
const g = globalThis as typeof globalThis & { __ghAgent?: Agent; __ghReads?: Map<string, Entry> };

// A page fires its GitHub reads together, and with Node's default pool each one opens its own TLS connection and
// the pool drops idle connections after 4 s, so every page load paid a dozen handshakes. api.github.com speaks
// HTTP/2: a few connections carry all the reads at once and stay open across the one-minute refresh.
const agent = (g.__ghAgent ??= new Agent({
  allowH2: true,
  connections: 4,
  pipelining: 10,
  keepAliveTimeout: 60_000,
  keepAliveMaxTimeout: 120_000,
}));

// Every page is assembled from GitHub reads, and the Board alone makes about thirty of them. Reads are kept in memory
// for a short while and handed out at once; a stale entry is still served while a fresh copy is fetched in the
// background, so a page never waits on GitHub twice for the same thing. A write through `gh` drops the whole cache.
const FRESH_MS = 15_000;
const STALE_MS = 120_000;
type Entry = { at: number; value: unknown; refresh?: Promise<unknown> };
const reads = (g.__ghReads ??= new Map<string, Entry>());

function cached<T>(key: string, load: () => Promise<T>): Promise<T> {
  const now = Date.now();
  const hit = reads.get(key);
  if (hit && now - hit.at < FRESH_MS) return Promise.resolve(hit.value as T);
  if (hit?.refresh) return now - hit.at < STALE_MS ? Promise.resolve(hit.value as T) : (hit.refresh as Promise<T>);
  const refresh = load().then(
    (value) => {
      reads.set(key, { at: Date.now(), value });
      return value;
    },
    (e) => {
      if (hit) reads.set(key, { at: hit.at, value: hit.value });
      else reads.delete(key);
      throw e;
    },
  );
  if (hit && now - hit.at < STALE_MS) {
    reads.set(key, { ...hit, refresh });
    refresh.catch(() => {});
    return Promise.resolve(hit.value as T);
  }
  reads.set(key, { at: hit?.at ?? 0, value: hit?.value, refresh });
  return refresh;
}

/** Forgets every cached read, so the next page shows what a write just changed. */
export function forgetReads() {
  reads.clear();
}

async function gh<T>(path: string, init: Init = {}): Promise<T> {
  const method = (init.method ?? "GET").toUpperCase();
  if (method !== "GET") {
    try {
      return await request<T>(path, init);
    } finally {
      forgetReads();
    }
  }
  return cached(`${init.raw ? "raw:" : ""}${path}`, () => request<T>(path, init));
}

async function request<T>(path: string, init: Init = {}): Promise<T> {
  const { raw, allow404, method, body, headers } = init;
  const res = await fetchWith(`${API}/repos/${env.repo()}${path}`, {
    method,
    body,
    dispatcher: agent,
    headers: {
      Authorization: `Bearer ${env.token()}`,
      Accept: raw ? "application/vnd.github.raw+json" : "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "ai-yt-channel-dashboard",
      ...(body ? { "Content-Type": "application/json" } : {}),
      ...(headers ?? {}),
    },
  });
  if (res.status === 404 && allow404) return null as T;
  if (!res.ok) {
    let msg = res.statusText;
    try {
      const j = (await res.json()) as { message?: string };
      if (j.message) msg = j.message;
    } catch {
    }
    throw new GitHubError(res.status, `${res.status} ${msg}`, path);
  }
  if (res.status === 204) return undefined as T;
  if (raw) return (await res.text()) as T;
  return (await res.json()) as T;
}

async function paged<T>(path: string, key: string): Promise<T[]> {
  const out: T[] = [];
  for (let page = 1; page < 20; page++) {
    const sep = path.includes("?") ? "&" : "?";
    const data = await gh<Record<string, T[]>>(`${path}${sep}per_page=100&page=${page}`);
    const items = data[key] ?? [];
    out.push(...items);
    if (items.length < 100) break;
  }
  return out;
}

export type SecretMeta = { name: string; created_at: string; updated_at: string };

export const listSecrets = () => paged<SecretMeta>("/actions/secrets", "secrets");

export type VariableMeta = { name: string; value: string; created_at: string; updated_at: string };

export const listVariables = () => paged<VariableMeta>("/actions/variables", "variables");

export type IndexEntry = {
  dir: string;
  slug: string;
  run: number | string;
  run_url: string;
  title: string;
  topic?: string;
  date: string;
  duration?: number;
  genre?: string;
  format?: string;
};

export async function readIndex(file: string): Promise<IndexEntry[]> {
  const text = await gh<string | null>(`/contents/${file}?ref=${env.videosBranch()}`, { raw: true, allow404: true });
  if (!text) return [];
  try {
    const data = JSON.parse(text);
    return Array.isArray(data) ? data.filter((e) => e && typeof e === "object") : [];
  } catch {
    return [];
  }
}

export function videoUrl(dir: string, file: string) {
  return `https://github.com/${env.repo()}/raw/${env.videosBranch()}/${dir}/${file}`;
}

/** notes/slots.json on the videos branch (the Maintain workflow's slot tuning), or null when absent or unreadable. */
export async function readSlots(): Promise<SlotsFile | null> {
  const text = await gh<string | null>(`/contents/${SLOTS_FILE}?ref=${env.videosBranch()}`, { raw: true, allow404: true });
  if (!text) return null;
  try {
    const data = JSON.parse(text);
    return data && typeof data === "object" && !Array.isArray(data) && typeof data.workflows === "object" ? (data as SlotsFile) : null;
  } catch {
    return null;
  }
}

/** notes/retry.json on the videos branch (when a stopped workflow is worth starting again), or null when absent or unreadable. */
export async function readRetry(): Promise<RetryNote | null> {
  const text = await gh<string | null>(`/contents/${RETRY_FILE}?ref=${env.videosBranch()}`, { raw: true, allow404: true });
  if (!text) return null;
  try {
    const data = JSON.parse(text);
    return data && typeof data === "object" && !Array.isArray(data) ? (data as RetryNote) : null;
  } catch {
    return null;
  }
}

/** notes/meter.json on the videos branch (the Maintain workflow's monetization meter), or null when absent or unreadable. */
export async function readMeter(): Promise<MeterFile | null> {
  return parseMeter(await gh<string | null>(`/contents/${METER_FILE}?ref=${env.videosBranch()}`, { raw: true, allow404: true }));
}

/** notes/<group>.json on the videos branch (what the Maintain workflow learned from a channel's analytics), or null when absent or unreadable. */
export async function readNotes(group: string): Promise<NotesFile | null> {
  return parseNotes(await gh<string | null>(`/contents/${notesFile(group)}?ref=${env.videosBranch()}`, { raw: true, allow404: true }));
}

export type Run = {
  id: number;
  run_number: number;
  name: string;
  event: string;
  status: "queued" | "in_progress" | "completed" | string;
  conclusion: "success" | "failure" | "cancelled" | "skipped" | "timed_out" | null;
  created_at: string;
  updated_at: string;
  html_url: string;
};

export async function listRuns(workflowFile: string, perPage = 12): Promise<Run[]> {
  const data = await gh<{ workflow_runs: Run[] }>(`/actions/workflows/${workflowFile}/runs?per_page=${perPage}&exclude_pull_requests=true`);
  return data.workflow_runs;
}

/** Starts a workflow_dispatch run on the workflows branch. Needs a token with Actions: read and write. */
export async function dispatchWorkflow(workflowFile: string, inputs: Record<string, string> = {}): Promise<void> {
  await gh<void>(`/actions/workflows/${workflowFile}/dispatches`, {
    method: "POST",
    body: JSON.stringify({ ref: env.workflowsBranch(), inputs }),
  });
}

export type WorkflowMeta = { id: number; name: string; path: string; state: "active" | "disabled_inactivity" | "disabled_manually" | string };

export const getWorkflow = (workflowFile: string) => gh<WorkflowMeta>(`/actions/workflows/${workflowFile}`);

/** Turns a workflow back on after GitHub switched it off (60 days without a commit). Needs Actions: read and write. */
export async function enableWorkflow(workflowFile: string): Promise<void> {
  await gh<void>(`/actions/workflows/${workflowFile}/enable`, { method: "PUT" });
}

export type Job = { id: number; name: string; status: string; conclusion: string | null; html_url: string; completed_at: string | null };

export async function listJobs(runId: number): Promise<Job[]> {
  const data = await gh<{ jobs: Job[] }>(`/actions/runs/${runId}/jobs?per_page=100`);
  return data.jobs;
}

export type Issue = { number: number; title: string; html_url: string; created_at: string };

export async function openFailureIssues(): Promise<Issue[]> {
  const data = await gh<Issue[]>("/issues?state=open&labels=pipeline-failure&per_page=20");
  return data;
}

export function actionsUrl(workflowFile: string) {
  return `https://github.com/${env.repo()}/actions/workflows/${workflowFile}`;
}

export function allActionsUrl() {
  return `https://github.com/${env.repo()}/actions`;
}

export function secretsSettingsUrl() {
  return `https://github.com/${env.repo()}/settings/secrets/actions`;
}
