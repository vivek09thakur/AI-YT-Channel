import React from 'react';
import { Stage } from './chrome';
import { C } from './theme';
import { SP, useT, sp, ramp, shake, Flat, Spot, Sky, Space, Stage3, Ground, GROUND, mouthOpen } from './kit';
import { Stick, Walker, Crowd } from './figures';
import { pop, Obj, Big, Label, Counter, QMark, Exclaim, Check, Heart, Star, Arrow, Draw, Sun, Planet, Clock, Bars, Sign, Confetti, LikeIcon, FollowIcon, CommentIcon, Stamp } from './props';

const S0: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.navy} ground={C.night} clouds={false} />
      <Big x={270} y={170} text="EVER WONDERED?" k={pop(f, lf(0.6))} size={50} color={C.yellow} />
      <Obj name="lightning-bolt" x={420} y={400} w={220} k={pop(f, lf(1.5))} loop="pulse" />
      <Star x={80} y={220} s={1.1} seed={1} /><Star x={480} y={260} s={0.8} seed={2} color={C.pink} />
      <Walker from={[-40, GROUND]} to={[130, GROUND]} s0={0} s1={1.1} t={t} s={1.15} restAfter="think" face={t < 1.1 ? 'happy' : 'think'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S1: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.yellow} y={420} />
      <Ground color={C.orange} />
      <Big x={355} y={235} text="HOW HOT?" k={pop(f, lf(4.9))} size={44} color={C.white} />
      <Obj name="lightning-bolt" x={420} y={420} w={220} loop="pulse" />
      <QMark x={240} y={420} k={pop(f, lf(5.8))} size={90} color={C.pink} />
      <Stick x={130} y={GROUND} s={1.15} pose="think" then="shrug" at={lf(5.7)} face={t < 5.7 ? 'think' : 'wink'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S2: React.FC<SP> = ({ t0, dur }) => {
  const { f, t } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.red} />
      <Ground color={C.orange} />
      <Confetti k={pop(f, 2)} n={40} seed={3} cy={380} />
      <Stamp x={270} y={180} text="5X HOTTER!" k={pop(f, 3)} color={C.yellow} rot={-6} />
      <Sun x={380} y={410} s={1.0} k={pop(f, 0)} />
      <Obj name="lightning-bolt" x={430} y={400} w={160} k={pop(f, 2)} loop="float" />
      <Check x={475} y={300} k={pop(f, 8)} />
      <Stick x={120} y={GROUND} s={1.15} pose="cheer" face="laugh" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S3: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.sky} />
      <Ground color={C.green} />
      <Clock x={270} y={235} r={56} k={pop(f, lf(11.5))} speed={16} />
      <Counter x={270} y={410} to={30000} k={ramp(f, lf(12.0), lf(15.0))} size={76} color={C.red} suffix="K" />
      <Label x={270} y={465} text="Kelvin in a flash" k={pop(f, lf(13.0))} size={24} />
      <Obj name="lightning-bolt" x={270} y={570} w={160} loop="float" k={pop(f, lf(11.5))} />
    </Stage>
  );
};

const S4: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.purple} />
      <Ground color={C.navy} />
      <Obj name="soundwave" x={270} y={400} w={280} k={pop(f, lf(17.4))} loop="pulse" />
      <Exclaim x={270} y={210} k={pop(f, lf(18.5))} size={100} color={C.yellow} />
      <Label x={270} y={570} text="Extreme thermal energy shockwave" k={pop(f, lf(17.8))} size={24} color={C.white} />
    </Stage>
  );
};

const S5: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.orange} />
      <Ground color={C.brown} />
      <Big x={270} y={220} text="BOOM!" k={pop(f, lf(23.8))} size={64} color={C.red} />
      <Obj name="soundwave" x={270} y={430} w={260} loop="float" k={pop(f, lf(23.5))} />
    </Stage>
  );
};

const S6: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Stage3 color={C.purple} />
      <Confetti k={ramp(f, lf(31.0), lf(32.0))} n={30} seed={7} cy={300} />
      <LikeIcon x={110} y={190} k={pop(f, lf(28.7))} s={1.3} />
      <CommentIcon x={270} y={190} k={pop(f, lf(29.5))} s={1.3} />
      <FollowIcon x={430} y={190} k={pop(f, lf(30.2))} s={1.3} />
      <Big x={270} y={285} text="FOLLOW FOR MORE" k={pop(f, lf(30.8))} size={38} color={C.yellow} />
      <Crowd x={270} y={GROUND} n={2} s={0.7} gap={330} pose="cheer" face="laugh" colors={[C.yellow, C.teal]} />
      <Stick x={270} y={GROUND} s={1.05} pose="dance" face="laugh" talk={mouthOpen('host', t)} />
      <Heart x={475} y={365} k={pop(f, lf(31.5))} s={1} />
    </Stage>
  );
};

export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [
  { s: 0.0, e: 4.72, C: S0 },
  { s: 4.72, e: 7.59, C: S1 },
  { s: 7.59, e: 11.30, C: S2 },
  { s: 11.30, e: 17.20, C: S3 },
  { s: 17.20, e: 23.33, C: S4 },
  { s: 23.33, e: 28.50, C: S5 },
  { s: 28.50, e: 35.24, C: S6 },
];
