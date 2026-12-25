import React from 'react';
import { Stage } from './chrome';
import { C } from './theme';
import { SP, useT, sp, ramp, shake, Flat, Spot, Sky, Space, Stage3, Ground, GROUND, mouthOpen } from './kit';
import { Stick, Walker, Crowd } from './figures';
import { pop, Obj, Big, Label, Counter, QMark, Exclaim, Check, Heart, Star, Arrow, Draw, Earth, Clock, Bars, Sign, Confetti, LikeIcon, FollowIcon, CommentIcon, Stamp } from './props';

const S0: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Space f={f} />
      <Ground color={C.navy} />
      <Big x={270} y={170} text="TIME ZONES?" k={pop(f, lf(0.6))} size={48} color={C.yellow} />
      <Clock x={410} y={380} r={65} k={pop(f, lf(1.5))} speed={8} />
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
      <Big x={320} y={210} text="WHICH COUNTRY?" k={pop(f, lf(4.9))} size={38} color={C.white} />
      <QMark x={420} y={420} k={pop(f, lf(5.8))} size={90} color={C.pink} />
      <Stick x={130} y={GROUND} s={1.15} pose="think" then="shrug" at={lf(6.2)} face={t < 6.2 ? 'think' : 'wink'} talk={mouthOpen('host', t)} />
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
      <Stamp x={270} y={200} text="FRANCE!" k={pop(f, 3)} color={C.red} rot={-8} />
      <Obj name="france-map" x={400} y={410} w={260} k={pop(f, 0)} loop="float" />
      <Check x={475} y={300} k={pop(f, 8)} />
      <Stick x={150} y={GROUND} s={1.15} pose="cheer" face="laugh" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S3: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.paper} />
      <Ground color={C.green} />
      <Obj name="globe" x={380} y={390} w={300} k={pop(f, lf(11.6))} loop="spin" />
      <Counter x={380} y={550} to={12} k={pop(f, lf(14.0))} size={50} color={C.blue} suffix=" Zones" />
      <Stick x={130} y={GROUND} s={1.1} pose="pointup" face="happy" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S4: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.sky} ground={C.blue} />
      <Obj name="island" x={270} y={360} w={280} k={pop(f, lf(19.1))} loop="float" />
      <Label x={270} y={570} text="Pacific to Caribbean" k={pop(f, lf(21.0))} size={26} color={C.white} />
    </Stage>
  );
};

const S5: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.cream} />
      <Ground color={C.brown} />
      <Bars x={380} y={560} values={[12, 11, 6]} labels={['FRANCE', 'RUSSIA', 'USA']} k={pop(f, lf(25.3))} w={80} h={240} colors={[C.red, C.blue, C.green]} gap={25} />
      <Stick x={120} y={GROUND} s={1.1} pose="explain" face="surprised" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S6: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Stage3 color={C.purple} />
      <Confetti k={ramp(f, lf(32.0), lf(32.8))} n={30} seed={7} cy={300} />
      <LikeIcon x={110} y={190} k={pop(f, lf(30.2))} s={1.3} />
      <CommentIcon x={270} y={190} k={pop(f, lf(30.8))} s={1.3} />
      <FollowIcon x={430} y={190} k={pop(f, lf(31.4))} s={1.3} />
      <Big x={270} y={285} text="FOLLOW FOR MORE" k={pop(f, lf(32.0))} size={38} color={C.yellow} />
      <Crowd x={270} y={GROUND} n={2} s={0.7} gap={330} pose="cheer" face="laugh" colors={[C.yellow, C.teal]} />
      <Stick x={270} y={GROUND} s={1.05} pose="dance" face="laugh" talk={mouthOpen('host', t)} />
      <Heart x={475} y={365} k={pop(f, lf(32.5))} s={1} />
    </Stage>
  );
};

export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [
  { s: 0.0, e: 4.94, C: S0 },
  { s: 4.94, e: 8.78, C: S1 },
  { s: 8.78, e: 11.66, C: S2 },
  { s: 11.66, e: 19.14, C: S3 },
  { s: 19.14, e: 25.29, C: S4 },
  { s: 25.29, e: 30.01, C: S5 },
  { s: 30.01, e: 36.75, C: S6 },
];
