import rms from './rms.json';
export const RMS: number[] = rms as number[];
export const TOTAL = 37.08;

export type Cap = { s: number; e: number; t: string; who?: string };
export const CAPS: Cap[] = [
  { s: 0.60, e: 3.68, t: 'Did you know which animal has\n{fingerprints} almost identical to' },
  { s: 3.68, e: 4.03, t: '{humans}?' },
  { s: 4.93, e: 6.01, t: 'It is the {koala}!' },
  { s: 6.91, e: 10.11, t: 'Even under a high powered\n{microscope}, expert crime scene' },
  { s: 10.11, e: 13.31, t: '{investigators} can easily confuse\nkoala prints with human' },
  { s: 13.31, e: 14.05, t: '{fingerprints}.' },
  { s: 14.95, e: 17.81, t: 'Their unique loops and whorls\nevolved {independently} over' },
  { s: 17.81, e: 21.07, t: 'millions of years to help them\ngrip slippery {eucalyptus} branches' },
  { s: 21.07, e: 21.48, t: '{tightly}.' },
  { s: 22.38, e: 25.48, t: '{Scientists} believe this surprising\nphysical trait developed' },
  { s: 25.48, e: 28.96, t: '{separately} because both species\nneeded superior grasping power for' },
  { s: 28.96, e: 29.43, t: '{survival}.' },
  { s: 30.33, e: 33.80, t: 'If you like knowing facts like\nthis, {subscribe} and follow for' },
  { s: 33.80, e: 34.08, t: 'more.' },
];
export const SPEAK: Record<string, [number, number][]> = {
  host: [[0.5, 4.1], [4.8, 6.2], [6.8, 14.2], [14.8, 21.6], [22.2, 29.6], [30.2, 34.2]],
};

export const SCENE_TAGS: { s: number; e: number; tag: string }[] = [
  { s: 0.0, e: 4.93, tag: 'Did you know?' },
  { s: 4.93, e: 6.91, tag: 'Koalas!' },
  { s: 6.91, e: 14.95, tag: 'Microscope' },
  { s: 14.95, e: 22.38, tag: 'Tree gripping' },
  { s: 22.38, e: 30.33, tag: 'Evolution' },
  { s: 30.33, e: 37.08, tag: 'Follow' },
];

export const SFX: [string, number, number][] = [
  ['whoosh', 0.1, 0.4], ['pop', 0.6, 0.35], ['pop', 1.5, 0.3], ['pop', 2.2, 0.3], ['boing', 3.0, 0.35],
  ['tada', 4.95, 0.6], ['stamp', 5.2, 0.55],
  ['whoosh', 7.1, 0.3], ['pop', 8.5, 0.3], ['ding', 12.0, 0.4],
  ['pop', 15.2, 0.3], ['boing', 18.0, 0.4],
  ['stamp', 22.6, 0.6], ['boing', 26.0, 0.4],
  ['pop', 30.5, 0.3], ['pop', 31.2, 0.3], ['pop', 32.1, 0.3], ['ding', 33.0, 0.4],
];
