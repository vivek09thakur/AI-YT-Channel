import rms from './rms.json';
export const RMS: number[] = rms as number[];
export const TOTAL = 35.24;

export type Cap = { s: number; e: number; t: string; who?: string };
export const CAPS: Cap[] = [
  { s: 0.60, e: 3.44, t: 'Have you ever wondered how much\nheat a single {lightning} bolt' },
  { s: 3.44, e: 3.82, t: '{carries}?' },
  { s: 4.72, e: 6.69, t: 'Can you guess how hot it {actually}\ngets?' },
  { s: 7.59, e: 10.40, t: 'It is five times hotter than the\n{surface} of the sun!' },
  { s: 11.30, e: 13.93, t: 'A typical bolt reaches\n{temperatures} of around thirty' },
  { s: 13.93, e: 16.30, t: '{thousand} Kelvin in just a fraction\nof a second.' },
  { s: 17.20, e: 19.98, t: 'That extreme thermal energy\ninstantly {superheats} the' },
  { s: 19.98, e: 22.43, t: '{surrounding} air to create a\nviolent shockwave.' },
  { s: 23.33, e: 26.66, t: 'This sudden {expansion} of air is\nprecisely what produces the loud' },
  { s: 26.66, e: 27.60, t: 'rumble of {thunder}.' },
  { s: 28.50, e: 31.96, t: 'If you like knowing facts like\nthis, {subscribe} and follow for' },
  { s: 31.96, e: 32.24, t: 'more.' },
];
export const SPEAK: Record<string, [number, number][]> = {
  host: [[0.5, 4.0], [4.6, 6.9], [7.5, 10.6], [28.4, 32.4]],
};

export const SCENE_TAGS: { s: number; e: number; tag: string }[] = [
  { s: 0.0, e: 4.72, tag: 'Lightning heat?' },
  { s: 4.72, e: 7.59, tag: 'Can you guess?' },
  { s: 7.59, e: 11.30, tag: '5x the sun!' },
  { s: 11.30, e: 17.20, tag: '30,000 Kelvin' },
  { s: 17.20, e: 23.33, tag: 'Shockwave' },
  { s: 23.33, e: 28.50, tag: 'Thunder' },
  { s: 28.50, e: 35.24, tag: 'Follow' },
];

export const SFX: [string, number, number][] = [
  ['whoosh', 0.1, 0.4], ['pop', 0.6, 0.35], ['pop', 1.5, 0.3], ['pop', 2.5, 0.3],
  ['pop', 4.9, 0.3], ['boing', 5.8, 0.35],
  ['tada', 7.6, 0.6], ['stamp', 7.8, 0.55],
  ['pop', 11.5, 0.3], ['ding', 14.5, 0.4],
  ['pop', 17.4, 0.3], ['whoosh', 19.5, 0.4],
  ['pop', 23.5, 0.3], ['boing', 25.0, 0.4],
  ['pop', 28.7, 0.3], ['ding', 31.0, 0.4],
];
