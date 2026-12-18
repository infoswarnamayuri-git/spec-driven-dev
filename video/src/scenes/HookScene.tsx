import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {BackgroundGrid} from '../components/BackgroundGrid';
import {SubtitleBar} from '../components/SubtitleBar';
import {TerminalWindow} from '../components/TerminalWindow';
import {THEME} from '../theme';

interface HookSceneProps {
  caption: string;
}

const DRIFT_ITEMS = [
  {title: 'Silent Assumptions', detail: 'Guessed auth rules, retention & edge cases'},
  {title: 'Dependency Drift', detail: 'Unapproved npm / pip packages added silently'},
  {title: 'Untestable Code', detail: 'Zero FR-# traceability & stale check claims'},
];

export const HookScene: React.FC<HookSceneProps> = ({caption}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const headlinePop = spring({
    frame,
    fps,
    config: {damping: 14, stiffness: 120},
  });

  const sweepX = interpolate(frame, [235, 280], [-1920, 1920], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill>
      <BackgroundGrid accentColor={THEME.rose} />

      <div
        style={{
          position: 'relative',
          padding: '64px 96px',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          gap: 36,
        }}
      >
        <div
          style={{
            transform: `translateY(${(1 - headlinePop) * 24}px)`,
            opacity: headlinePop,
          }}
        >
          <div
            style={{
              fontFamily: THEME.mono,
              fontSize: 20,
              color: THEME.rose,
              letterSpacing: '0.1em',
              textTransform: 'uppercase',
              marginBottom: 10,
            }}
          >
            The Prompt-to-Code Trap
          </div>
          <div
            style={{
              fontFamily: THEME.sans,
              fontSize: 54,
              fontWeight: 800,
              color: THEME.text,
              lineHeight: 1.15,
            }}
          >
            One vague prompt. Three predictable failures.
          </div>
        </div>

        <div style={{display: 'grid', gridTemplateColumns: '1.05fr 1fr', gap: 40, alignItems: 'center'}}>
          <TerminalWindow
            title="unreviewed-prompt"
            command='Build me a booking web app for shared labs.'
            typeStart={6}
            charsPerFrame={1.6}
          >
            <div style={{fontFamily: THEME.mono, fontSize: 20, color: THEME.rose, lineHeight: 1.6}}>
              <div>✗ Generating 14 files without PRD or ADRs...</div>
              <div style={{color: THEME.amber}}>! Installing 9 unapproved packages...</div>
              <div style={{color: THEME.muted}}>? Error handling &amp; authz assumed silently</div>
            </div>
          </TerminalWindow>

          <div style={{display: 'flex', flexDirection: 'column', gap: 20}}>
            {DRIFT_ITEMS.map((item, idx) => {
              const delay = 45 + idx * 24;
              const p = spring({
                frame: frame - delay,
                fps,
                config: {damping: 12, stiffness: 120},
              });
              return (
                <div
                  key={item.title}
                  style={{
                    padding: '22px 26px',
                    borderRadius: 14,
                    backgroundColor: `${THEME.rose}14`,
                    border: `1.5px solid ${THEME.rose}66`,
                    transform: `translateX(${(1 - p) * 60}px)`,
                    opacity: p,
                  }}
                >
                  <div
                    style={{
                      fontFamily: THEME.sans,
                      fontSize: 26,
                      fontWeight: 700,
                      color: THEME.rose,
                      marginBottom: 6,
                    }}
                  >
                    ✕ {item.title}
                  </div>
                  <div style={{fontFamily: THEME.sans, fontSize: 20, color: THEME.text}}>
                    {item.detail}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Cyan gate sweep */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          bottom: 0,
          left: sweepX,
          width: 14,
          background: `linear-gradient(180deg, ${THEME.cyan}, ${THEME.emerald})`,
          boxShadow: `0 0 60px 18px ${THEME.cyan}99`,
        }}
      />

      <SubtitleBar text={caption} />
    </AbsoluteFill>
  );
};
