import React from 'react';
import { Stage } from './chrome';
import { C } from './theme';
import { SP, useT, sp, ramp, shake, Flat, Spot, Sky, Space, Stage3, Ground, GROUND, mouthOpen } from './kit';
import { Stick, Walker, Crowd } from './figures';
import { pop, Obj, Big, Label, Counter, QMark, Exclaim, Check, Heart, Star, Arrow, Draw, Sun, Planet, Earth, Clock, Bars, Sign, Confetti, LikeIcon, FollowIcon, CommentIcon, Stamp } from './props';

// Every scene: <Stage dur={dur}> + a background + the thing the voice is talking about, drawn big, popping in when it is
// named: a kit prop where one exists (Planet, Sun, Clock, Bars...), otherwise an <Obj> from objects.json (here the
// asteroid and the thermometer). The host (the plain stickman, no colour) is in the hook, the answer and the ending,
// and in between only where it has something to do; S2 and S5 belong to the objects alone. Where the host is, it keeps a
// column of its own (props beside it or above its head, never behind or across it), its face changes with the beat
// and a pose change bends (then / at) instead of snapping. t0 = absolute start second.

// 0.0-5.32 hook question: the host walks in and wonders, "DID YOU KNOW?", planets pop in one by one beside it
const S0: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Space f={f} />
      <Ground color={C.navy} />
      <Big x={270} y={170} text="DID YOU KNOW?" k={pop(f, lf(0.8))} size={52} color={C.yellow} />
      <Planet x={400} y={330} r={42} color={C.teal} ring spin={0.3} stripes k={pop(f, lf(1.6))} />
      <Planet x={320} y={455} r={28} color={C.red} spin={0.4} face k={pop(f, lf(2.0))} />
      <Earth x={450} y={525} r={32} k={pop(f, lf(2.4))} />
      <QMark x={255} y={335} k={pop(f, lf(3.2))} size={90} color={C.pink} />
      <Star x={60} y={250} s={1.1} seed={1} /><Star x={500} y={245} s={0.8} seed={2} color={C.pink} />
      <Walker from={[-40, GROUND]} to={[130, GROUND]} s0={0} s1={1.1} t={t} s={1.15} restAfter="think" face={t < 1.1 ? 'happy' : 'think'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

// 5.32-7.32 answer: VENUS stamp above the host, confetti, the host cheers
const S1: React.FC<SP> = ({ t0, dur }) => {
  const { f, t } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.pink} />
      <Ground color={C.purple} />
      <Confetti k={pop(f, 2)} n={40} seed={3} cy={380} />
      <Planet x={270} y={200} r={54} color={C.orange} stripes spin={-0.8} k={pop(f, 0)} />
      <Stamp x={270} y={215} text="VENUS!" k={pop(f, 3)} color={C.red} rot={-8} />
      <Check x={455} y={180} k={pop(f, 8)} s={1.2} />
      <Stick x={270 + shake(f, 0, 6)} y={GROUND} s={1.15} pose="cheer" face="laugh" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

// 7.32-11.97 the Sun rises in the west: no host, the scene is Venus turning the wrong way while the Sun arcs right -> left
const S2: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  const p = ramp(f, 8, dur - 8);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.navy} ground={C.orange} clouds={false} />
      <Sun x={470 - 400 * p} y={360 - Math.sin(p * Math.PI) * 190} s={0.8} />
      <g transform="translate(470,540)"><Sign text="WEST" color={C.yellow} w={100} /></g>
      <g transform="translate(70,540)"><Sign text="EAST" color={C.teal} w={100} /></g>
      <Planet x={270} y={455} r={78} color={C.orange} stripes face spin={-1.4} k={pop(f, 2)} />
      <Arrow from={[350, 345]} to={[190, 345]} k={pop(f, lf(8.2))} color={C.white} curve={36} />
      <Label x={270} y={585} text="it spins backwards" k={pop(f, lf(9.4))} size={26} color={C.white} />
    </Stage>
  );
};

// 11.97-16.55 one day = 243 Earth days: the clock races, the number counts up, the host dozes on a stool and wakes with a start
const S3: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.sky} />
      <Ground color={C.green} />
      <Clock x={330} y={235} r={56} k={pop(f, lf(12.2))} speed={14} />
      <Counter x={390} y={410} to={243} k={ramp(f, lf(13.4), lf(15.6))} size={92} color={C.red} />
      <Label x={390} y={455} text="Earth days = 1 Venus day" k={pop(f, lf(13.2))} size={22} />
      <Planet x={470} y={545} r={36} color={C.orange} stripes spin={-0.3} />
      <rect x={98} y={562} width={64} height={58} rx={8} fill={C.brown} stroke={C.outline} strokeWidth={4} />
      <Stick x={130} y={GROUND} s={1.1} pose="sit" then="shrug" at={lf(14.6)} face={t < 14.6 ? 'sleepy' : 'surprised'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

// 16.55-19.48 a day longer than a year: two bars grow, the host points at them
const S4: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.cream} />
      <Ground color={C.brown} />
      <Bars x={375} y={560} values={[243, 225]} labels={['1 DAY', '1 YEAR']} k={pop(f, lf(16.8))} w={80} h={250} colors={[C.red, C.blue]} gap={50} />
      <Exclaim x={245} y={250} k={pop(f, lf(17.3))} size={100} />
      <Stick x={110} y={GROUND} s={1.1} pose="point" face="surprised" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

// 19.48-24.33 collision: no host, the asteroid (an Obj) flies in, slams into the planet and flips it upside down
const S5: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  const hit = lf(21.0), fall = ramp(f, lf(19.8), hit);
  return (
    <Stage dur={dur}>
      <Space f={f} color={C.night} />
      <g transform={`translate(${250 + shake(f, hit, 12)},400) rotate(${180 * sp(f - hit)})`}><Planet x={0} y={0} r={105} color={C.orange} stripes face spin={f < hit ? 0.5 : -0.5} /></g>
      {f < hit + 3 && <Obj name="asteroid" x={540 - 210 * fall} y={150 + 170 * fall} w={170} loop="none" />}
      {f >= hit && <Star x={335} y={315} s={3 * (1 - ramp(f, hit, hit + 14))} color={C.yellow} twinkle={false} />}
      <Exclaim x={440} y={250} k={pop(f, hit + 4)} size={110} color={C.yellow} />
      <Label x={270} y={580} text="flipped upside down" k={pop(f, lf(22.4))} size={28} color={C.white} />
    </Stage>
  );
};

// 24.33-29.26 hotter than Mercury: Venus with heat waves, the thermometer (an Obj) shoots up, small Mercury, HOTTER! stamp; the host wilts in the heat
const S6: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  const heat = ramp(f, lf(25.0), lf(26.0));
  return (
    <Stage dur={dur}>
      <Spot color={C.orange} spot="#ffffff55" y={300} />
      <Ground color={C.brown} />
      <Sun x={90} y={200} s={0.8} />
      <Planet x={295} y={300} r={52} color={C.orange} stripes spin={-0.4} k={pop(f, lf(24.6))} />
      <Label x={295} y={382} text="VENUS" k={pop(f, lf(24.8))} size={22} />
      <g opacity={heat}>
        <Draw d="M250 235 q11 -16 22 0 t22 0 t22 0 t22 0" k={heat} len={120} color={C.red} width={5} />
        <Draw d="M260 213 q11 -16 22 0 t22 0 t22 0" k={heat} len={90} color={C.red} width={5} />
      </g>
      <Obj name="thermometer" x={440} y={290} w={210} k={pop(f, lf(25.4))} loop="pulse" />
      <Planet x={300} y={455} r={26} color={C.grey} k={pop(f, lf(27.0))} />
      <Label x={300} y={505} text="MERCURY" k={pop(f, lf(27.0))} size={20} />
      <Stamp x={390} y={565} text="HOTTER!" k={pop(f, lf(27.3))} color={C.red} rot={-8} />
      <Stick x={110} y={GROUND} s={1.05} pose="explain" then="facepalm" at={lf(26.2)} face={t < 26.2 ? 'neutral' : 'sad'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

// 29.26-35.95 CTA: like / comment / follow pop in, the host dances between two cheering friends; holds to the end
const S7: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Stage3 color={C.purple} />
      <Confetti k={ramp(f, lf(32.0), lf(32.8))} n={30} seed={7} cy={300} />
      <LikeIcon x={110} y={190} k={pop(f, lf(29.5))} s={1.3} />
      <CommentIcon x={270} y={190} k={pop(f, lf(30.2))} s={1.3} />
      <FollowIcon x={430} y={190} k={pop(f, lf(30.9))} s={1.3} />
      <Big x={270} y={285} text="FOLLOW FOR MORE" k={pop(f, lf(31.4))} size={38} color={C.yellow} />
      <Crowd x={270} y={GROUND} n={2} s={0.7} gap={330} pose="cheer" face="laugh" colors={[C.yellow, C.teal]} />
      <Stick x={270} y={GROUND} s={1.05} pose="dance" face="laugh" talk={mouthOpen('host', t)} />
      <Heart x={475} y={365} k={pop(f, lf(31.9))} s={1} />
    </Stage>
  );
};

export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [
  { s: 0.0, e: 5.32, C: S0 },
  { s: 5.32, e: 7.32, C: S1 },
  { s: 7.32, e: 11.97, C: S2 },
  { s: 11.97, e: 16.55, C: S3 },
  { s: 16.55, e: 19.48, C: S4 },
  { s: 19.48, e: 24.33, C: S5 },
  { s: 24.33, e: 29.26, C: S6 },
  { s: 29.26, e: 35.95, C: S7 },
];
