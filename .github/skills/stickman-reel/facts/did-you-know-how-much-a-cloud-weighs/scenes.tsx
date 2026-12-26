import React from 'react';
import { Stage } from './chrome';
import { C } from './theme';
import { SP, useT, sp, ramp, shake, Sky, Space, Stage3, GROUND, mouthOpen } from './kit';
import { Stick, Walker, Crowd } from './figures';
import { pop, Obj, Big, Label, Counter, QMark, Exclaim, Check, Heart, Arrow, Draw, Confetti, LikeIcon, FollowIcon, CommentIcon, Stamp } from './props';

const S0: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.sky} ground={C.green} />
      <Big x={270} y={170} text="EVER WONDERED?" k={pop(f, lf(0.6))} size={48} color={C.yellow} />
      <Obj name="cloud" x={400} y={350} w={240} k={pop(f, lf(1.6))} loop="float" />
      <Walker from={[-40, GROUND]} to={[130, GROUND]} s0={0} s1={1.1} t={t} s={1.15} restAfter="think" face={t < 1.1 ? 'happy' : 'think'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S1: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.blue} ground={C.lime} />
      <Big x={330} y={220} text="DO YOU KNOW?" k={pop(f, lf(5.7))} size={42} color={C.white} />
      <Obj name="cloud" x={410} y={380} w={260} k={pop(f, lf(6.2))} loop="float" />
      <QMark x={230} y={400} k={pop(f, lf(6.8))} size={90} color={C.yellow} />
      <Stick x={130} y={GROUND} s={1.15} pose="think" then="shrug" at={lf(7.0)} face={t < 7.0 ? 'think' : 'wink'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S2: React.FC<SP> = ({ t0, dur }) => {
  const { f, t } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.purple} ground={C.navy} />
      <Confetti k={pop(f, 2)} n={40} seed={3} cy={380} />
      <Stamp x={270} y={200} text="1 MILLION LBS!" k={pop(f, 3)} color={C.yellow} rot={-6} />
      <Obj name="cloud" x={380} y={410} w={280} k={pop(f, 0)} loop="pulse" />
      <Check x={475} y={300} k={pop(f, 8)} />
      <Stick x={170} y={GROUND} s={1.15} pose="cheer" face="laugh" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S3: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.cream} ground={C.orange} />
      <Big x={270} y={180} text="100 ELEPHANTS!" k={pop(f, lf(13.2))} size={44} color={C.red} />
      <Obj name="elephant" x={270} y={400} w={320} k={pop(f, lf(13.5))} loop="sway" />
    </Stage>
  );
};

const S4: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Space f={f} color={C.night} />
      <Obj name="cloud" x={270} y={380} w={320} k={pop(f, lf(17.6))} loop="float" />
      <Exclaim x={270} y={220} k={pop(f, lf(18.5))} size={110} color={C.yellow} />
      <Label x={270} y={560} text="How do they stay up?" k={pop(f, lf(19.5))} size={28} color={C.white} />
    </Stage>
  );
};

const S5: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.sky} ground={C.green} />
      <Obj name="droplets" x={270} y={390} w={300} k={pop(f, lf(22.4))} loop="pulse" />
      <Stamp x={270} y={180} text="TINY DROPS!" k={pop(f, lf(24.5))} color={C.blue} rot={6} />
    </Stage>
  );
};

const S6: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Stage3 color={C.purple} />
      <Confetti k={ramp(f, lf(30.0), lf(31.0))} n={30} seed={7} cy={300} />
      <LikeIcon x={110} y={190} k={pop(f, lf(27.6))} s={1.3} />
      <CommentIcon x={270} y={190} k={pop(f, lf(28.3))} s={1.3} />
      <FollowIcon x={430} y={190} k={pop(f, lf(29.0))} s={1.3} />
      <Big x={270} y={285} text="FOLLOW FOR MORE" k={pop(f, lf(29.5))} size={38} color={C.yellow} />
      <Crowd x={270} y={GROUND} n={2} s={0.7} gap={330} pose="cheer" face="laugh" colors={[C.yellow, C.teal]} />
      <Stick x={270} y={GROUND} s={1.05} pose="dance" face="laugh" talk={mouthOpen('host', t)} />
      <Heart x={475} y={365} k={pop(f, lf(30.0))} s={1} />
    </Stage>
  );
};

export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [
  { s: 0.0, e: 5.74, C: S0 },
  { s: 5.74, e: 9.34, C: S1 },
  { s: 9.34, e: 12.99, C: S2 },
  { s: 12.99, e: 17.39, C: S3 },
  { s: 17.39, e: 22.10, C: S4 },
  { s: 22.10, e: 27.44, C: S5 },
  { s: 27.44, e: 34.18, C: S6 },
];
