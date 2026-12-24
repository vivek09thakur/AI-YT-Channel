import rms from './rms.json';
export const RMS: number[] = rms as number[];
export const TOTAL = 33.55;

export type Cap = { s: number; e: number; t: string; who?: string };
export const CAPS: Cap[] = [
  { s: 0.60, e: 3.73, t: 'Did you know which planet spins\n{backwards} compared to most of its' },
  { s: 3.73, e: 4.21, t: '{neighbors}?' },
  { s: 5.11, e: 6.17, t: 'It is {Venus}!' },
  { s: 7.07, e: 10.62, t: 'While {almost} every planet in our\nsolar system spins from west to' },
  { s: 10.62, e: 13.56, t: 'east, Venus slowly rotates in the\nopposite {direction}.' },
  { s: 14.46, e: 18.35, t: 'Because of this {backward} spin, the\nSun actually rises in the west and' },
  { s: 18.35, e: 19.81, t: 'sets in the east on {Venus}.' },
  { s: 20.71, e: 24.63, t: 'It also {rotates} so slowly that a\nsingle day on Venus lasts longer' },
  { s: 24.63, e: 25.90, t: 'than its {entire} year.' },
  { s: 26.80, e: 30.27, t: 'If you like knowing facts like\nthis, {subscribe} and follow for' },
  { s: 30.27, e: 30.55, t: 'more.' },
];
export const SPEAK: Record<string, [number, number][]> = {
  host: [[0.5, 4.3], [5.0, 6.3], [6.9, 13.7], [14.3, 20.0], [20.5, 26.1], [26.6, 30.7]],
};

export const SCENE_TAGS: { s: number; e: number; tag: string }[] = [
  { s: 0.0, e: 5.11, tag: 'Did you know?' },
  { s: 5.11, e: 7.07, tag: 'Venus!' },
  { s: 7.07, e: 14.46, tag: 'Backward spin' },
  { s: 14.46, e: 20.71, tag: 'Sun rise & set' },
  { s: 20.71, e: 26.80, tag: 'Day vs year' },
  { s: 26.80, e: 33.55, tag: 'Follow' },
];

export const SFX: [string, number, number][] = [
  ['whoosh', 0.1, 0.4], ['pop', 0.6, 0.35], ['pop', 1.5, 0.3], ['boing', 3.0, 0.35],
  ['tada', 5.15, 0.6], ['stamp', 5.4, 0.55],
  ['whoosh', 7.2, 0.3], ['pop', 10.2, 0.3],
  ['pop', 14.8, 0.3], ['ding', 17.5, 0.4],
  ['pop', 21.0, 0.3], ['boing', 23.5, 0.4],
  ['pop', 27.0, 0.3], ['pop', 27.8, 0.3], ['pop', 28.5, 0.3], ['ding', 29.5, 0.4],
];
