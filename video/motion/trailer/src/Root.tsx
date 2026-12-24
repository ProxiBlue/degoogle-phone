import React from 'react';
import {Composition} from 'remotion';
import {Trailer, TRAILER_SECONDS} from './Trailer';

export const Root: React.FC = () => (
  <Composition id="Trailer" component={Trailer} durationInFrames={TRAILER_SECONDS * 30} fps={30} width={1080} height={1920} />
);
