import type { AccountInfo } from "./state";

// The monetization meter: notes/meter.json on the videos branch, written by every YouTube query of the Maintain
// workflow (pipeline/yt_analytics.py --meter; the notes and slots tasks publish it, so it is at most a day old).
// Per YouTube channel the Partner Program numbers (subscribers, public uploads and Shorts views in the last 90 days,
// long-form watch hours in the last 365 days), the 28-day pace of each and the distance to every tier. The channel's
// `account` is the pipeline's matrix name (user1, user2, default), the same as AccountInfo.matrixName.

export const METER_FILE = "notes/meter.json";

export type MeterNumbers = {
  subscribers: number;
  uploads_90d: number;
  shorts_views_90d: number;
  watch_hours_365d: number | null;
  window_days: number;
  shorts_views_28d: number;
  watch_hours_28d: number | null;
  subs_28d: number | null;
  /** lifetime public counts stood in for the windows (Analytics API unavailable) */
  approx?: boolean;
  /** how the Shorts / long-form split was made: content types, or playback location when the API labelled no Shorts */
  method?: "content_type" | "playback_location";
};

export type MeterGate = "subs" | "uploads" | "shorts_views" | "watch_hours";

export type MeterTier = {
  id: string;
  name: string;
  /** ISO date the tier's rule applies from, when it is not in force yet */
  from: string | null;
  subs: number;
  shorts_views: number;
  watch_hours: number;
  progress: Record<MeterGate, number>;
  /** subscribers AND uploads AND the better of Shorts views / watch hours, 0..1 */
  overall: number;
  met: boolean;
  needed_per_day: { shorts_views: number; watch_hours: number };
  /** null = never at the current pace (or the pace is unknown) */
  eta_days: { subs: number | null; shorts_views: number | null; watch_hours: number | null };
};

export type MeterChannel = {
  account: string;
  label: string;
  channel: string;
  channel_id: string;
  groups: string[];
  numbers: MeterNumbers;
  pace: { subs: number | null; shorts_views: number; watch_hours: number | null };
  tiers: MeterTier[];
  /** id of the first tier not met, null when every tier is */
  next: string | null;
  headline: string;
};

export type MeterFile = { generated?: string; uploads_90d?: number; channels?: MeterChannel[] };

export function parseMeter(text: string | null): MeterFile | null {
  if (!text) return null;
  try {
    const data = JSON.parse(text);
    return data && typeof data === "object" && Array.isArray(data.channels) ? (data as MeterFile) : null;
  } catch {
    return null;
  }
}

/** The meter of a YouTube account, matched on the pipeline's account name. */
export function meterFor(file: MeterFile | null, acc: Pick<AccountInfo, "platform" | "matrixName">): MeterChannel | null {
  if (!file || acc.platform !== "youtube") return null;
  return file.channels?.find((c) => c.account === acc.matrixName && Array.isArray(c.tiers) && c.tiers.length > 0) ?? null;
}

/** The tier the channel is working toward: the first not met, else the last. */
export function nextTier(m: MeterChannel): MeterTier {
  return m.tiers.find((t) => t.id === m.next) ?? m.tiers.find((t) => !t.met) ?? m.tiers[m.tiers.length - 1];
}

export function pct(share: number) {
  return `${Math.round(Math.min(1, Math.max(0, share)) * 100)} %`;
}

/** 1,234 -> 1.2k, 3,000,000 -> 3M */
export function compact(n: number | null | undefined) {
  if (n === null || n === undefined) return "-";
  for (const [unit, div] of [["M", 1_000_000], ["k", 1_000]] as const) {
    if (Math.abs(n) >= div) {
      const v = n / div;
      return `${v < 10 ? v.toFixed(1).replace(/\.0$/, "") : Math.round(v)}${unit}`;
    }
  }
  return n.toLocaleString("en-IN");
}

/** "about 3 weeks", "about 2 years", or null when there is no date */
export function fmtDays(days: number | null) {
  if (days === null) return null;
  if (days <= 0) return "reached";
  if (days < 14) return `about ${days} day${days === 1 ? "" : "s"}`;
  if (days < 90) return `about ${Math.round(days / 7)} weeks`;
  if (days < 730) return `about ${Math.round(days / 30)} months`;
  return `about ${(days / 365).toFixed(1).replace(/\.0$/, "")} years`;
}
