import React from 'react';
import {Composition} from 'remotion';
import audioManifest from './data/audioManifest.json';
import {PromoComposition} from './PromoComposition';
import {VIDEO_HEIGHT, VIDEO_WIDTH} from './theme';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="SpecDrivenPromo"
      component={PromoComposition}
      durationInFrames={audioManifest.totalFrames}
      fps={audioManifest.fps}
      width={VIDEO_WIDTH}
      height={VIDEO_HEIGHT}
    />
  );
};
