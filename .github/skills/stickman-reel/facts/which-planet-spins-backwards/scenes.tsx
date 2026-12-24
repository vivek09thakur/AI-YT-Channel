import React from 'react';
import { Stage } from './chrome';
import { C } from './theme';
import { SP, useT, ramp, shake, Flat, Spot, Sky, Space, Stage3, Ground, GROUND, mouthOpen } from './kit';
import { Stick, Walker, Crowd } from './figures';
import { pop, Obj, Big, Label, QMark, Exclaim, Check, Heart, Star, Arrow, Sun, Planet, Earth, Bars, Sign, Confetti, LikeIcon, FollowIcon, CommentIcon, Stamp } from './props';

const S0: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Space f={f} />
      <Ground color={C.navy} />
      <Big x={270} y={170} text="DID YOU KNOW?" k={pop(f, lf(0.6))} size={52} color={C.yellow} />
      <Planet x={400} y={330} r={42} color={C.teal} ring spin={0.3} stripes k={pop(f, lf(1.2))} />
      <Earth x={430} y={515} r={32} k={pop(f, lf(1.8))} />
      <QMark x={255} y={335} k={pop(f, lf(2.5))} size={90} color={C.pink} />
      <Star x={60} y={250} s={1.1} seed={1} /><Star x={500} y={245} s={0.8} seed={2} color={C.pink} />
      <Walker from={[-40, GROUND]} to={[130, GROUND]} s0={0} s1={0.9} t={t} s={1.15} restAfter="think" face={t < 0.9 ? 'happy' : 'think'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S1: React.FC<SP> = ({ t0, dur }) => {
  const { f, t } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.pink} />
      <Ground color={C.purple} />
      <Confetti k={pop(f, 1.5)} n={40} seed={3} cy={380} />
      <Planet x={270} y={200} r={54} color={C.orange} stripes spin={-0.8} k={pop(f, 0)} />
      <Stamp x={270} y={215} text="VENUS!" k={pop(f, 2)} color={C.red} rot={-8} />
      <Check x={455} y={180} k={pop(f, 5)} s={1.2} />
      <Stick x={270 + shake(f, 0, 6)} y={GROUND} s={1.15} pose="cheer" face="laugh" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S2: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  const p = ramp(f, lf(7.0), lf(13.5));
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.navy} ground={C.orange} clouds={false} />
      <Sun x={470 - 400 * p} y={360 - Math.sin(p * Math.PI) * 190} s={0.8} />
      <Planet x={270} y={455} r={78} color={C.orange} stripes face spin={-1.4} k={pop(f, lf(7.2))} />
      <Arrow from={[350, 345]} to={[190, 345]} k={pop(f, lf(9.0))} color={C.white} curve={36} />
      <Label x={270} y={585} text="spins backwards" k={pop(f, lf(10.5))} size={26} color={C.white} />
    </Stage>
  );
};

const S3: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.sky} ground={C.green} sun clouds />
      <Planet x={360} y={360} r={65} color={C.orange} stripes spin={-0.8} k={pop(f, lf(14.8))} />
      <Obj name="telescope" x={360} y={525} w={240} k={pop(f, lf(15.2))} loop="float" />
      <g transform="translate(450,490)"><Sign text="WEST" color={C.yellow} w={85} size={22} /></g>
      <g transform="translate(230,490)"><Sign text="EAST" color={C.teal} w={85} size={22} /></g>
      <Stick x={120} y={GROUND} s={1.1} pose="pointup" face="surprised" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S4: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.cream} />
      <Ground color={C.brown} />
      <Obj name="calendar" x={440} y={320} w={240} k={pop(f, lf(21.2))} loop="pulse" />
      <Bars x={300} y={560} values={[243, 225]} labels={['1 DAY', '1 YEAR']} k={pop(f, lf(21.0))} w={70} h={230} colors={[C.red, C.blue]} gap={35} />
      <Exclaim x={210} y={230} k={pop(f, lf(22.0))} size={90} />
      <Stick x={110} y={GROUND} s={1.1} pose="point" face="surprised" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S5: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Stage3 color={C.purple} />
      <Confetti k={ramp(f, lf(29.0), lf(30.0))} n={30} seed={7} cy={300} />
      <LikeIcon x={110} y={190} k={pop(f, lf(27.0))} s={1.3} />
      <CommentIcon x={270} y={190} k={pop(f, lf(27.8))} s={1.3} />
      <FollowIcon x={430} y={190} k={pop(f, lf(28.5))} s={1.3} />
      <Big x={270} y={285} text="FOLLOW FOR MORE" k={pop(f, lf(29.0))} size={38} color={C.yellow} />
      <Crowd x={270} y={GROUND} n={2} s={0.7} gap={330} pose="cheer" face="laugh" colors={[C.yellow, C.teal]} />
      <Stick x={270} y={GROUND} s={1.05} pose="dance" face="laugh" talk={mouthOpen('host', t)} />
      <Heart x={475} y={365} k={pop(f, lf(29.8))} s={1} />
    </Stage>
  );
};

export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [
  { s: 0.0, e: 5.11, C: S0 },
  { s: 5.11, e: 7.07, C: S1 },
  { s: 7.07, e: 14.46, C: S2 },
  { s: 14.46, e: 20.71, C: S3 },
  { s: 20.71, e: 26.80, C: S4 },
  { s: 26.80, e: 33.55, C: S5 },
];
