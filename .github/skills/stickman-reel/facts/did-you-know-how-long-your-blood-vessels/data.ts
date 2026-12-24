import rms from './rms.json';
export const RMS: number[] = rms as number[];
export const TOTAL = 35.06;

export type Cap = { s: number; e: number; t: string; who?: string };
export const CAPS: Cap[] = [
  { s: 0.60, e: 3.64, t: 'Did you know how long your body\'s\nblood {vessels} would stretch if' },
  { s: 3.64, e: 4.40, t: '{laid} end to end?' },
  { s: 5.30, e: 7.66, t: 'They would wrap {around} the Earth\nfour times!' },
  { s: 8.56, e: 12.49, t: 'An adult human body {contains}\nroughly one hundred thousand miles' },
  { s: 12.49, e: 15.48, t: 'of {microscopic} capillaries,\narteries, and veins.' },
  { s: 16.38, e: 19.79, t: 'These tiny tubes deliver oxygen\nand {nutrients} to trillions of' },
  { s: 19.79, e: 21.63, t: '{living} cells every single second.' },
  { s: 22.53, e: 25.53, t: 'If you pulled them all out in a\n{straight} line, they could circle' },
  { s: 25.53, e: 27.41, t: 'the globe {multiple} times at the\nequator.' },
  { s: 28.31, e: 31.78, t: 'If you like knowing facts like\nthis, {subscribe} and follow for' },
  { s: 31.78, e: 32.06, t: 'more.' },
];
export const SPEAK: Record<string, [number, number][]> = {
  host: [[0.5, 4.5], [5.2, 7.8], [8.4, 15.6], [16.2, 21.8], [22.4, 27.6], [28.2, 32.2]],
};
export const SCENE_TAGS: { s: number; e: number; tag: string }[] = [
  { s: 0.0, e: 5.30, tag: 'Did you know?' },
  { s: 5.30, e: 8.56, tag: 'Around the Earth!' },
  { s: 8.56, e: 16.38, tag: '100,000 miles' },
  { s: 16.38, e: 22.53, tag: 'Oxygen & nutrients' },
  { s: 22.53, e: 28.31, tag: 'Straight line' },
  { s: 28.31, e: 35.06, tag: 'Follow' },
];
export const SFX: [string, number, number][] = [
  ['whoosh', 0.1, 0.4], ['pop', 0.6, 0.35], ['pop', 1.5, 0.3], ['boing', 3.2, 0.35],
  ['tada', 5.35, 0.6], ['stamp', 5.6, 0.55],
  ['whoosh', 8.7, 0.3], ['pop', 12.2, 0.3], ['ding', 15.0, 0.4],
  ['pop', 16.5, 0.3], ['boing', 19.3, 0.4],
  ['stamp', 23.0, 0.6], ['pop', 25.6, 0.3],
  ['pop', 28.5, 0.3], ['pop', 29.2, 0.3], ['pop', 30.0, 0.3], ['ding', 31.0, 0.4],
];
