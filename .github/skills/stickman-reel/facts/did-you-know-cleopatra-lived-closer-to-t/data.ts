import rms from './rms.json';
export const RMS: number[] = rms as number[];
export const TOTAL = 35.94;

export type Cap = { s: number; e: number; t: string; who?: string };
export const CAPS: Cap[] = [
  { s: 0.60, e: 3.34, t: 'Have you ever {wondered} about\nancient rulers and the massive' },
  { s: 3.34, e: 4.59, t: '{timelines} of human history?' },
  { s: 5.49, e: 8.82, t: 'Can you guess which modern era\nancient queen {Cleopatra} lived' },
  { s: 8.82, e: 9.37, t: '{closer} to?' },
  { s: 10.27, e: 13.09, t: 'She lived closer to the iPhone\nthan to the {pyramids}!' },
  { s: 13.99, e: 16.96, t: 'The great {pyramids} were built\naround twenty five hundred years' },
  { s: 16.96, e: 17.92, t: 'before she was {born}.' },
  { s: 18.82, e: 22.23, t: 'However, she lived just over two\n{thousand} years before the first' },
  { s: 22.23, e: 22.92, t: 'moon {landing}.' },
  { s: 23.82, e: 27.16, t: 'This means her reign sits firmly\nin the middle of {ancient} history' },
  { s: 27.16, e: 28.29, t: 'and modern {technology}.' },
  { s: 29.19, e: 32.66, t: 'If you like knowing facts like\nthis, {subscribe} and follow for' },
  { s: 32.66, e: 32.94, t: 'more.' },
];
export const SPEAK: Record<string, [number, number][]> = {
  host: [[0.5, 4.7], [5.4, 9.5], [10.2, 13.2], [13.9, 18.1], [18.8, 23.1], [23.8, 28.4], [29.1, 32.9]],
};

export const SCENE_TAGS: { s: number; e: number; tag: string }[] = [
  { s: 0.0, e: 5.49, tag: 'Ancient rulers' },
  { s: 5.49, e: 10.27, tag: 'Guess the era' },
  { s: 10.27, e: 13.99, tag: 'Cleopatra!' },
  { s: 13.99, e: 18.82, tag: 'The Pyramids' },
  { s: 18.82, e: 23.82, tag: 'Moon landing' },
  { s: 23.82, e: 29.19, tag: 'Time travel' },
  { s: 29.19, e: 35.94, tag: 'Follow' },
];

export const SFX: [string, number, number][] = [
  ['whoosh', 0.1, 0.4], ['pop', 0.6, 0.35], ['pop', 1.5, 0.3],
  ['pop', 5.5, 0.3], ['boing', 6.5, 0.35],
  ['tada', 10.3, 0.6], ['stamp', 10.5, 0.55],
  ['whoosh', 14.0, 0.3], ['pop', 14.5, 0.3],
  ['pop', 19.0, 0.3], ['ding', 21.0, 0.4],
  ['pop', 24.0, 0.3], ['stamp', 27.0, 0.5],
  ['pop', 29.3, 0.3], ['ding', 31.0, 0.4],
];
