// What the Maintain workflow learned from a channel's analytics: notes/<group>.json on the videos branch, written by
// pipeline/learn_feedback.py for the script writers. The Insights page draws the numbers; the words stay as written.

/** One slice of a channel's videos (a length, a kind, a genre): how many, the median views and the best one. */
export type NoteBucket = { name: string; n: number; median: number; best: number };
export type NoteVideo = { title: string; views: number; seconds: number };

export type NotesFile = {
  group: string;
  /** the day the notes were written */
  date: string;
  channel: string;
  videos: number;
  summary: string;
  nextTopics: string[];
  length: NoteBucket[];
  kind: NoteBucket[];
  genre: NoteBucket[];
  top: NoteVideo[];
};

export const notesFile = (group: string) => `notes/${group}.json`;

const text = (v: unknown) => (typeof v === "string" ? v : "");
const count = (v: unknown) => (typeof v === "number" && Number.isFinite(v) ? v : 0);

function buckets(v: unknown): NoteBucket[] {
  if (!v || typeof v !== "object" || Array.isArray(v)) return [];
  return Object.entries(v as Record<string, Record<string, unknown> | null>)
    .filter(([, b]) => b && typeof b === "object" && count(b.n) > 0)
    .map(([name, b]) => ({ name, n: count(b!.n), median: count(b!.median_views), best: Math.max(count(b!.best), count(b!.median_views)) }));
}

export function parseNotes(raw: string | null): NotesFile | null {
  if (!raw) return null;
  try {
    const data = JSON.parse(raw) as Record<string, unknown>;
    if (!data || typeof data !== "object" || Array.isArray(data)) return null;
    const digest = (data.digest && typeof data.digest === "object" ? data.digest : {}) as Record<string, unknown>;
    return {
      group: text(data.group),
      date: text(data.date),
      channel: Array.isArray(data.channels) ? text(data.channels[0]) : "",
      videos: count(data.videos),
      summary: text(data.summary),
      nextTopics: Array.isArray(data.next_topics) ? data.next_topics.map(text).filter(Boolean) : [],
      length: buckets(digest.length),
      kind: buckets(digest.pipeline),
      genre: buckets(digest.genre),
      top: Array.isArray(data.top)
        ? (data.top as Record<string, unknown>[]).filter((v) => v && typeof v === "object" && text(v.title)).map((v) => ({ title: text(v.title), views: count(v.views), seconds: count(v.seconds) }))
        : [],
    };
  } catch {
    return null;
  }
}
