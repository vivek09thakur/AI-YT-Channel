import rms from './rms.json';
export const RMS: number[] = rms as number[];
export const TOTAL = 34.18;

export type Cap = { s: number; e: number; t: string; who?: string };
export const CAPS: Cap[] = [
  { s: 0.60, e: 3.77, t: 'Have you ever {wondered} how heavy\nthe fluffy white shapes floating' },
  { s: 3.77, e: 4.84, t: 'in the sky {really} are?' },
  { s: 5.74, e: 8.44, t: 'Do you know how much a giant\n{cumulus} cloud weighs?' },
  { s: 9.34, e: 12.09, t: 'A {cumulus} cloud weighs one million\npounds!' },
  { s: 12.99, e: 15.66, t: 'That is equal to the weight of\nabout one hundred {elephants}' },
  { s: 15.66, e: 16.49, t: '{combined} together.' },
  { s: 17.39, e: 20.88, t: 'It sounds impossible since they\nfloat {effortlessly} high above our' },
  { s: 20.88, e: 21.20, t: '{heads}.' },
  { s: 22.10, e: 25.74, t: 'All that massive weight is simply\nspread out across {millions} of tiny' },
  { s: 25.74, e: 26.54, t: 'water {droplets}.' },
  { s: 27.44, e: 30.90, t: 'If you like knowing facts like\nthis, {subscribe} and follow for' },
  { s: 30.90, e: 31.18, t: 'more.' },
];
export const SPEAK: Record<string, [number, number][]> = {
  host: [[0.5, 5.0], [5.6, 8.6], [9.2, 12.3], [27.3, 31.3]],
};

export const SCENE_TAGS: { s: number; e: number; tag: string }[] = [
  { s: 0.0, e: 5.74, tag: 'Ever wondered?' },
  { s: 5.74, e: 9.34, tag: 'Do you know?' },
  { s: 9.34, e: 12.99, tag: '1 Million Lbs!' },
  { s: 12.99, e: 17.39, tag: '100 Elephants' },
  { s: 17.39, e: 22.10, tag: 'How do they float?' },
  { s: 22.10, e: 27.44, tag: 'Water droplets' },
  { s: 27.44, e: 34.18, tag: 'Follow' },
];

export const SFX: [string, number, number][] = [
  ['whoosh', 0.1, 0.4], ['pop', 0.6, 0.35], ['pop', 1.6, 0.3], ['pop', 2.8, 0.3],
  ['pop', 5.9, 0.3], ['boing', 6.8, 0.35],
  ['tada', 9.38, 0.6], ['stamp', 9.5, 0.55],
  ['pop', 13.2, 0.3], ['ding', 15.8, 0.4],
  ['whoosh', 17.6, 0.3], ['pop', 22.4, 0.3],
  ['stamp', 24.8, 0.5],
  ['pop', 27.6, 0.3], ['ding', 30.0, 0.4],
];
