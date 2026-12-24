import React from 'react';
import { Stage } from './chrome';
import { C } from './theme';
import { SP, useT, sp, ramp, shake, Flat, Spot, Sky, Space, Stage3, Ground, GROUND, mouthOpen } from './kit';
import { Stick, Walker, Crowd } from './figures';
import { pop, Obj, Big, Label, Counter, QMark, Exclaim, Check, Heart, Star, Arrow, Draw, Sun, Planet, Earth, Clock, Bars, Sign, Confetti, LikeIcon, FollowIcon, CommentIcon, Stamp } from './props';

// Every scene: <Stage dur={dur}> + a background + the thing the voice is talking about, drawn big, popping in when it is
// named: a kit prop where one exists (Planet, Sun, Clock, Bars...), otherwise an <Obj> from objects.json (here the
// asteroid and the thermometer). The intro is two scenes, one for each of its questions ("Have you ever wondered ...?"
// in S0, "Do you know ...?" in S1), and the host (the plain stickman, no colour) stays through both. After the answer
// the host comes back for the ending and, in between, only where it has something to do; S3 and S6 belong to the
// objects alone. Where the host is, it keeps a column of its own (props beside it or above its head, never behind or
// across it), its face changes with the beat and a pose change bends (then / at) instead of snapping.
// t0 = absolute start second.

// 0.0-4.47 intro, first question: the host walks in and wonders, "EVER WONDERED?", three planets pop in beside it
const S0: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Space f={f} />
      <Ground color={C.navy} />
      <Big x={270} y={170} text="EVER WONDERED?" k={pop(f, lf(0.6))} size={50} color={C.yellow} />
      <Planet x={400} y={350} r={42} color={C.teal} ring spin={0.3} stripes k={pop(f, lf(1.4))} />
      <Planet x={320} y={470} r={28} color={C.red} spin={0.4} face k={pop(f, lf(2.0))} />
      <Earth x={450} y={535} r={32} k={pop(f, lf(2.6))} />
      <Star x={60} y={250} s={1.1} seed={1} /><Star x={500} y={245} s={0.8} seed={2} color={C.pink} />
      <Walker from={[-40, GROUND]} to={[130, GROUND]} s0={0} s1={1.1} t={t} s={1.15} restAfter="think" face={t < 1.1 ? 'happy' : 'think'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

// 4.47-7.41 intro, second question: the host and the planets stay where they were on a new colour, "DO YOU KNOW?", a
// question mark; the host turns the question on the viewer. Nothing here shows or names the answer.
const S1: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.yellow} y={420} />
      <Ground color={C.orange} />
      <Big x={355} y={235} text="DO YOU KNOW?" k={pop(f, lf(4.6))} size={40} color={C.white} />
      <Planet x={400} y={385} r={42} color={C.teal} ring spin={0.3} stripes />
      <Planet x={320} y={490} r={28} color={C.red} spin={0.4} face />
      <Earth x={450} y={545} r={32} />
      <QMark x={250} y={420} k={pop(f, lf(5.6))} size={90} color={C.pink} />
      <Stick x={130} y={GROUND} s={1.15} pose="think" then="shrug" at={lf(5.5)} face={t < 5.5 ? 'think' : 'wink'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

// 7.41-9.24 answer: VENUS stamp on top, the planet beside the cheering host, confetti; nothing overlaps
const S2: React.FC<SP> = ({ t0, dur }) => {
  const { f, t } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.pink} />
      <Ground color={C.purple} />
      <Confetti k={pop(f, 2)} n={40} seed={3} cy={380} />
      <Stamp x={270} y={200} text="VENUS!" k={pop(f, 3)} color={C.red} rot={-8} />
      <Planet x={415} y={410} r={62} color={C.orange} stripes spin={-0.8} k={pop(f, 0)} />
      <Check x={475} y={300} k={pop(f, 8)} />
      <Stick x={185 + shake(f, 0, 6)} y={GROUND} s={1.15} pose="cheer" face="laugh" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

// 9.24-13.68 the Sun rises in the west: no host, the scene is Venus turning the wrong way while the Sun arcs right -> left
const S3: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  const p = ramp(f, 8, dur - 8);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.navy} ground={C.orange} clouds={false} />
      <Sun x={470 - 400 * p} y={360 - Math.sin(p * Math.PI) * 190} s={0.8} />
      <g transform="translate(470,540)"><Sign text="WEST" color={C.yellow} w={100} /></g>
      <g transform="translate(70,540)"><Sign text="EAST" color={C.teal} w={100} /></g>
      <Planet x={270} y={455} r={78} color={C.orange} stripes face spin={-1.4} k={pop(f, 2)} />
      <Arrow from={[350, 345]} to={[190, 345]} k={pop(f, lf(10.1))} color={C.white} curve={36} />
      <Label x={270} y={585} text="it spins backwards" k={pop(f, lf(11.3))} size={26} color={C.white} />
    </Stage>
  );
};

// 13.68-18.28 one day = 243 Earth days: the clock races, the number counts up, the host dozes on a stool and wakes with a start
const S4: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.sky} />
      <Ground color={C.green} />
      <Clock x={330} y={235} r={56} k={pop(f, lf(13.9))} speed={14} />
      <Counter x={390} y={410} to={243} k={ramp(f, lf(15.0), lf(17.2))} size={92} color={C.red} />
      <Label x={390} y={455} text="Earth days = 1 Venus day" k={pop(f, lf(14.8))} size={22} />
      <Planet x={470} y={545} r={36} color={C.orange} stripes spin={-0.3} />
      <rect x={98} y={562} width={64} height={58} rx={8} fill={C.brown} stroke={C.outline} strokeWidth={4} />
      <Stick x={130} y={GROUND} s={1.1} pose="sit" then="shrug" at={lf(16.2)} face={t < 16.2 ? 'sleepy' : 'surprised'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

// 18.28-20.87 a day longer than a year: two bars grow, the host points at them
const S5: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.cream} />
      <Ground color={C.brown} />
      <Bars x={375} y={560} values={[243, 225]} labels={['1 DAY', '1 YEAR']} k={pop(f, lf(18.5))} w={80} h={250} colors={[C.red, C.blue]} gap={50} />
      <Exclaim x={245} y={250} k={pop(f, lf(19.0))} size={100} />
      <Stick x={110} y={GROUND} s={1.1} pose="point" face="surprised" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

// 20.87-25.66 collision: no host, the asteroid (an Obj) flies in, slams into the planet and flips it upside down
const S6: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  const hit = lf(22.4), fall = ramp(f, lf(21.2), hit);
  return (
    <Stage dur={dur}>
      <Space f={f} color={C.night} />
      <g transform={`translate(${250 + shake(f, hit, 12)},400) rotate(${180 * sp(f - hit)})`}><Planet x={0} y={0} r={105} color={C.orange} stripes face spin={f < hit ? 0.5 : -0.5} /></g>
      {f < hit + 3 && <Obj name="asteroid" x={540 - 210 * fall} y={150 + 170 * fall} w={230} loop="none" />}
      {f >= hit && <Star x={335} y={315} s={3 * (1 - ramp(f, hit, hit + 14))} color={C.yellow} twinkle={false} />}
      <Exclaim x={440} y={250} k={pop(f, hit + 4)} size={110} color={C.yellow} />
      <Label x={270} y={580} text="flipped upside down" k={pop(f, lf(23.8))} size={28} color={C.white} />
    </Stage>
  );
};

// 25.66-30.4 hotter than Mercury: Venus with heat waves, the thermometer (an Obj) shoots up, small Mercury, HOTTER! stamp; the host wilts in the heat
const S7: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  const heat = ramp(f, lf(26.3), lf(27.3));
  return (
    <Stage dur={dur}>
      <Spot color={C.orange} spot="#ffffff55" y={300} />
      <Ground color={C.brown} />
      <Sun x={90} y={200} s={0.8} />
      <Planet x={295} y={300} r={52} color={C.orange} stripes spin={-0.4} k={pop(f, lf(25.9))} />
      <Label x={295} y={382} text="VENUS" k={pop(f, lf(26.1))} size={22} />
      <g opacity={heat}>
        <Draw d="M250 235 q11 -16 22 0 t22 0 t22 0 t22 0" k={heat} len={120} color={C.red} width={5} />
        <Draw d="M260 213 q11 -16 22 0 t22 0 t22 0" k={heat} len={90} color={C.red} width={5} />
      </g>
      <Obj name="thermometer" x={440} y={290} w={240} k={pop(f, lf(26.7))} loop="pulse" />
      <Planet x={300} y={455} r={26} color={C.grey} k={pop(f, lf(28.3))} />
      <Label x={300} y={505} text="MERCURY" k={pop(f, lf(28.3))} size={20} />
      <Stamp x={390} y={565} text="HOTTER!" k={pop(f, lf(28.6))} color={C.red} rot={-8} />
      <Stick x={110} y={GROUND} s={1.05} pose="explain" then="facepalm" at={lf(27.5)} face={t < 27.5 ? 'neutral' : 'sad'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

// 30.4-37.15 CTA: like / comment / follow pop in, the host dances between two cheering friends; holds to the end
const S8: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Stage3 color={C.purple} />
      <Confetti k={ramp(f, lf(33.1), lf(33.9))} n={30} seed={7} cy={300} />
      <LikeIcon x={110} y={190} k={pop(f, lf(30.6))} s={1.3} />
      <CommentIcon x={270} y={190} k={pop(f, lf(31.3))} s={1.3} />
      <FollowIcon x={430} y={190} k={pop(f, lf(32.0))} s={1.3} />
      <Big x={270} y={285} text="FOLLOW FOR MORE" k={pop(f, lf(32.5))} size={38} color={C.yellow} />
      <Crowd x={270} y={GROUND} n={2} s={0.7} gap={330} pose="cheer" face="laugh" colors={[C.yellow, C.teal]} />
      <Stick x={270} y={GROUND} s={1.05} pose="dance" face="laugh" talk={mouthOpen('host', t)} />
      <Heart x={475} y={365} k={pop(f, lf(33.0))} s={1} />
    </Stage>
  );
};

export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [
  { s: 0.0, e: 4.47, C: S0 },
  { s: 4.47, e: 7.41, C: S1 },
  { s: 7.41, e: 9.24, C: S2 },
  { s: 9.24, e: 13.68, C: S3 },
  { s: 13.68, e: 18.28, C: S4 },
  { s: 18.28, e: 20.87, C: S5 },
  { s: 20.87, e: 25.66, C: S6 },
  { s: 25.66, e: 30.4, C: S7 },
  { s: 30.4, e: 37.15, C: S8 },
];
