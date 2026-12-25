import rms from './rms.json';
export const RMS: number[] = rms as number[];
export const TOTAL = 36.75;

export type Cap = { s: number; e: number; t: string; who?: string };
export const CAPS: Cap[] = [
  { s: 0.60, e: 3.79, t: 'Have you ever {wondered} how many\ntime zones a single country can' },
  { s: 3.79, e: 4.04, t: '{span}?' },
  { s: 4.94, e: 7.88, t: 'Do you know which {country} has more\ntime zones than any other?' },
  { s: 8.78, e: 10.76, t: '{France} has twelve time zones!' },
  { s: 11.66, e: 15.22, t: 'Even though the {European} part of\nFrance fits inside just one time' },
  { s: 15.22, e: 18.24, t: 'zone, its overseas {territories}\nspread across the globe.' },
  { s: 19.14, e: 22.42, t: 'These {distant} islands and regions\nreach from the Pacific Ocean to' },
  { s: 22.42, e: 24.39, t: 'the {Caribbean} Sea and the Indian\nOcean.' },
  { s: 25.29, e: 29.11, t: 'This gives {France} more time zones\nthan Russia or the United States.' },
  { s: 30.01, e: 33.47, t: 'If you like knowing facts like\nthis, {subscribe} and follow for' },
  { s: 33.47, e: 33.75, t: 'more.' },
];
export const SPEAK: Record<string, [number, number][]> = {
  host: [[0.5, 4.2], [4.8, 8.0], [8.6, 11.0], [11.5, 18.5], [19.0, 24.5], [25.0, 29.3], [29.9, 34.0]],
};

export const SCENE_TAGS: { s: number; e: number; tag: string }[] = [
  { s: 0.0, e: 4.94, tag: 'Time zones?' },
  { s: 4.94, e: 8.78, tag: 'Which country?' },
  { s: 8.78, e: 11.66, tag: 'France!' },
  { s: 11.66, e: 19.14, tag: 'Territories' },
  { s: 19.14, e: 25.29, tag: 'Oceans' },
  { s: 25.29, e: 30.01, tag: 'Comparison' },
  { s: 30.01, e: 36.75, tag: 'Follow' },
];

export const SFX: [string, number, number][] = [
  ['whoosh', 0.1, 0.4], ['pop', 0.6, 0.35], ['pop', 2.0, 0.3],
  ['pop', 5.0, 0.3], ['boing', 6.2, 0.35],
  ['tada', 8.8, 0.6], ['stamp', 9.0, 0.55],
  ['whoosh', 11.8, 0.3], ['pop', 15.0, 0.3],
  ['pop', 19.3, 0.3], ['ding', 22.0, 0.4],
  ['stamp', 25.5, 0.5], ['pop', 27.0, 0.3],
  ['pop', 30.2, 0.3], ['ding', 32.5, 0.4],
];
