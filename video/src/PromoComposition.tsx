import React from 'react';
import {Audio, Sequence, staticFile} from 'remotion';
import {linearTiming, TransitionSeries} from '@remotion/transitions';
import {fade} from '@remotion/transitions/fade';
import {slide} from '@remotion/transitions/slide';
import audioManifest from './data/audioManifest.json';
import {BrandScene} from './scenes/BrandScene';
import {CtaScene} from './scenes/CtaScene';
import {HookScene} from './scenes/HookScene';
import {StageArchScene} from './scenes/StageArchScene';
import {StageIdeaScene} from './scenes/StageIdeaScene';
import {StageMilestoneScene} from './scenes/StageMilestoneScene';
import {StagePrdScene} from './scenes/StagePrdScene';
import {StageReviewScene} from './scenes/StageReviewScene';

const SCENE_ORDER = [
  'hook',
  'brand',
  'idea',
  'prd',
  'arch',
  'milestone',
  'review',
  'cta',
] as const;

type SceneId = (typeof SCENE_ORDER)[number];

const renderSceneContent = (id: SceneId, caption: string) => {
  switch (id) {
    case 'hook':
      return <HookScene caption={caption} />;
    case 'brand':
      return <BrandScene caption={caption} />;
    case 'idea':
      return <StageIdeaScene caption={caption} />;
    case 'prd':
      return <StagePrdScene caption={caption} />;
    case 'arch':
      return <StageArchScene caption={caption} />;
    case 'milestone':
      return <StageMilestoneScene caption={caption} />;
    case 'review':
      return <StageReviewScene caption={caption} />;
    case 'cta':
      return <CtaScene caption={caption} />;
  }
};

export const PromoComposition: React.FC = () => {
  const transitionFrames = audioManifest.transitionFrames;

  return (
    <TransitionSeries>
      {SCENE_ORDER.map((id, idx) => {
        const meta = audioManifest.scenes[id];
        const isLast = idx === SCENE_ORDER.length - 1;
        const presentation =
          id === 'brand' || id === 'cta'
            ? fade()
            : slide({direction: 'from-right'});

        return (
          <React.Fragment key={id}>
            <TransitionSeries.Sequence durationInFrames={meta.durationInFrames}>
              {renderSceneContent(id, meta.caption)}
              <Sequence from={6} layout="none">
                <Audio src={staticFile(meta.audioFile)} />
              </Sequence>
            </TransitionSeries.Sequence>
            {!isLast && (
              <TransitionSeries.Transition
                presentation={presentation}
                timing={linearTiming({durationInFrames: transitionFrames})}
              />
            )}
          </React.Fragment>
        );
      })}
    </TransitionSeries>
  );
};
