import rms from './rms.json';
export const RMS: number[] = rms as number[];
export const TOTAL = 37.15;

export type Cap = { s: number; e: number; t: string; who?: string };
export const CAPS: Cap[] = [
  { s: 0.60, e: 3.57, t: 'Have you ever {wondered} whether\nevery planet spins the same way?' },
  { s: 4.47, e: 6.51, t: 'Do you know which one\nspins {backwards}?' },
  { s: 7.41, e: 8.34, t: "It's {Venus}!" },
  { s: 9.24, e: 12.78, t: 'On Venus, the Sun rises in the\n{west} and sets in the {east}.' },
  { s: 13.68, e: 17.38, t: 'One day on Venus lasts\n{243} Earth days.' },
  { s: 18.28, e: 19.97, t: 'That is longer than its\nwhole {year}!' },
  { s: 20.87, e: 24.76, t: 'Scientists think a giant {collision}\nlong ago flipped it upside down.' },
  { s: 25.66, e: 29.50, t: 'Its thick clouds trap so much heat\nthat Venus is {hotter} than Mercury.' },
  { s: 30.40, e: 32.20, t: 'If you like knowing\n{facts} like this,' },
  { s: 32.20, e: 34.15, t: '{subscribe} and {follow}\nfor more.' },
];
export const SPEAK: Record<string, [number, number][]> = {
  host: [[0.5, 3.8], [4.3, 6.7], [7.3, 8.5], [9.1, 13.0], [13.6, 17.6], [18.2, 20.2], [20.8, 25.0], [25.6, 29.7], [30.3, 34.4]],
};

export const SCENE_TAGS: { s: number; e: number; tag: string }[] = [
  { s: 0.0, e: 4.47, tag: 'Ever wondered?' },
  { s: 4.47, e: 7.41, tag: 'Do you know?' },
  { s: 7.41, e: 9.24, tag: 'Venus!' },
  { s: 9.24, e: 13.68, tag: 'Backwards spin' },
  { s: 13.68, e: 18.28, tag: 'One day' },
  { s: 18.28, e: 20.87, tag: 'Day vs year' },
  { s: 20.87, e: 25.66, tag: 'Why?' },
  { s: 25.66, e: 30.4, tag: 'Hot!' },
  { s: 30.4, e: 37.15, tag: 'Follow' },
];

export const SFX: [string, number, number][] = [
  ['whoosh', 0.1, 0.4], ['pop', 0.6, 0.35], ['pop', 1.4, 0.3], ['pop', 2.0, 0.3], ['pop', 2.6, 0.3],
  ['pop', 4.6, 0.3], ['boing', 5.6, 0.35],
  ['tada', 7.45, 0.6], ['stamp', 7.6, 0.55],
  ['whoosh', 9.4, 0.3], ['pop', 13.9, 0.3], ['ding', 17.2, 0.4],
  ['pop', 18.5, 0.3], ['boing', 19.0, 0.4],
  ['stamp', 22.4, 0.6],
  ['pop', 25.9, 0.3], ['stamp', 28.6, 0.5],
  ['pop', 30.6, 0.3], ['pop', 31.3, 0.3], ['ding', 33.0, 0.4],
];
