import React from 'react';
import { Stage } from './chrome';
import { C } from './theme';
import { SP, useT, sp, ramp, shake, Flat, Spot, Sky, Stage3, Ground, GROUND, mouthOpen } from './kit';
import { Stick, Crowd } from './figures';
import { pop, Big, Label, Counter, QMark, Exclaim, Check, Heart, Star, Arrow, Draw, Card, Confetti, LikeIcon, FollowIcon, CommentIcon, Stamp } from './props';

const S0: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  const x = 40 + 120 * ramp(f, 0, 18);
  return (
    <Stage dur={dur}>
      <Flat color={C.cream} />
      <Ground color={C.green} />
      <Big x={270} y={170} text="DID YOU KNOW?" k={pop(f, lf(0.6))} size={52} color={C.yellow} />
      <Card x={170} y={280} w={90} h={100} k={pop(f, lf(1.5))} color={C.sky} title="PRINT">
        <text x={45} y={75} textAnchor="middle" fontFamily="Baloo" fontWeight={800} fontSize={32} fill={C.ink}>?</text>
      </Card>
      <Card x={280} y={280} w={90} h={100} k={pop(f, lf(2.0))} color={C.pink} title="ANIMAL">
        <text x={45} y={75} textAnchor="middle" fontFamily="Baloo" fontWeight={800} fontSize={32} fill={C.ink}>?</text>
      </Card>
      <QMark x={390} y={320} k={pop(f, lf(2.5))} size={90} color={C.orange} />
      <Stick x={x} y={GROUND} s={1.05} pose={f < 18 ? 'run' : 'think'} face={f < 18 ? 'happy' : 'think'} shirt={C.blue} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S1: React.FC<SP> = ({ t0, dur }) => {
  const { f, t } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.pink} />
      <Ground color={C.purple} />
      <Confetti k={pop(f, 2)} n={40} seed={3} cy={380} />
      <Stick x={270 + shake(f, 0, 6)} y={GROUND} s={1.1} pose="cheer" face="laugh" shirt={C.blue} talk={mouthOpen('host', t)} />
      <Stamp x={270} y={230} text="KOALA!" k={pop(f, 2)} color={C.red} rot={-6} />
      <Check x={450} y={170} k={pop(f, 5)} s={1.3} />
    </Stage>
  );
};

const S2: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Flat color={C.sky} />
      <Ground color={C.green} />
      <Card x={90} y={220} w={150} h={160} k={pop(f, lf(7.2))} color={C.white} title="HUMAN">
        <path d="M45 60 Q65 60 75 75 T105 75" fill="none" stroke={C.outline} strokeWidth={4} strokeLinecap="round" />
        <path d="M35 85 Q55 85 65 100 T95 100" fill="none" stroke={C.outline} strokeWidth={4} strokeLinecap="round" />
      </Card>
      <Card x={300} y={220} w={150} h={160} k={pop(f, lf(8.0))} color={C.white} title="KOALA">
        <path d="M45 60 Q65 60 75 75 T105 75" fill="none" stroke={C.outline} strokeWidth={4} strokeLinecap="round" />
        <path d="M35 85 Q55 85 65 100 T95 100" fill="none" stroke={C.outline} strokeWidth={4} strokeLinecap="round" />
      </Card>
      <circle cx={270} cy={300} r={55} fill="none" stroke={C.red} strokeWidth={8} opacity={0.8} />
      <Stick x={270} y={GROUND} s={1} pose="explain" face="surprised" shirt={C.blue} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S3: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Sky f={f} sky={C.night} ground={C.brown} clouds={false} sun={false} />
      <g transform="translate(270,320)">
        <rect x={-30} y={-80} width={60} height={200} rx={12} fill={C.green} stroke={C.outline} strokeWidth={4} />
      </g>
      <Stick x={160} y={GROUND} s={0.95} pose="jump" face="happy" shirt={C.blue} talk={mouthOpen('host', t)} />
      <Label x={270} y={160} text="EUCALYPTUS GRIP" k={pop(f, lf(15.2))} size={28} color={C.yellow} />
      <Star x={100} y={120} s={1} seed={4} /><Star x={440} y={150} s={0.8} seed={5} />
    </Stage>
  );
};

const S4: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Spot color={C.yellow} />
      <Ground color={C.orange} />
      <Big x={270} y={220} text="EVOLUTION" k={pop(f, lf(22.6))} size={44} color={C.red} />
      <Label x={270} y={310} text="Independent development" k={pop(f, lf(23.5))} size={24} />
      <Arrow from={[150, 420]} to={[390, 420]} k={pop(f, lf(25.0))} color={C.ink} width={6} />
      <Stick x={270} y={GROUND} s={1} pose="explain" face="neutral" shirt={C.blue} talk={mouthOpen('host', t)} />
    </Stage>
  );
};

const S5: React.FC<SP> = ({ t0, dur }) => {
  const { f, t, lf } = useT(t0);
  return (
    <Stage dur={dur}>
      <Stage3 color={C.purple} />
      <Confetti k={ramp(f, lf(32.1), lf(33.0))} n={30} seed={7} cy={300} />
      <LikeIcon x={110} y={190} k={pop(f, lf(30.5))} s={1.3} />
      <CommentIcon x={270} y={190} k={pop(f, lf(31.2))} s={1.3} />
      <FollowIcon x={430} y={190} k={pop(f, lf(32.1))} s={1.3} />
      <Big x={270} y={275} text="FOLLOW FOR MORE" k={pop(f, lf(32.5))} size={38} color={C.yellow} />
      <Crowd x={270} y={GROUND} n={3} s={0.55} gap={120} pose="cheer" face="laugh" shirts={[C.red, C.green, C.pink]} />
      <Stick x={270} y={GROUND} s={0.9} pose="dance" face="laugh" shirt={C.blue} talk={mouthOpen('host', t)} />
      <Heart x={460} y={400} k={pop(f, lf(33.2))} s={1.1} />
    </Stage>
  );
};

export const SCENES: { s: number; e: number; C: React.FC<SP> }[] = [
  { s: 0.00, e: 4.93, C: S0 },
  { s: 4.93, e: 6.91, C: S1 },
  { s: 6.91, e: 14.95, C: S2 },
  { s: 14.95, e: 22.38, C: S3 },
  { s: 22.38, e: 30.33, C: S4 },
  { s: 30.33, e: 37.08, C: S5 },
];
