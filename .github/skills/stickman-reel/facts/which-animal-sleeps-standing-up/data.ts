import rms from './rms.json';
export const RMS: number[] = rms as number[];
export const TOTAL = 33.98;

export type Cap = { s: number; e: number; t: string; who?: string };
export const CAPS: Cap[] = [
  { s: 0.60, e: 3.39, t: 'Can you guess how large {animals}\nmanage to get any rest?' },
  { s: 4.29, e: 7.17, t: 'Do you know which animal can\n{actually} sleep while standing on' },
  { s: 7.17, e: 7.59, t: 'its {feet}?' },
  { s: 8.49, e: 9.53, t: 'It is the {horse}!' },
  { s: 10.43, e: 13.46, t: 'They have a special system of\ntendons and {ligaments} in their' },
  { s: 13.46, e: 15.02, t: 'legs called the stay {apparatus}.' },
  { s: 15.92, e: 19.27, t: 'This clever {biological} locking\nmechanism lets them rest without' },
  { s: 19.27, e: 20.70, t: '{collapsing} from exhaustion.' },
  { s: 21.60, e: 25.25, t: 'They do still lie down for deep\nsleep {occasionally}, but only for' },
  { s: 25.25, e: 26.33, t: 'very short {periods}.' },
  { s: 27.23, e: 30.70, t: 'If you like knowing facts like\nthis, {subscribe} and follow for' },
  { s: 30.70, e: 30.98, t: 'more.' },
];
export const SPEAK: Record<string, [number, number][]> = {
  host: [[0.5, 3.6], [4.1, 7.8], [8.4, 9.7], [10.3, 15.2], [15.8, 20.9], [21.5, 26.5], [27.1, 31.2]],
};

export const SCENE_TAGS: { s: number; e: number; tag: string }[] = [
  { s: 0.0, e: 4.29, tag: 'Animal sleep' },
  { s: 4.29, e: 8.49, tag: 'Standing up?' },
  { s: 8.49, e: 10.43, tag: 'The horse!' },
  { s: 10.43, e: 15.92, tag: 'Stay apparatus' },
  { s: 15.92, e: 21.60, tag: 'Locked legs' },
  { s: 21.60, e: 27.23, tag: 'Deep sleep' },
  { s: 27.23, e: 33.98, tag: 'Follow' },
];

export const SFX: [string, number, number][] = [
  ['whoosh', 0.1, 0.4], ['pop', 0.6, 0.35], ['pop', 1.5, 0.3], ['pop', 2.5, 0.3],
  ['pop', 4.5, 0.3], ['boing', 5.8, 0.35],
  ['tada', 8.5, 0.6], ['stamp', 8.6, 0.55],
  ['whoosh', 10.5, 0.3], ['pop', 12.0, 0.3], ['ding', 14.8, 0.4],
  ['pop', 16.2, 0.3], ['stamp', 19.5, 0.5],
  ['pop', 21.8, 0.3], ['boing', 25.0, 0.4],
  ['pop', 27.5, 0.3], ['ding', 29.8, 0.4],
];
