import rms from './rms.json';
export const RMS: number[] = rms as number[];
export const TOTAL = 38.2;

export type Cap = { s: number; e: number; t: string; who?: string };
export const CAPS: Cap[] = [
  { s: 0.60, e: 3.37, t: 'Would you believe that some\nplanets have weather far {deadlier}' },
  { s: 3.37, e: 4.92, t: 'than {anything} in our solar system?' },
  { s: 5.82, e: 8.57, t: 'Can you guess which {distant} world\nrains liquid glass?' },
  { s: 9.47, e: 13.56, t: 'It is {exoplanet} HD 189733 b!' },
  { s: 14.46, e: 18.11, t: 'This {strange} planet appears as a\ncalm blue marble from afar, but' },
  { s: 18.11, e: 19.53, t: 'its skies are {terrifying}.' },
  { s: 20.43, e: 23.95, t: '{Fierce} winds howl at seven times\nthe speed of sound across the' },
  { s: 23.95, e: 24.97, t: 'entire {atmosphere}.' },
  { s: 25.87, e: 29.58, t: 'These {supersonic} storms constantly\nwhip molten glass sideways through' },
  { s: 29.58, e: 30.55, t: 'the {scorching} air.' },
  { s: 31.45, e: 34.92, t: 'If you like knowing facts like\nthis, {subscribe} and follow for' },
  { s: 34.92, e: 35.20, t: 'more.' },
];
export const SPEAK: Record<string, [number, number][]> = {
  host: [[0.5, 5.1], [5.7, 8.8], [9.3, 13.8], [14.3, 19.8], [20.3, 25.2], [25.7, 30.8], [31.3, 35.5]],
};

export const SCENE_TAGS: { s: number; e: number; tag: string }[] = [
  { s: 0.0, e: 5.82, tag: 'Deadly weather?' },
  { s: 5.82, e: 9.47, tag: 'Can you guess?' },
  { s: 9.47, e: 14.46, tag: 'HD 189733 b!' },
  { s: 14.46, e: 20.43, tag: 'Blue marble' },
  { s: 20.43, e: 25.87, tag: 'Supersonic winds' },
  { s: 25.87, e: 31.45, tag: 'Glass rain' },
  { s: 31.45, e: 38.2, tag: 'Follow' },
];

export const SFX: [string, number, number][] = [
  ['whoosh', 0.1, 0.4], ['pop', 0.6, 0.35], ['pop', 1.8, 0.3], ['pop', 3.0, 0.3],
  ['pop', 6.0, 0.3], ['boing', 7.0, 0.35],
  ['tada', 9.5, 0.6], ['stamp', 9.7, 0.55],
  ['whoosh', 14.6, 0.3], ['pop', 15.5, 0.3], ['ding', 19.0, 0.4],
  ['pop', 20.6, 0.3], ['whoosh', 22.0, 0.4],
  ['stamp', 26.0, 0.6], ['pop', 27.5, 0.3],
  ['pop', 31.6, 0.3], ['pop', 32.3, 0.3], ['ding', 34.0, 0.4],
];
