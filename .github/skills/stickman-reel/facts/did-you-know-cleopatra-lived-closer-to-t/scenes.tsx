import React from 'react';
import { Stage } from './chrome';
import { C } from './theme';
import { SP, useT, sp, ramp, shake, Flat, Spot, Sky, Space, Stage3, Ground, GROUND, mouthOpen } from './kit';
import { Stick, Walker, Crowd } from './figures';
import { pop, Obj, Big, Label, Counter, QMark, Exclaim, Check, Heart, Star, Arrow, Draw, Sun, Planet, Earth, Clock, Bars, Sign, Confetti, LikeIcon, FollowIcon, CommentIcon, Stamp } from './props';

const S0: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.purple} />
      <Ground color={C.brown} />
      <Big x={270} y={170} text="TIMELINES" k={pop(f, lf(0.6))} size={50} color={C.yellow} />
      <Clock x={270} y={380} r={70} k={pop(f, lf(1.5))} speed={3} />
      <Walker from={[-40, GROUND]} to={[130, GROUND]} s0={0} s1={1.1} t={t} s={1.15} restAfter="think" face={t < 1.1 ? 'happy' : 'think'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S1: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.teal} />
      <Ground color={C.orange} />
      <Big x={270} y={200} text="WHICH ERA?" k={pop(f, lf(5.5))} size={44} color={C.white} />
      <QMark x={270} y={400} k={pop(f, lf(6.5))} size={90} color={C.yellow} />
      <Stick x={130} y={GROUND} s={1.15} pose="think" then="shrug" at={lf(6.5)} face={t < 6.5 ? 'think' : 'wink'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S2: React.FC<SP> = ({ t0, dur }) => {
  const { f, t } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.pink} />
      <Ground color={C.purple} />
      <Confetti k={pop(f, 2)} n={30} seed={3} cy={380} />
      <Obj name="cleopatra" x={270} y={350} w={320} k={pop(f, 0)} loop="float" />
      <Stamp x={270} y={180} text="CLEOPATRA!" k={pop(f, 1)} color={C.red} rot={-6} />
      <Stick x={100} y={GROUND} s={1.1} pose="cheer" face="laugh" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S3: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.sky} ground={C.yellow} sun />
      <Obj name="pyramid" x={380} y={450} w={320} k={pop(f, lf(14.2))} loop="none" />
      <Counter x={180} y={300} to={2500} k={ramp(f, lf(15.0), lf(17.0))} size={60} suffix=" yrs" color={C.red} />
      <Label x={180} y={350} text="before her time" k={pop(f, lf(15.5))} size={24} />
    </Stage>
  );
};

const S4: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Space f={f} color={C.night} />
      <Ground color={C.navy} />
      <Obj name="rocket" x={380} y={450} w={300} k={pop(f, lf(19.0))} loop="float" />
      <Earth x={130} y={480} r={65} k={pop(f, lf(19.5))} />
      <Label x={270} y={200} text="Moon Landing" k={pop(f, lf(19.2))} size={36} color={C.white} />
    </Stage>
  );
};

const S5: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.cream} />
      <Ground color={C.green} />
      <Obj name="smartphone" x={380} y={450} w={300} k={pop(f, lf(24.0))} loop="pulse" />
      <Exclaim x={180} y={350} k={pop(f, lf(25.0))} size={90} color={C.blue} />
      <Stick x={110} y={GROUND} s={1.1} pose="point" face="happy" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S6: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Stage3 color={C.purple} />
      <Confetti k={ramp(f, lf(30.0), lf(31.0))} n={30} seed={7} cy={300} />
      <LikeIcon x={110} y={190} k={pop(f, lf(29.3))} s={1.3} />
      <CommentIcon x={270} y={190} k={pop(f, lf(29.8))} s={1.3} />
      <FollowIcon x={430} y={190} k={pop(f, lf(30.3))} s={1.3} />
      <Big x={270} y={285} text="FOLLOW FOR MORE" k={pop(f, lf(31.0))} size={38} color={C.yellow} />
      <Crowd x={270} y={GROUND} n={2} s={0.7} gap={330} pose="cheer" face="laugh" colors={[C.yellow, C.teal]} />
      <Stick x={270} y={GROUND} s={1.05} pose="dance" face="laugh" talk={mouthOpen('host', t)} />
      <Heart x={475} y={365} k={pop(f, lf(31.5))} s={1} />
    </Stage>
  );
};

export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [
  { s: 0.0, e: 5.49, C: S0 },
  { s: 5.49, e: 10.27, C: S1 },
  { s: 10.27, e: 13.99, C: S2 },
  { s: 13.99, e: 18.82, C: S3 },
  { s: 18.82, e: 23.82, C: S4 },
  { s: 23.82, e: 29.19, C: S5 },
  { s: 29.19, e: 35.94, C: S6 },
];
