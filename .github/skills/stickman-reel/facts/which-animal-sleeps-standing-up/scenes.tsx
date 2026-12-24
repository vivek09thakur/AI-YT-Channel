import React from 'react';
import { Stage } from './chrome';
import { C } from './theme';
import { SP, useT, ramp, Sky, Ground, GROUND, mouthOpen } from './kit';
import { Stick, Walker, Crowd } from './figures';
import { pop, Obj, Big, Label, Counter, QMark, Exclaim, Check, Heart, Confetti, LikeIcon, FollowIcon, CommentIcon, Stamp } from './props';

const S0: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.sky} ground={C.green} sun />
      <Big x={270} y={180} text="ANIMAL REST" k={pop(f, lf(0.6))} size={50} color={C.yellow} />
      <Walker from={[-40, GROUND]} to={[130, GROUND]} s0={0} s1={1.1} t={t} s={1.15} restAfter="think" face="think" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S1: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.yellow} ground={C.orange} sun={false} />
      <Big x={300} y={200} text="SLEEPING UP?" k={pop(f, lf(4.3))} size={44} color={C.white} />
      <QMark x={420} y={380} k={pop(f, lf(5.8))} size={90} color={C.pink} />
      <Stick x={130} y={GROUND} s={1.15} pose="think" then="shrug" at={lf(5.8)} face={t < 5.8 ? 'think' : 'wink'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S2: React.FC<SP> = ({ t0, dur }) => {
  const { f, t } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.pink} ground={C.purple} sun={false} />
      <Confetti k={pop(f, 2)} n={35} seed={3} cy={380} />
      <Stamp x={270} y={190} text="HORSE!" k={pop(f, 2)} color={C.red} rot={-6} />
      <Obj name="horse" x={380} y={420} w={280} k={pop(f, 0)} loop="float" />
      <Check x={450} y={290} k={pop(f, 6)} />
      <Stick x={140} y={GROUND} s={1.15} pose="cheer" face="laugh" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S3: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.sky} ground={C.green} sun />
      <Obj name="horse" x={270} y={390} w={320} k={pop(f, lf(10.5))} loop="pulse" />
      <Label x={270} y={560} text="Stay apparatus in legs" k={pop(f, lf(12.0))} size={26} color={C.ink} />
    </Stage>
  );
};

const S4: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.cream} ground={C.brown} sun={false} />
      <Obj name="horse" x={350} y={410} w={280} k={pop(f, lf(16.0))} loop="none" />
      <Exclaim x={450} y={280} k={pop(f, lf(17.5))} size={90} color={C.red} />
      <Stick x={120} y={GROUND} s={1.1} pose="explain" face="happy" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S5: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.night} ground={C.navy} sun={false} />
      <Obj name="sleeping-horse" x={270} y={430} w={320} k={pop(f, lf(21.8))} loop="float" />
      <Counter x={270} y={230} to={15} k={ramp(f, lf(22.0), lf(24.0))} size={70} suffix=" min" color={C.yellow} />
      <Label x={270} y={280} text="occasional deep sleep" k={pop(f, lf(23.0))} size={24} color={C.white} />
    </Stage>
  );
};

const S6: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Ground color={C.purple} />
      <LikeIcon x={110} y={190} k={pop(f, lf(27.5))} s={1.3} />
      <CommentIcon x={270} y={190} k={pop(f, lf(28.2))} s={1.3} />
      <FollowIcon x={430} y={190} k={pop(f, lf(28.9))} s={1.3} />
      <Big x={270} y={285} text="FOLLOW FOR MORE" k={pop(f, lf(29.2))} size={38} color={C.yellow} />
      <Crowd x={270} y={GROUND} n={2} s={0.7} gap={330} pose="cheer" face="laugh" colors={[C.yellow, C.teal]} />
      <Stick x={270} y={GROUND} s={1.05} pose="dance" face="laugh" talk={mouthOpen('host', t)} />
      <Heart x={475} y={365} k={pop(f, lf(29.8))} s={1} />
    </Stage>
  );
};

export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [
  { s: 0.0, e: 4.29, C: S0 },
  { s: 4.29, e: 8.49, C: S1 },
  { s: 8.49, e: 10.43, C: S2 },
  { s: 10.43, e: 15.92, C: S3 },
  { s: 15.92, e: 21.60, C: S4 },
  { s: 21.60, e: 27.23, C: S5 },
  { s: 27.23, e: 33.98, C: S6 },
];
