import React, { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { AbsoluteFill, continueRender, delayRender } from 'remotion';
import { C } from './theme';
import { Stage, isDark, useFonts } from './chrome';
import { Flat, Spot, Sky, Space, Room, Stage3, Ground, GROUND, O } from './kit';
import { Stick, Pose, Face } from './figures';
import { Obj, QMark, Star } from './props';

/* The poster of the reel (thumb.jpg: the cover on Instagram, the thumbnail on YouTube), drawn for the purpose instead
 of cut out of the video. A frame of the reel is either the intro, which says nothing by itself, or the answer, which
 gives the fact away before anyone has tapped.

 The reel's question on sticker blocks ("Which Food Never Goes Bad?", whole, so the cover says what is being asked),
 the host wondering, and next to it the thing the question is about (or a big question mark when the reel has no
 object that can be shown without giving the answer away). Everything that has to
 be read stays between 15 % and 85 % of the height: Instagram's profile grid shows only the middle of a cover.

 The backdrop is the reel's own: the background of the scene that shows that object (a night sky for a planet, a
 sky with clouds, a stage, a room), so the covers of a page differ the way the reels do. The first covers all stood
 on the same spotlight and only changed colour. That spotlight is still what a cover gets when the scene's
 background cannot be read.

 Rendered as a still by pipeline/stick/make_thumb.py, which passes the props:
   npx remotion still src/index.ts Thumb thumb.png --frame 12 --props=thumb-props.json
*/
/** A scene background as scenes.tsx wrote it: the kit component, its colours (a key of the palette C, or a hex
 colour), its switches (clouds, sun, dots, window), and the <Ground> next to it when the scene has one. */
export type Backdrop = {
  kind: 'Flat' | 'Spot' | 'Sky' | 'Space' | 'Room' | 'Stage3';
  colors: Record<string, string>;
  flags: Record<string, boolean>;
  floor: boolean;
  ground?: string;
};
export type ThumbProps = {
  lines: string[];   // the title, already broken into lines
  mark: number;      // which word of it (counted across the lines) is written in red; -1 = none
  obj: string;       // the drawn object (objects.ts) shown next to the host; '' = a big question mark
  seed: number;      // picks the host's pose (and the colours of the spotlight when there is no backdrop)
  scene?: Backdrop | null;
};

const LOOKS: { bg: string; floor: string; q: string }[] = [
  { bg: C.yellow, floor: C.orange, q: C.pink },
  { bg: C.sky, floor: C.blue, q: C.yellow },
  { bg: C.pink, floor: C.purple, q: C.yellow },
  { bg: C.teal, floor: C.navy, q: C.yellow },
  { bg: C.lime, floor: C.green, q: C.pink },
  { bg: C.orange, floor: C.brown, q: C.yellow },
];
const HOSTS: { pose: Pose; face: Face }[] = [
  { pose: 'shrug', face: 'surprised' },
  { pose: 'think', face: 'surprised' },
  { pose: 'explain', face: 'surprised' },
];
const DROP = 190;                                  // the poster's ground line lies this far under the reel's (y = 810)
const GROW = (GROUND + DROP) / GROUND;             // a kit background drawn this much larger has its ground line there
const BASE_OF: Record<Backdrop['kind'], string> = { Flat: C.paper, Spot: C.yellow, Sky: C.sky, Space: C.night, Room: C.cream, Stage3: C.purple };
const PALE = [C.yellow, C.cream, C.paper, C.lime, C.orange, C.white];   // a yellow question mark would be lost on these
const colour = (v?: string) => (v === undefined ? undefined : v.startsWith('#') ? v : (C as Record<string, string>)[v]);

/** The reel's own background, by the kit's own components. A prop the scene left out is left out here too. */
const Scenery: React.FC<{ scene: Backdrop }> = ({ scene }) => {
  const c = (k: string) => colour(scene.colors[k]);
  const on = (k: string) => scene.flags[k];
  const floor = scene.floor ? <Ground color={colour(scene.ground)} /> : null;
  switch (scene.kind) {
    case 'Sky': return <Sky f={0} sky={c('sky')} ground={c('ground')} clouds={on('clouds')} sun={on('sun')} />;
    case 'Space': return <><Space f={0} color={c('color')} />{floor}</>;
    case 'Room': return <Room wall={c('wall')} floor={c('floor')} window={on('window')} />;
    case 'Stage3': return <Stage3 color={c('color')} />;
    case 'Flat': return <><Flat color={c('color')} dots={on('dots')} />{floor}</>;
    default: return <><Spot color={c('color')} spot={c('spot')} />{floor}</>;
  }
};
const TITLE = { top: 148, w: 476, h: 272, cap: 0.92 };   // where the title stands (design px) and its largest scale
const BASE = 100;                                  // font size the title is laid out in before it is scaled to fit

export const Thumb: React.FC<ThumbProps> = ({ lines, mark, obj, seed, scene }) => {
  const ready = useFonts();
  const box = useRef<HTMLDivElement>(null);
  const [k, setK] = useState(0);
  const [held] = useState(() => delayRender('thumbnail title'));
  // the title is as large as its band allows: laid out at BASE, measured once the fonts are there, then scaled
  useLayoutEffect(() => {
    if (!ready || !box.current) return;
    setK(Math.min(TITLE.cap, TITLE.w / (box.current.offsetWidth + 16), TITLE.h / (box.current.offsetHeight + 14)));
  }, [ready]);
  useEffect(() => { if (k > 0) continueRender(held); }, [k, held]);

  const look = LOOKS[Math.abs(Math.round(seed)) % LOOKS.length];
  const host = HOSTS[Math.abs(Math.round(seed)) % HOSTS.length];
  const base = scene ? colour(scene.colors.sky ?? scene.colors.color ?? scene.colors.wall) ?? BASE_OF[scene.kind] : look.bg;
  const q = scene ? (PALE.includes(base) ? C.pink : C.yellow) : look.q;
  let n = 0;
  const rows = lines.map((line) => line.split(' ').filter(Boolean).map((w) => ({ w, red: n++ === mark })));
  return (
    <AbsoluteFill style={{ background: base }}>
      {/* the figures are drawn in white on a dark backdrop; Stage cannot read that off a backdrop inside a group */}
      <Stage dur={30} push={0} dark={isDark(base)}>
        {scene
          ? <g transform={`translate(270,0) scale(${GROW}) translate(-270,0)`}><Scenery scene={scene} /></g>
          : <>
            <Spot color={look.bg} y={560} />
            <rect y={GROUND + DROP} width={540} height={960 - GROUND - DROP} fill={look.floor} />
            <line x1={0} y1={GROUND + DROP} x2={540} y2={GROUND + DROP} stroke={O} strokeWidth={5} />
          </>}
        <g transform={`translate(0,${DROP})`}>
          {obj
            ? <><Obj name={obj} x={382} y={436} w={286} loop="none" /><QMark x={492} y={282} size={104} color={q} bounce={false} /></>
            : <QMark x={380} y={420} size={340} color={q} bounce={false} />}
          <Star x={292} y={300} s={0.8} color={C.white} twinkle={false} />
          <Star x={38} y={262} s={0.6} color={C.white} twinkle={false} />
          <Stick x={140} y={GROUND} s={1.25} pose={host.pose} face={host.face} still />
        </g>
      </Stage>
      <AbsoluteFill>
        <div style={{ width: 540, height: 960, transform: 'scale(2)', transformOrigin: '0 0', position: 'relative' }}>
          <div style={{ position: 'absolute', left: 0, top: TITLE.top, width: 540, height: TITLE.h, display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
            <div ref={box} style={{ flex: 'none', display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `scale(${k || 0.4})`, transformOrigin: '50% 50%' }}>
              {rows.map((row, i) => (
                <div key={i} style={{ position: 'relative', zIndex: i + 1, marginTop: i ? -16 : 0, padding: '0 30px 8px', background: C.white, border: `8px solid ${C.ink}`, borderRadius: 28, boxShadow: `11px 11px 0 ${C.ink}`, transform: `rotate(${i % 2 ? 1.6 : -2.2}deg)`, fontFamily: 'Baloo', fontWeight: 800, fontSize: BASE, lineHeight: 1.12, color: C.ink, whiteSpace: 'nowrap' }}>
                  {row.map(({ w, red }, j) => <span key={j} style={{ color: red ? C.red : C.ink }}>{j ? ' ' : ''}{w}</span>)}
                </div>
              ))}
            </div>
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
