import React from 'react';
import { Stage } from './chrome';
import { C } from './theme';
import { SP, useT, sp, ramp, shake, Flat, Spot, Sky, Stage3, Ground, GROUND, mouthOpen } from './kit';
import { Stick, Crowd } from './figures';
import { pop, Big, Label, Counter, QMark, Exclaim, Check, Heart, Star, Arrow, Draw, Earth, Clock, Bars, Sign, Confetti, LikeIcon, FollowIcon, CommentIcon, Stamp } from './props';

const S0: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  const x = 40 + 120 * ramp(f, 0, 18);
  return (
    <Stage dur={dur}>
      <Flat color={C.cream} />
      <Ground color={C.green} />
      <Big x={270} y={170} text="DID YOU KNOW?" k={pop(f, lf(0.6))} size={52} color={C.red} />
      <Earth x={430} y={300} r={45} k={pop(f, lf(1.5))} />
      <QMark x={300} y={260} k={pop(f, lf(3.0))} size={110} color={C.yellow} />
      <Stick x={x} y={GROUND} s={1.05} pose={f < 18 ? 'run' : 'think'} face={f < 18 ? 'happy' : 'think'} shirt={C.blue} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S1: React.FC<SP> = ({ t0, dur }) => {
  const { f, t } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.sky} />
      <Ground color={C.green} />
      <Confetti k={pop(f, 2)} n={40} seed={3} cy={380} />
      <Stick x={270 + shake(f, 0, 6)} y={GROUND} s={1.1} pose="cheer" face="laugh" shirt={C.blue} talk={mouthOpen('host', t)} />
      <Earth x={270} y={240} r={70} k={pop(f, 0)} />
      <Draw d="M170 240 Q270 160 370 240 T170 240" k={pop(f, 1)} color={C.red} width={6} />
      <Stamp x={270} y={140} text="4x EARTH!" k={pop(f, 3)} color={C.red} rot={-6} />
      <Check x={450} y={170} k={pop(f, 8)} s={1.3} />
    </Stage>
  );
};

const S2: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.paper} />
      <Ground color={C.orange} />
      <Counter x={270} y={220} to={100000} k={ramp(f, lf(10.0), lf(14.0))} size={68} color={C.red} suffix=" mi" />
      <Label x={270} y={290} text="Microscopic capillaries & veins" k={pop(f, lf(9.5))} size={24} />
      <Stick x={270} y={GROUND} s={1} pose="explain" face="happy" shirt={C.blue} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S3: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.pink} />
      <Ground color={C.purple} />
      <Heart x={270} y={200} k={pop(f, lf(17.0))} s={1.5} />
      <Label x={270} y={280} text="Oxygen & Nutrients" k={pop(f, lf(16.8))} size={28} />
      <Stick x={270} y={GROUND} s={1} pose="pointup" face="happy" shirt={C.blue} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S4: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.sky} ground={C.green} clouds={true} />
      <Arrow from={[80, 500]} to={[460, 500]} k={ramp(f, lf(23.0), lf(26.0))} color={C.red} width={10} />
      <Earth x={270} y={260} r={50} k={pop(f, lf(23.5))} />
      <Stick x={270} y={GROUND} s={1} pose="explain" face="surprised" shirt={C.blue} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S5: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Stage3 color={C.purple} />
      <Confetti k={ramp(f, lf(29.0), lf(30.0))} n={30} seed={7} cy={300} />
      <LikeIcon x={110} y={190} k={pop(f, lf(28.5))} s={1.3} />
      <CommentIcon x={270} y={190} k={pop(f, lf(29.2))} s={1.3} />
      <FollowIcon x={430} y={190} k={pop(f, lf(30.0))} s={1.3} />
      <Big x={270} y={275} text="FOLLOW FOR MORE" k={pop(f, lf(30.5))} size={38} color={C.yellow} />
      <Crowd x={270} y={GROUND} n={3} s={0.55} gap={120} pose="cheer" face="laugh" shirts={[C.red, C.green, C.pink]} />
      <Stick x={270} y={GROUND} s={0.9} pose="dance" face="laugh" shirt={C.blue} talk={mouthOpen('host', t)} />
      <Heart x={460} y={400} k={pop(f, lf(31.0))} s={1.1} />
    </Stage>
  );
};

export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [
  { s: 0.00, e: 5.30, C: S0 },
  { s: 5.30, e: 8.56, C: S1 },
  { s: 8.56, e: 16.38, C: S2 },
  { s: 16.38, e: 22.53, C: S3 },
  { s: 22.53, e: 28.31, C: S4 },
  { s: 28.31, e: 35.06, C: S5 },
];
