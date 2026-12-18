import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {BackgroundGrid} from '../components/BackgroundGrid';
import {PipelineBar} from '../components/PipelineBar';
import {SubtitleBar} from '../components/SubtitleBar';
import {THEME} from '../theme';

interface BrandSceneProps {
  caption: string;
}

const HOSTS = ['Antigravity', 'Claude Code', 'Cursor', 'Codex / Agent Skills'];

export const BrandScene: React.FC<BrandSceneProps> = ({caption}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const logoScale = spring({
    frame,
    fps,
    config: {damping: 12, stiffness: 120},
  });

  const pipelineFade = spring({
    frame: frame - 35,
    fps,
    config: {damping: 14, stiffness: 100},
  });

  return (
    <AbsoluteFill>
      <BackgroundGrid accentColor={THEME.cyan} />

      <div
        style={{
          position: 'relative',
          padding: '64px 96px',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
          gap: 38,
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 32,
            transform: `scale(${logoScale})`,
            opacity: logoScale,
          }}
        >
          {/* Embedded assets/logo.svg geometry */}
          <svg width="118" height="118" viewBox="0 0 128 128" fill="none">
            <rect
              x="14"
              y="14"
              width="100"
              height="100"
              rx="22"
              fill="#1E293B"
              stroke="#38BDF8"
              strokeWidth="4"
            />
            <path d="M36 42H92" stroke="#38BDF8" strokeWidth="6" strokeLinecap="round" />
            <path d="M36 64H78" stroke="#A78BFA" strokeWidth="6" strokeLinecap="round" />
            <path d="M36 86H64" stroke="#34D399" strokeWidth="6" strokeLinecap="round" />
            <path
              d="M74 84L82 92L96 74"
              stroke="#34D399"
              strokeWidth="6"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
          <div>
            <div
              style={{
                fontFamily: THEME.mono,
                fontSize: 22,
                color: THEME.cyan,
                marginBottom: 8,
              }}
            >
              OPEN-SOURCE AGENT SKILLS PLUGIN
            </div>
            <div
              style={{
                fontFamily: THEME.sans,
                fontSize: 64,
                fontWeight: 800,
                color: THEME.text,
                letterSpacing: '-0.02em',
              }}
            >
              spec-driven-dev
            </div>
          </div>
        </div>

        <div
          style={{
            fontFamily: THEME.sans,
            fontSize: 32,
            color: THEME.muted,
            maxWidth: 1320,
            lineHeight: 1.4,
          }}
        >
          From rough idea to traced, TDD-verified code—with{' '}
          <span style={{color: THEME.text, fontWeight: 700}}>human sign-off</span> and{' '}
          <span style={{color: THEME.emerald, fontWeight: 700}}>zero-dependency Python gates</span>{' '}
          at every step.
        </div>

        <div style={{display: 'flex', gap: 16, flexWrap: 'wrap'}}>
          {HOSTS.map((host, i) => {
            const p = spring({
              frame: frame - (18 + i * 8),
              fps,
              config: {damping: 12, stiffness: 130},
            });
            return (
              <div
                key={host}
                style={{
                  padding: '10px 22px',
                  borderRadius: 999,
                  backgroundColor: THEME.surface,
                  border: `1px solid ${THEME.borderBright}`,
                  color: THEME.text,
                  fontFamily: THEME.mono,
                  fontSize: 20,
                  transform: `translateY(${(1 - p) * 16}px)`,
                  opacity: p,
                }}
              >
                {host}
              </div>
            );
          })}
        </div>

        <div
          style={{
            opacity: pipelineFade,
            transform: `translateY(${(1 - pipelineFade) * 20}px)`,
          }}
        >
          <PipelineBar activeStage={1} />
        </div>
      </div>

      <SubtitleBar text={caption} />
    </AbsoluteFill>
  );
};
