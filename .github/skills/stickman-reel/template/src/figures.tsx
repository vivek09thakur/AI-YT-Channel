import React, { useContext } from 'react';
import { useCurrentFrame } from 'remotion';
import { C } from './theme';

/*
 Stick: the one character of the kit, the stickman everyone draws: a very big round head with a hair tuft, tall oval
 eyes, brows and a wide smile, hair-thin lines for the spine, the arms and the legs, small glove hands and shoes.
 It never stands still: every pose breathes and shifts its weight, the feet stay planted while the hips move (the
 knees bend by themselves), walk / run / jump / wave / cheer / dance loop on the current frame, and the body follows
 the face (it slumps when sad, shakes with laughter, pulls back when surprised).

 Origin = between the feet, on the ground. Height ~270 units at s=1, ~290 with the hair (design space is 540x960).
 Arm angles: 0 = straight down, positive = toward the front (+x). flip mirrors the figure (then it faces -x).
 A pose change does not have to snap: pose="sit" then="shrug" at={lf(14.6)} bends from one pose into the other.
 The lines are black; inside a <Stage> with a dark background they are drawn in white.
*/
export type Pose = 'stand' | 'walk' | 'run' | 'jump' | 'sit' | 'think' | 'point' | 'shrug' | 'wave' | 'cheer' | 'facepalm' | 'explain' | 'cross' | 'dance' | 'pointup' | 'lean';
export type Face = 'neutral' | 'happy' | 'laugh' | 'surprised' | 'sad' | 'think' | 'wink' | 'angry' | 'sleepy';

export type StickP = {
  x: number; y: number;
  s?: number; flip?: boolean;
  pose?: Pose; face?: Face;
  then?: Pose;                 // a second pose: the figure bends from `pose` into it at local frame `at`
  at?: number;                 // local frame of that change, e.g. lf(14.6)
  mix?: number;                // or drive the change yourself: 0 = pose, 1 = then
  color?: string;              // fill of the head and hands. Leave it out for the host (white); a colour tells other characters apart
  shirt?: string;              // from the figure that wore a shirt: accepted so older scene files compile, not drawn
  ink?: string;                // line colour; by default black, white on a dark Stage
  hair?: boolean;              // the tuft on top (default true)
  talk?: boolean;              // open mouth (pair with mouthOpen())
  look?: [number, number];     // where the eyes look, each -1..1 (left alone, they glance around by themselves)
  blink?: boolean;             // force closed eyes this frame (auto blink happens anyway)
  seed?: number;               // phase offset so several figures do not move in unison
  tilt?: number;               // extra body lean in degrees (positive = forward)
  hold?: React.ReactNode;      // drawn at the front hand, e.g. a sign or a cup
  still?: boolean;             // no breathing / weight shift / glances
  shadow?: boolean;            // ground shadow (default true)
  phase?: number;              // walk / run cycle in radians; Walker sets it so the feet do not slide
};

/** line colour of the figures below it; Stage sets it from its background */
export const Ink = React.createContext<string>(C.outline);

type V = [number, number];
/** la / ra: back and front arm as [upper, forearm] angles. lf / rf: back and front foot as [x, y] from the origin
 (y < 0 = lifted). hx: hips sideways, drop: hips lower, air: whole figure off the ground, lean: spine, head: nod. */
type Rig = { la: V; ra: V; lf: V; rf: V; hx: number; drop: number; air: number; lean: number; head: number };

// THIN: the least a line may get on a small figure
const LINE = 3.8, THIN = 3, HEAD_R = 46, HIP_Y = -97, SPINE = 81, UA = 45, FA = 45, TH = 51, SH = 51, FOOT = 11;
const STEP = 70, STRIDE = 90, ON = 0.38;   // length of one walking step; of one running stride and the share of it a foot is down
// arms hang away from the body and the legs stand wide apart, straight
const REST: Rig = { la: [-30, -26], ra: [30, 34], lf: [-28, 0], rf: [28, 0], hx: 0, drop: 0, air: 0, lean: 0, head: 0 };
const UP: V = [112, 124];   // a raised arm: out past the big head, so it never crosses the face
const rad = (d: number) => (d * Math.PI) / 180;
const end = (p: V, a: number, L: number): V => [p[0] + L * Math.sin(rad(a)), p[1] + L * Math.cos(rad(a))];
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const c01 = (k: number) => Math.max(0, Math.min(1, k));
const loop = (u: number) => ((u % 1) + 1) % 1;

/** one foot of a walk / run cycle: on the ground it slides back under the body, then it lifts and swings forward */
const step = (ph: number, len: number, lift: number, on: number): V => {
  const u = loop(ph / (2 * Math.PI));
  if (u < on) return [len / 2 - len * (u / on), 0];
  const v = (u - on) / (1 - on);
  return [-len / 2 + len * (1 - Math.cos(Math.PI * v)) / 2, -lift * Math.sin(Math.PI * v)];
};

const pose = (p: Pose, f: number, seed: number, phase?: number): Rig => {
  const w = (period: number, off = 0) => Math.sin(f / period + seed + off);
  switch (p) {
    case 'walk': {
      const ph = phase ?? f / 4.6 + seed, c = Math.cos(ph);
      return { ...REST, rf: step(ph, STEP, 18, 0.5), lf: step(ph + Math.PI, STEP, 18, 0.5), drop: 4 + 3 * Math.cos(2 * ph), lean: 4,
        ra: [-30 * c, -30 * c + 24], la: [30 * c, 30 * c + 24] };
    }
    case 'run': {
      const ph = phase ?? f / 3.1 + seed, c = Math.cos(ph);
      return { ...REST, rf: step(ph, STRIDE, 42, ON), lf: step(ph + Math.PI, STRIDE, 42, ON), drop: 9 - 6 * Math.cos(2 * ph + 0.75), lean: 13, head: -3,
        ra: [-44 * c, -44 * c + 92], la: [44 * c, 44 * c + 92] };
    }
    case 'jump': {
      // crouch, take off, tuck the legs in the air, land with bent knees
      const u = loop(f / 38 + seed / 6.28), v = c01((u - 0.22) / 0.56), up = 4 * v * (1 - v);
      const bend = u < 0.22 ? Math.sin((u / 0.22) * Math.PI / 2) : u < 0.78 ? Math.max(0, 1 - v * 5) : Math.sin(((u - 0.78) / 0.22) * Math.PI);
      const arms = c01((u - 0.14) / 0.12) * c01((0.94 - u) / 0.14);
      return { ...REST, drop: 32 * bend, air: 62 * up, lf: [-28 - 4 * up, -18 * up], rf: [28 + 6 * up, -32 * up], lean: 9 * bend - 3 * up, head: -7 * up,
        la: [lerp(-42, -UP[0], arms), lerp(-26, -UP[1], arms)], ra: [lerp(-32, UP[0], arms), lerp(-8, UP[1], arms)] };
    }
    case 'sit': return { ...REST, lf: [50, 0], rf: [56, 0], drop: 44, la: [26, 70], ra: [32, 76] };
    case 'think': return { ...REST, ra: [55, 207 + 4 * w(9)], lean: -3, head: 7 + 3 * w(21) };
    case 'point': return { ...REST, ra: [92 + 3 * w(7), 90 + 7 * w(7)], lean: 4 };
    case 'pointup': return { ...REST, ra: [100 + 2 * w(7), 165 + 4 * w(7)], head: -6 };
    case 'shrug': { const b = w(11); return { ...REST, la: [-52 - 6 * b, -120 - 8 * b], ra: [52 + 6 * b, 120 + 8 * b], drop: 2 - 2 * b, head: 9 }; }
    case 'wave': return { ...REST, ra: [102, 146 + 18 * w(2.6)], lean: -3, head: -6 };
    case 'cheer': { const b = w(3.2), a = 110 - 6 * b, e = 121 - 13 * b; return { ...REST, la: [-a, -e], ra: [a, e], drop: 7 + 7 * b, air: 12 * Math.max(0, -b), head: -3 }; }
    case 'facepalm': return { ...REST, ra: [145, 204], lean: 7, head: 12 + 3 * w(8) };
    case 'explain': return { ...REST, ra: [55 + 9 * w(9), 108 + 22 * w(5.5)], la: [-28, -16 + 12 * w(7, 1)], head: 4 * w(8) };
    case 'cross': return { ...REST, la: [-25, 75], ra: [25, -75], rf: [28, -5 * Math.max(0, w(4))], head: -3 };
    case 'lean': return { ...REST, la: [-28, -40], ra: [30, -50], lf: [-14, 0], rf: [26, 0], hx: -6, drop: 3, lean: -11 };
    case 'dance': {
      const b = w(5), up = Math.max(0, b), dn = Math.max(0, -b);
      return { ...REST, la: [lerp(-30, -UP[0], up), lerp(-50, -UP[1], up)], ra: [lerp(30, UP[0], dn), lerp(50, UP[1], dn)], lf: [-28, -14 * up], rf: [28, -14 * dn],
        hx: 10 * b, drop: 4 + 6 * Math.abs(b), lean: 6 * b, head: -5 * b };
    }
    default: return REST;
  }
};

/** the body follows the face, so a mood shows in the whole figure and not only in the mouth */
const mood = (r: Rig, face: Face, f: number, seed: number): Rig => {
  const w = (period: number) => Math.sin(f / period + seed);
  // only an arm that hangs takes part; a raised or pointing arm keeps its pose
  const one = (a: V, side: number, up: number, fore: number): V => { const k = c01((80 - Math.abs(a[0])) / 50) * side; return [a[0] + up * k, a[1] + fore * k]; };
  const arms = (up: number, fore: number): Pick<Rig, 'la' | 'ra'> => ({ la: one(r.la, -1, up, fore), ra: one(r.ra, 1, up, fore) });
  switch (face) {
    case 'laugh': return { ...r, drop: r.drop + 2 + 2 * w(2.2), head: r.head - 6 + 3 * w(2.2) };               // shoulders shake
    case 'happy': return { ...r, drop: r.drop + 1 + w(6), head: r.head - 2 };                                   // a light bounce
    case 'sad': return { ...r, ...arms(-12, -14), drop: r.drop + 3, lean: r.lean + 6, head: r.head + 14 };      // slumps, arms pulled in
    case 'surprised': return { ...r, ...arms(8, 16), lean: r.lean - 5, head: r.head - 6 };                      // pulls back, arms flare
    case 'angry': return { ...r, ...arms(4, 18), hx: r.hx + 1.2 * w(1.3), lean: r.lean + 5, head: r.head + 6 }; // leans in and trembles
    case 'sleepy': return { ...r, drop: r.drop + 3, lean: r.lean + 4, head: r.head + 11 + 6 * w(20) };          // nods off
    case 'think': return { ...r, head: r.head + 4 };
    default: return r;
  }
};

/** the life every pose gets on top: a slow weight shift over planted feet, a loose head and loose arms */
const alive = (r: Rig, f: number, seed: number): Rig => {
  const w = (period: number, off: number) => Math.sin(f / period + seed + off);
  return { ...r, drop: r.drop + 0.8 + 0.8 * w(13, 0), hx: r.hx + 3 * w(27, 1), lean: r.lean + 1.8 * w(21, 2), head: r.head + 2.5 * w(17, 3),
    la: [r.la[0] + 2.5 * w(19, 4), r.la[1] + 5 * w(15, 5)], ra: [r.ra[0] + 2.5 * w(23, 6), r.ra[1] + 5 * w(16, 7)] };
};

const blend = (a: Rig, b: Rig, k: number): Rig => {
  const v = (p: V, q: V): V => [lerp(p[0], q[0], k), lerp(p[1], q[1], k)];
  return { la: v(a.la, b.la), ra: v(a.ra, b.ra), lf: v(a.lf, b.lf), rf: v(a.rf, b.rf), hx: lerp(a.hx, b.hx, k), drop: lerp(a.drop, b.drop, k),
    air: lerp(a.air, b.air, k), lean: lerp(a.lean, b.lean, k), head: lerp(a.head, b.head, k) };
};
/** 0..1 with a small overshoot, so a new pose lands and settles */
const settle = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : 1 + 2.2 * Math.pow(x - 1, 3) + 1.2 * Math.pow(x - 1, 2));
const smooth = (x: number) => { const k = c01(x); return k * k * (3 - 2 * k); };

/** knee and foot of a leg from the hip to a foot target; the knee bends to the front, a target out of reach is not met.
 A leg that is almost straight is drawn straighter still, so standing and breathing do not push the knees out. */
const leg = (hip: V, foot: V): [V, V] => {
  const dx = foot[0] - hip[0], dy = foot[1] - hip[1], far = Math.hypot(dx, dy) || 1, d = Math.min(far, TH + SH - 0.5);
  const ux = dx / far, uy = dy / far, along = (TH * TH - SH * SH + d * d) / (2 * d), bent = Math.sqrt(Math.max(0, TH * TH - along * along));
  const out = (bent * bent) / (bent + 14);
  return [[hip[0] + ux * along + uy * out, hip[1] + uy * along - ux * out], [hip[0] + ux * d, hip[1] + uy * d]];
};
const P = (v: V) => `${v[0].toFixed(1)} ${v[1].toFixed(1)}`;
/** an arm or the spine as one soft curve from a to b that passes through its joint j */
const bow = (a: V, j: V, b: V) => `M${P(a)} Q${P([2 * j[0] - (a[0] + b[0]) / 2, 2 * j[1] - (a[1] + b[1]) / 2])} ${P(b)}`;
/** a leg: straight to the knee and on, with a round turn instead of a corner */
const turnAt = (a: V, j: V, b: V) => `M${P(a)} L${P([lerp(j[0], a[0], 0.6), lerp(j[1], a[1], 0.6)])} Q${P(j)} ${P([lerp(j[0], b[0], 0.6), lerp(j[1], b[1], 0.6)])} L${P(b)}`;

// The face is drawn around the centre of the head (0, 0); the head has radius HEAD_R. Tall black oval eyes carry the
// mood: they change size, a lid comes down over them, and the brows above them move.
// per face: eye half-width, half-height, how far the lid is down (0..1), its slant (+ = outer end down, sad; - = inner end down, angry)
const EYE: Record<Face, [number, number, number, number]> = {
  neutral: [3.4, 7.2, 0, 0], happy: [3.6, 7.6, 0, 0], laugh: [3.6, 7.6, 0, 0], wink: [3.6, 7.6, 0, 0], surprised: [4.8, 9, 0, 0],
  sad: [3.6, 7, 0.3, 4], think: [3.4, 7, 0.28, 0], angry: [3.8, 7.2, 0.36, -5], sleepy: [3.6, 7, 0.6, 0],
};
const Eyes: React.FC<{ face: Face; closed: boolean; look: [number, number]; skin: string }> = ({ face, closed, look, skin }) => {
  const arc = { stroke: C.outline, strokeWidth: 2.6, fill: 'none', strokeLinecap: 'round' as const };
  const [rx, ry, lid, slant] = EYE[face], cy = -9;
  const eye = (side: number) => {
    const cx = side * 12;
    if (face === 'laugh') return <path key={side} d={`M${cx - 6} -5 Q${cx} -16 ${cx + 6} -5`} {...arc} />;
    if (closed || (face === 'wink' && side < 0)) return <path key={side} d={`M${cx - 5.5} -9 Q${cx} -4 ${cx + 5.5} -9`} {...arc} />;
    const top = cy - ry, at = (e: number) => top + 2 * ry * lid + slant * side * e;   // lid height at the left (-1) and right (1) end
    return (
      <g key={side}>
        <ellipse cx={cx + look[0] * 4} cy={cy + look[1] * 3} rx={rx} ry={ry} fill={C.outline} />
        {lid > 0 && <path d={`M${cx - rx - 5} ${top - 4} H${cx + rx + 5} V${at(1)} L${cx - rx - 5} ${at(-1)} Z`} fill={skin} />}
        {lid > 0 && <path d={`M${cx - rx - 2.5} ${at(-1)} L${cx + rx + 2.5} ${at(1)}`} {...arc} />}
      </g>
    );
  };
  return (
    <g>
      {eye(-1)}{eye(1)}
      {face === 'sad' && !closed && <path d="M20 2 Q25 10 20 13 Q15 10 20 2 Z" fill={C.sky} stroke={C.blue} strokeWidth={1.4} strokeLinejoin="round" />}
    </g>
  );
};

const Brows: React.FC<{ face: Face }> = ({ face }) => {
  const s = { stroke: C.outline, strokeWidth: 2.6, fill: 'none', strokeLinecap: 'round' as const };
  switch (face) {
    case 'surprised': return <g {...s}><path d="M-19 -29 Q-12 -36 -5 -29" /><path d="M5 -29 Q12 -36 19 -29" /></g>;
    case 'sad': return <g {...s}><path d="M-19 -22 L-7 -27" /><path d="M7 -27 L19 -22" /></g>;
    case 'angry': return <g {...s}><path d="M-19 -27 L-6 -20" /><path d="M6 -20 L19 -27" /></g>;
    case 'think': return <g {...s}><path d="M-18 -22 L-6 -22" /><path d="M6 -27 Q12 -33 18 -27" /></g>;
    case 'sleepy': return <g {...s}><path d="M-18 -21 Q-12 -23 -6 -21" /><path d="M6 -21 Q12 -23 18 -21" /></g>;
    case 'neutral': return <g {...s}><path d="M-17 -24 Q-12 -27 -7 -24" /><path d="M7 -24 Q12 -27 17 -24" /></g>;
    default: return <g {...s}><path d="M-18 -26 Q-13 -31 -7 -27" /><path d="M7 -27 Q13 -31 18 -26" /></g>;
  }
};

const Mouth: React.FC<{ face: Face; talk: boolean }> = ({ face, talk }) => {
  const s = { stroke: C.outline, strokeWidth: 3, fill: 'none', strokeLinecap: 'round' as const };
  const glad = face === 'laugh' || face === 'happy' || face === 'wink';
  if (face === 'laugh' || (talk && glad)) {
    return <g><path d="M-24 7 Q0 46 24 7 Z" fill={C.outline} stroke={C.outline} strokeWidth={2.6} strokeLinejoin="round" /><ellipse cx={0} cy={27} rx={8} ry={4.4} fill={C.pink} /></g>;
  }
  if (talk) return <ellipse cx={0} cy={21} rx={face === 'surprised' ? 6.5 : 8} ry={face === 'surprised' ? 9.5 : 7} fill={C.outline} />;
  switch (face) {
    case 'happy': case 'wink': return <path d="M-26 6 Q0 40 26 6" {...s} />;
    case 'surprised': return <ellipse cx={0} cy={22} rx={6} ry={9} fill={C.outline} />;
    case 'sad': return <path d="M-15 27 Q0 14 15 27" {...s} />;
    case 'think': return <path d="M-9 20 Q3 21 14 15" {...s} />;
    case 'angry': return <path d="M-14 25 Q0 17 14 25" {...s} />;
    case 'sleepy': return <ellipse cx={0} cy={22} rx={4} ry={5} fill={C.outline} />;
    default: return <path d="M-14 15 Q0 26 14 15" {...s} />;
  }
};

// a small glove: three fingers and a thumb as [angle from the forearm, length]
const FINGERS: V[] = [[-34, 8.5], [0, 9.5], [34, 8.5], [-82, 6.5]];

export const Stick: React.FC<StickP> = ({ x, y, s = 1, flip, pose: p = 'stand', then, at = 0, mix, face = 'neutral', color, ink, hair = true, talk = false, look, blink, seed = 0, tilt = 0, hold, still, shadow = true, phase }) => {
  const f = useCurrentFrame();
  const auto = useContext(Ink);
  const O = ink ?? auto;
  let r = pose(p, f, seed, phase);
  if (then) r = blend(r, pose(then, f, seed, phase), mix === undefined ? settle((f - at) / 8) : smooth(mix));
  r = mood(r, face, f, seed);
  if (!still) r = alive(r, f, seed);
  const turn = r.lean + tilt;
  const hip: V = [r.hx, HIP_Y + r.drop];
  const chest = SPINE + (still ? 0 : 1.5 * Math.sin(f / 13 + seed));   // breathing
  const neck = end(hip, 180 - turn, chest), sh = end(hip, 180 - turn, chest - 16);
  const belly = end([(hip[0] + neck[0]) / 2, (hip[1] + neck[1]) / 2], 90 - turn, -turn * 0.45);   // the spine bows the way it leans
  const lw = Math.max(LINE, THIN / s);   // a small figure keeps a line that can be seen
  const line = { fill: 'none', stroke: O, strokeWidth: lw, strokeLinecap: 'round' as const };
  const fill = color ?? C.white;
  const fingers = (c: string, width: number) => FINGERS.map(([a, L], i) => <line key={i} x1={0} y1={0} x2={L * Math.sin(rad(a))} y2={L * Math.cos(rad(a))} stroke={c} strokeWidth={width} strokeLinecap="round" />);
  const arm = (a: V) => {
    const e = end(sh, a[0] - turn, UA), h = end(e, a[1] - turn, FA);
    return { h, el: (
      <g>
        <path d={bow(sh, e, h)} {...line} />
        <g transform={`translate(${h[0].toFixed(1)},${h[1].toFixed(1)}) rotate(${(turn - a[1]).toFixed(1)})`}>
          <circle r={5.3} fill={O} />{fingers(O, 5.4)}<circle r={4} fill={fill} />{fingers(fill, 2.8)}
        </g>
      </g>
    ) };
  };
  const walkOn = (target: V) => {
    const [k, e] = leg(hip, target);
    // the shoe lies flat on the ground and follows the shin once it is lifted
    const up = c01(-e[1] / 12), tx = lerp(1, (e[1] - k[1]) / SH, up), ty = lerp(0, -(e[0] - k[0]) / SH, up), n = Math.hypot(tx, ty) || 1;
    return <g><path d={turnAt(hip, k, e)} {...line} strokeLinejoin="round" /><line x1={e[0]} y1={e[1]} x2={e[0] + (FOOT * tx) / n} y2={e[1] + (FOOT * ty) / n} stroke={O} strokeWidth={lw + 3.2} strokeLinecap="round" /></g>;
  };
  const back = arm(r.la), front = arm(r.ra);
  const tick = f + Math.round(seed * 37);
  const closed = blink ?? (tick % 105 < 4);
  // left alone, the eyes glance to one side now and then
  const eyes: [number, number] = look ?? (still || tick % 96 > 15 ? [0, 0] : [Math.floor(tick / 96) % 2 ? 0.7 : -0.7, 0]);
  return (
    <g transform={`translate(${x},${y}) scale(${flip ? -s : s},${s})`}>
      {shadow && <ellipse cx={r.hx * 0.5} cy={2} rx={46 - r.air * 0.25} ry={7 - r.air * 0.05} fill={C.shadow} />}
      <g transform={`translate(0,${-r.air})`}>
        {walkOn(r.lf)}
        {back.el}
        <path d={bow(hip, belly, neck)} {...line} />
        {walkOn(r.rf)}
        <g transform={`translate(${neck[0]},${neck[1]}) rotate(${turn * 0.5 + r.head}) translate(0,${-HEAD_R})`}>
          {hair && <g {...line} strokeWidth={lw * 0.9}><path d="M-14 -43.5 Q-19 -56 -9 -62" /><path d="M-3 -45.5 Q-5 -61 8 -66" /><path d="M9 -44.8 Q10 -56 20 -59" /></g>}
          <circle r={HEAD_R} fill={fill} stroke={O} strokeWidth={lw + 0.4} />
          <g transform="translate(3,0)">
            <Eyes face={face} closed={closed} look={eyes} skin={fill} />
            <Brows face={face} />
            <Mouth face={face} talk={talk} />
          </g>
        </g>
        {front.el}
        {hold && <g transform={`translate(${front.h[0]},${front.h[1]})`}>{hold}</g>}
      </g>
    </g>
  );
};

/** Goes from `from` to `to` between absolute seconds s0..s1 and stands (pose `rest`, then `restAfter`) before and after.
 `t` = absolute second. It walks, or runs when the way is long for the time, and its steps match the distance. */
export const Walker: React.FC<Omit<StickP, 'x' | 'y' | 'pose' | 'then' | 'at' | 'mix' | 'phase'> & { from: [number, number]; to: [number, number]; s0: number; s1: number; t: number; rest?: Pose; restAfter?: Pose }> = ({ from, to, s0, s1, t, rest = 'stand', restAfter, ...p }) => {
  const k = c01((t - s0) / Math.max(0.01, s1 - s0));
  const x = lerp(from[0], to[0], k), y = lerp(from[1], to[1], k);
  const way = Math.hypot(to[0] - from[0], to[1] - from[1]) / (p.s ?? 1);
  const gait: Pose = way / Math.max(0.01, s1 - s0) > 170 ? 'run' : 'walk';
  const phase = gait === 'run' ? (way * k * 2 * Math.PI * ON) / STRIDE : (way * k * Math.PI) / STEP;
  const q = { ...p, x, y, flip: p.flip ?? to[0] < from[0], phase };
  return t < s1 ? <Stick {...q} pose={rest} then={gait} mix={(t - s0) / 0.12} /> : <Stick {...q} pose={gait} then={restAfter ?? rest} mix={(t - s1) / 0.2} />;
};

/** A row of small figures (crowd / audience). */
export const Crowd: React.FC<{ x: number; y: number; n?: number; s?: number; gap?: number; pose?: Pose; face?: Face; colors?: string[]; shirts?: string[]; talk?: boolean }> = ({ x, y, n = 4, s = 0.55, gap = 70, pose = 'stand', face = 'happy', colors, shirts, talk }) => {
  const fills = colors ?? shirts;
  return (
    <g>
      {Array.from({ length: n }).map((_, i) => (
        <Stick key={i} x={x + (i - (n - 1) / 2) * gap} y={y} s={s} pose={pose} face={face} seed={i * 1.7} color={fills ? fills[i % fills.length] : C.white} talk={talk} shadow={false} />
      ))}
    </g>
  );
};
