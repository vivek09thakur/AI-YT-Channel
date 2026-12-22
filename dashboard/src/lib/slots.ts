import type { WorkflowDef } from "./model";

// The publishing times in force today. Every generate workflow has its configured due times (DUE_UTC in the workflow
// file, `dueIST` in model.ts) and cron ticks every 30 minutes from about 6:40 am to 9:20 pm IST. The slots task of the
// Maintain workflow (pipeline/tune_slots.py, daily 4:23 am IST) may move a due time to the hour the channel's videos
// did best in: it writes notes/slots.json on the videos branch, the guard job of the workflow reads it (--slots) and
// so does this module, for the trigger and the board. The file counts while it is under 4 days old; without it (or
// with SLOT_TUNING=off, which makes the tuner write the configured times) the configured due times apply.

export const SLOTS_FILE = "notes/slots.json";
export const SLOTS_MAX_AGE_H = 96;
/** The trigger keeps retrying this long after a due time (the guard job's --window, published_today.py); the next due
 *  time or the end of the day cuts it short. 2.5 hours: a video that still fails by then is skipped, not posted hours away from its slot. */
export const WINDOW_MIN = 150;
export const DAY_END_IST = "21:00";
/** The generate crons tick in these UTC hours (6:30 am to 9:29 pm IST), at each workflow's `tickMinutes`. */
const TICK_UTC_HOURS: [number, number] = [1, 15];

export type SlotState = {
  configured?: unknown;
  active?: unknown;
  phase?: string;
  since?: string;
  summary?: string;
};
export type SlotsFile = { generated?: string; date?: string; workflows?: Record<string, SlotState> };

export type Times = {
  /** IST due times in force today, sorted */
  due: string[];
  /** IST due times of the workflow file */
  configured: string[];
  /** cron ticks inside the windows (GitHub's backup schedule) */
  slots: string[];
  /** [from, to) ranges the trigger may start a run in, one per due time */
  windows: [string, string][];
  /** the due times differ from the configured ones: a slot-tuning trial, or a move that worked */
  tuned: boolean;
  /** the tuner's one-line decision for this workflow, when the file has one */
  note: string | null;
};

const toMin = (t: string) => Number(t.slice(0, 2)) * 60 + Number(t.slice(3, 5));
const toClock = (m: number) => `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;

export function utcToIst(hhmm: string) {
  return toClock((toMin(hhmm) + 330) % 1440);
}

export function slotsFresh(file: SlotsFile | null, now: Date): boolean {
  const t = file?.generated ? Date.parse(file.generated) : NaN;
  return Number.isFinite(t) && now.getTime() - t <= SLOTS_MAX_AGE_H * 3_600_000;
}

/** The tuned IST due times, or null when the file is missing, stale or has nothing usable for this workflow. */
function activeIst(def: WorkflowDef, file: SlotsFile | null, now: Date): string[] | null {
  if (!slotsFresh(file, now)) return null;
  const state = file?.workflows?.[def.id];
  const active = state?.active;
  if (!Array.isArray(active) || active.length !== def.dueIST.length) return null;
  if (!active.every((t) => typeof t === "string" && /^\d{2}:\d{2}$/.test(t))) return null;
  // written for other configured due times (DUE_UTC changed since): the configured ones apply until the tuner starts over
  const was = state?.configured;
  if (Array.isArray(was) && was.map((t) => utcToIst(String(t))).sort().join() !== [...def.dueIST].sort().join()) return null;
  return active.map(utcToIst).sort();
}

export function windowsFor(due: string[]): [string, string][] {
  return due.map((d, i) => {
    const next = i + 1 < due.length ? toMin(due[i + 1]) : Infinity;
    const end = Math.max(toMin(d), Math.min(toMin(d) + WINDOW_MIN, next, toMin(DAY_END_IST)));
    return [d, toClock(end)];
  });
}

export const RETRY_FILE = "notes/retry.json";
export type RetryNote = Record<string, { seen?: string; after?: string; why?: string } | undefined>;

/** The [from, to) range in IST that notes/retry.json opens once more today for one workflow, or null. The note says
 *  when what stopped the earlier tries has ended (pipeline/retry_note.py: NotebookLM's five-hour allowance coming back
 *  after the window had closed); the guard job reads the same note (published_today.py --retry). */
export function reopened(note: RetryNote | null, id: string, now: Date): [string, string] | null {
  const entry = note?.[id];
  const seen = entry?.seen ? Date.parse(entry.seen) : NaN;
  const after = entry?.after ? Date.parse(entry.after) : NaN;
  if (!Number.isFinite(seen) || !Number.isFinite(after)) return null;
  const utcDay = (t: number) => new Date(t).toISOString().slice(0, 10);
  if (utcDay(seen) !== utcDay(now.getTime()) || utcDay(after) !== utcDay(now.getTime())) return null;
  const from = toMin(utcToIst(new Date(after).toISOString().slice(11, 16)));
  const to = Math.min(from + WINDOW_MIN, toMin(DAY_END_IST));
  return to > from ? [toClock(from), toClock(to)] : null;
}

export function ticksIst(tickMinutes: number[]): string[] {
  const out: string[] = [];
  for (let h = TICK_UTC_HOURS[0]; h <= TICK_UTC_HOURS[1]; h++) for (const m of tickMinutes) out.push(utcToIst(toClock(h * 60 + m)));
  return out.sort();
}

export function effectiveTimes(def: WorkflowDef, file: SlotsFile | null, now: Date = new Date()): Times {
  const active = activeIst(def, file, now);
  const due = active ?? def.dueIST;
  const windows = windowsFor(due);
  const inside = (t: string) => windows.some(([a, b]) => t >= a && t < b);
  const summary = file?.workflows?.[def.id]?.summary;
  return {
    due,
    configured: def.dueIST,
    slots: ticksIst(def.tickMinutes).filter(inside),
    windows,
    tuned: active !== null && active.join() !== def.dueIST.join(),
    note: active !== null && typeof summary === "string" ? summary : null,
  };
}
