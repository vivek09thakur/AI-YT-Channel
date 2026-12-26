import React from 'react';
import { Stage } from './chrome';
import { C } from './theme';
import { SP, useT, sp, ramp, shake, Flat, Spot, Sky, Space, Stage3, Ground, GROUND, mouthOpen } from './kit';
import { Stick, Walker, Crowd } from './figures';
import { pop, Obj, Big, Label, Counter, QMark, Exclaim, Check, Heart, Star, Arrow, Draw, Confetti, LikeIcon, FollowIcon, CommentIcon, Stamp } from './props';

const S0: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.sky} ground={C.green} sun />
      <Big x={270} y={170} text="BODY MECHANISM" k={pop(f, lf(0.6))} size={44} color={C.yellow} />
      <Obj name="horse" x={400} y={450} w={260} k={pop(f, lf(1.5))} loop="float" />
      <Walker from={[-40, GROUND]} to={[130, GROUND]} s0={0} s1={1.1} t={t} s={1.15} restAfter="explain" face="happy" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S1: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.yellow} y={420} />
      <Ground color={C.orange} />
      <Big x={320} y={235} text="HOW DO THEY REST?" k={pop(f, lf(4.8))} size={36} color={C.white} />
      <Obj name="horse" x={400} y={460} w={260} k={pop(f, lf(5.2))} loop="sway" />
      <QMark x={230} y={420} k={pop(f, lf(5.8))} size={90} color={C.pink} />
      <Stick x={120} y={GROUND} s={1.15} pose="think" then="shrug" at={lf(6.2)} face={t < 6.2 ? 'think' : 'wink'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S2: React.FC<SP> = ({ t0, dur }) => {
  const { f, t } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.pink} />
      <Ground color={C.purple} />
      <Confetti k={pop(f, 2)} n={40} seed={3} cy={380} />
      <Stamp x={270} y={200} text="STAY APPARATUS!" k={pop(f, 8.8)} color={C.red} rot={-6} />
      <Obj name="horse" x={390} y={430} w={280} k={pop(f, 8.8)} loop="pulse" />
      <Check x={475} y={300} k={pop(f, 9.5)} />
      <Stick x={160} y={GROUND} s={1.15} pose="cheer" face="laugh" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S3: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.cream} />
      <Ground color={C.brown} />
      <Obj name="tendon" x={270} y={390} w={300} k={pop(f, lf(12.8))} loop="float" />
      <Arrow from={[200, 310]} to={[340, 310]} k={pop(f, lf(14.0))} color={C.red} />
      <Label x={270} y={585} text="locks leg joints in place" k={pop(f, lf(14.5))} size={28} color={C.ink} />
    </Stage>
  );
};

const S4: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.night} ground={C.navy} clouds={false} sun={false} />
      <Obj name="sleeping-horse" x={380} y={420} w={290} k={pop(f, lf(17.6))} loop="sway" />
      <Label x={380} y={580} text="sleeping upright safely" k={pop(f, lf(19.0))} size={26} color={C.white} />
      <Stick x={120} y={GROUND} s={1.15} pose="explain" face="happy" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S5: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.teal} />
      <Ground color={C.green} />
      <Obj name="lying-horse" x={380} y={450} w={290} k={pop(f, lf(23.2))} loop="float" />
      <Label x={380} y={590} text="deep REM sleep on the ground" k={pop(f, lf(24.0))} size={25} color={C.ink} />
      <Stick x={120} y={GROUND} s={1.1} pose="pointup" face="surprised" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S6: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Stage3 color={C.purple} />
      <Confetti k={ramp(f, lf(29.5), lf(30.4))} n={30} seed={7} cy={300} />
      <LikeIcon x={110} y={190} k={pop(f, lf(27.1))} s={1.3} />
      <CommentIcon x={270} y={190} k={pop(f, lf(27.8))} s={1.3} />
      <FollowIcon x={430} y={190} k={pop(f, lf(28.5))} s={1.3} />
      <Big x={270} y={285} text="FOLLOW FOR MORE" k={pop(f, lf(29.0))} size={38} color={C.yellow} />
      <Crowd x={270} y={GROUND} n={2} s={0.7} gap={330} pose="cheer" face="laugh" colors={[C.yellow, C.teal]} />
      <Stick x={270} y={GROUND} s={1.05} pose="dance" face="laugh" talk={mouthOpen('host', t)} />
      <Heart x={475} y={365} k={pop(f, lf(29.6))} s={1} />
    </Stage>
  );
};

export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [
  { s: 0.0, e: 4.80, C: S0 },
  { s: 4.80, e: 8.82, C: S1 },
  { s: 8.82, e: 12.54, C: S2 },
  { s: 12.54, e: 17.46, C: S3 },
  { s: 17.46, e: 23.00, C: S4 },
  { s: 23.00, e: 26.93, C: S5 },
  { s: 26.93, e: 33.67, C: S6 },
];
