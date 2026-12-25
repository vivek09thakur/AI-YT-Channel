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
      <Space f={f} />
      <Ground color={C.navy} />
      <Big x={270} y={170} text="DEADLY WEATHER?" k={pop(f, lf(0.6))} size={44} color={C.red} />
      <Planet x={410} y={380} r={55} color={C.purple} spin={0.2} stripes k={pop(f, lf(1.8))} />
      <Star x={80} y={220} s={1.1} seed={1} /><Star x={480} y={200} s={0.7} seed={2} color={C.pink} />
      <Walker from={[-40, GROUND]} to={[130, GROUND]} s0={0} s1={1.1} t={t} s={1.15} restAfter="think" face={t < 1.1 ? 'happy' : 'think'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S1: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.blue} y={420} />
      <Ground color={C.navy} />
      <Big x={330} y={235} text="WHICH PLANET?" k={pop(f, lf(5.8))} size={38} color={C.white} />
      <Planet x={410} y={400} r={55} color={C.purple} spin={0.2} stripes />
      <QMark x={240} y={410} k={pop(f, lf(7.0))} size={90} color={C.yellow} />
      <Stick x={130} y={GROUND} s={1.15} pose="think" then="shrug" at={lf(6.8)} face={t < 6.8 ? 'think' : 'wink'} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S2: React.FC<SP> = ({ t0, dur }) => {
  const { f, t } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.purple} />
      <Ground color={C.night} />
      <Confetti k={pop(f, 2)} n={40} seed={4} cy={380} />
      <Stamp x={270} y={200} text="HD 189733 b" k={pop(f, 3)} color={C.blue} rot={-6} />
      <Planet x={410} y={410} r={68} color={C.blue} spin={-0.5} k={pop(f, 0)} />
      <Check x={475} y={300} k={pop(f, 8)} />
      <Stick x={185 + shake(f, 0, 6)} y={GROUND} s={1.15} pose="cheer" face="laugh" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S3: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Space f={f} color={C.night} />
      <Earth x={270} y={300} r={90} k={pop(f, lf(14.6))} spin={0.2} />
      <Obj name="telescope" x={270} y={540} w={320} k={pop(f, lf(15.5))} loop="none" />
      <Label x={270} y={170} text="calm blue marble from afar" k={pop(f, lf(16.5))} size={28} color={C.white} />
    </Stage>
  );
};

const S4: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.navy} />
      <Ground color={C.blue} />
      <Planet x={360} y={400} r={75} color={C.blue} stripes spin={-1.5} k={pop(f, lf(20.6))} />
      <Arrow from={[480, 320]} to={[240, 320]} k={pop(f, lf(22.0))} color={C.yellow} width={8} curve={-20} />
      <Arrow from={[480, 420]} to={[240, 420]} k={pop(f, lf(22.5))} color={C.yellow} width={8} curve={-20} />
      <Label x={360} y={230} text="5,400 MPH" k={pop(f, lf(23.0))} size={36} color={C.yellow} />
      <Stick x={110} y={GROUND} s={1.1} pose="explain" face="surprised" talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S5: React.FC<SP> = ({ t0, dur }) => {
  const { f, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Space f={f} color={C.night} />
      <Planet x={270} y={450} r={80} color={C.blue} stripes spin={-2.0} k={pop(f, lf(25.8))} />
      <Obj name="glass-shard" x={270} y={200} w={260} k={pop(f, lf(27.0))} loop="float" />
      <Stamp x={270} y={330} text="GLASS RAIN!" k={pop(f, lf(28.5))} color={C.blue} rot={4} />
      <Label x={270} y={580} text="whipped sideways!" k={pop(f, lf(29.0))} size={28} color={C.white} />
    </Stage>
  );
};

const S6: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Stage3 color={C.purple} />
      <Confetti k={ramp(f, lf(33.5), lf(34.2))} n={30} seed={8} cy={300} />
      <LikeIcon x={110} y={190} k={pop(f, lf(31.6))} s={1.3} />
      <CommentIcon x={270} y={190} k={pop(f, lf(32.3))} s={1.3} />
      <FollowIcon x={430} y={190} k={pop(f, lf(33.0))} s={1.3} />
      <Big x={270} y={285} text="FOLLOW FOR MORE" k={pop(f, lf(33.5))} size={38} color={C.yellow} />
      <Crowd x={270} y={GROUND} n={2} s={0.7} gap={330} pose="cheer" face="laugh" colors={[C.yellow, C.blue]} />
      <Stick x={270} y={GROUND} s={1.05} pose="dance" face="laugh" talk={mouthOpen('host', t)} />
      <Heart x={475} y={365} k={pop(f, lf(34.0))} s={1} />
    </Stage>
  );
};

export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [
  { s: 0.0, e: 5.82, C: S0 },
  { s: 5.82, e: 9.47, C: S1 },
  { s: 9.47, e: 14.46, C: S2 },
  { s: 14.46, e: 20.43, C: S3 },
  { s: 20.43, e: 25.87, C: S4 },
  { s: 25.87, e: 31.45, C: S5 },
  { s: 31.45, e: 38.2, C: S6 },
];
