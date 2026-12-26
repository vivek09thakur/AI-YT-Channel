import React from 'react';
import { Composition } from 'remotion';
import { Video } from './Video';
import { Thumb } from './Thumb';
import { FPS, T } from './theme';
import { TOTAL } from './data';
// StoryVideo is the reel; Thumb is its poster, rendered as one still (pipeline/stick/make_thumb.py passes the props).
export const Root: React.FC = () => (
  <>
    <Composition id="StoryVideo" component={Video} durationInFrames={T(TOTAL)} fps={FPS} width={1080} height={1920} />
    <Composition id="Thumb" component={Thumb} durationInFrames={30} fps={FPS} width={1080} height={1920} defaultProps={{ lines: ['DID YOU', 'KNOW?'], mark: 2, obj: '', seed: 0 }} />
  </>
);