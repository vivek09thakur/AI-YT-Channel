import rms from './rms.json';
export const RMS: number[] = rms as number[];
export const TOTAL = 33.67;

export type Cap = { s: number; e: number; t: string; who?: string };
export const CAPS: Cap[] = [
  { s: 0.60, e: 3.90, t: 'Did you know horses possess a\nspecial built-in body {mechanism}?' },
  { s: 4.80, e: 7.92, t: 'Have you ever {wondered} how they\nmanage to rest without falling over?' },
  { s: 8.82, e: 11.64, t: 'It is all thanks to their\namazing {stay} apparatus!' },
  { s: 12.54, e: 16.56, t: 'This clever system of tendons and\nligaments {locks} their leg joints.' },
  { s: 17.46, e: 22.10, t: 'Because of this natural lock, they\nnap safely while remaining {upright}.' },
  { s: 23.00, e: 26.03, t: 'They only lie down on the ground\nwhen they need deep {REM} sleep.' },
  { s: 26.93, e: 30.67, t: '{subscribe} and {follow}\nfor more facts like this.' },
];
export const SPEAK: Record<string, [number, number][]> = {
  host: [[0.5, 4.1], [4.7, 8.1], [8.7, 11.9], [12.4, 16.8], [17.3, 22.3], [22.9, 26.3], [26.8, 30.8]],
};

export const SCENE_TAGS: { s: number; e: number; tag: string }[] = [
  { s: 0.0, e: 4.80, tag: 'Built-in mechanism' },
  { s: 4.80, e: 8.82, tag: 'Did you wonder?' },
  { s: 8.82, e: 12.54, tag: 'Stay apparatus' },
  { s: 12.54, e: 17.46, tag: 'Locked joints' },
  { s: 17.46, e: 23.00, tag: 'Upright nap' },
  { s: 23.00, e: 26.93, tag: 'REM sleep' },
  { s: 26.93, e: 33.67, tag: 'Follow' },
];

export const SFX: [string, number, number][] = [
  ['whoosh', 0.1, 0.4], ['pop', 0.6, 0.35], ['pop', 2.0, 0.3],
  ['pop', 4.9, 0.3], ['boing', 6.0, 0.35],
  ['tada', 8.9, 0.6], ['stamp', 9.1, 0.55],
  ['whoosh', 12.7, 0.3], ['pop', 14.2, 0.3], ['ding', 16.2, 0.4],
  ['pop', 17.6, 0.3], ['stamp', 20.5, 0.5],
  ['pop', 23.2, 0.3], ['whoosh', 24.1, 0.3],
  ['pop', 27.1, 0.3], ['pop', 28.0, 0.3], ['ding', 29.8, 0.4],
];
