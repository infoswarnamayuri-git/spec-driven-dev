import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {BackgroundGrid} from '../components/BackgroundGrid';
import {GateBadge} from '../components/GateBadge';
import {PipelineBar} from '../components/PipelineBar';
import {SubtitleBar} from '../components/SubtitleBar';
import {TerminalWindow} from '../components/TerminalWindow';
import {THEME} from '../theme';

interface StageIdeaSceneProps {
  caption: string;
}

const STYLES = ['With recommendations', 'Open-ended', 'Hybrid'];

export const StageIdeaScene: React.FC<StageIdeaSceneProps> = ({caption}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const cardIn = spring({
    frame: frame - 35,
    fps,
    config: {damping: 13, stiffness: 110},
  });

  return (
    <AbsoluteFill>
      <BackgroundGrid accentColor={THEME.cyan} />

      <div
        style={{
          position: 'relative',
          padding: '44px 76px',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          gap: 28,
        }}
      >
        <PipelineBar activeStage={1} />

        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
          <div>
            <div style={{fontFamily: THEME.mono, fontSize: 19, color: THEME.cyan}}>
              STAGE 1 · DISCOVERY INTERVIEW
            </div>
            <div style={{fontFamily: THEME.sans, fontSize: 44, fontWeight: 800, color: THEME.text}}>
              PM / BA Interview → <span style={{color: THEME.cyan}}>docs/project-idea.md</span>
            </div>
          </div>
          <GateBadge label="Gate: READY_FOR_PRD" color={THEME.emerald} delay={175} />
        </div>

        <div style={{display: 'grid', gridTemplateColumns: '1.05fr 1fr', gap: 32, alignItems: 'stretch'}}>
          <TerminalWindow
            title="stage-1 — sdd-discover"
            command="/sdd-discover Reserve shared lab tools without conflicts."
            typeStart={6}
            charsPerFrame={1.8}
          >
            <div style={{display: 'flex', flexDirection: 'column', gap: 18}}>
              <div style={{fontFamily: THEME.sans, fontSize: 20, color: THEME.muted}}>
                1. Choose interview style:
              </div>
              <div style={{display: 'flex', gap: 12, flexWrap: 'wrap'}}>
                {STYLES.map((s, idx) => {
                  const active = idx === 2;
                  return (
                    <div
                      key={s}
                      style={{
                        padding: '8px 16px',
                        borderRadius: 8,
                        backgroundColor: active ? `${THEME.cyan}26` : THEME.surface,
                        border: `1.5px solid ${active ? THEME.cyan : THEME.border}`,
                        color: active ? THEME.cyan : THEME.muted,
                        fontFamily: THEME.mono,
                        fontSize: 17,
                        fontWeight: active ? 700 : 500,
                      }}
                    >
                      {active ? '● ' : '○ '}
                      {s}
                    </div>
                  );
                })}
              </div>
              <div
                style={{
                  padding: '16px 18px',
                  borderRadius: 10,
                  backgroundColor: THEME.surface,
                  borderLeft: `4px solid ${THEME.cyan}`,
                  fontFamily: THEME.sans,
                  fontSize: 20,
                  color: THEME.text,
                  lineHeight: 1.45,
                }}
              >
                <div style={{color: THEME.cyan, fontWeight: 700, marginBottom: 4}}>
                  One question at a time (Area 3 of 11):
                </div>
                &ldquo;Walk me through today&apos;s As-Is conflict flow—what happens when two labs book the same microscope?&rdquo;
              </div>
            </div>
          </TerminalWindow>

          <div
            style={{
              backgroundColor: THEME.panel,
              border: `1px solid ${THEME.borderBright}`,
              borderRadius: 16,
              padding: '26px 28px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              opacity: cardIn,
              transform: `translateY(${(1 - cardIn) * 24}px)`,
            }}
          >
            <div>
              <div style={{fontFamily: THEME.mono, fontSize: 18, color: THEME.violet, marginBottom: 12}}>
                §3 TO-BE USER JOURNEY (MERMAID)
              </div>
              <div
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: 10,
                  padding: '18px 16px',
                  borderRadius: 12,
                  backgroundColor: THEME.bgDeep,
                  border: `1px solid ${THEME.border}`,
                  fontFamily: THEME.mono,
                  fontSize: 18,
                  color: THEME.text,
                }}
              >
                <span style={{padding: '8px 12px', borderRadius: 8, backgroundColor: THEME.surface}}>
                  Member Pick Slot
                </span>
                <span style={{color: THEME.cyan}}>→</span>
                <span style={{padding: '8px 12px', borderRadius: 8, backgroundColor: THEME.surface}}>
                  Conflict Check
                </span>
                <span style={{color: THEME.cyan}}>→</span>
                <span style={{padding: '8px 12px', borderRadius: 8, backgroundColor: `${THEME.emerald}22`, color: THEME.emerald}}>
                  Confirmed
                </span>
              </div>
            </div>

            <div
              style={{
                padding: '18px 20px',
                borderRadius: 12,
                backgroundColor: THEME.bgDeep,
                border: `1px solid ${THEME.border}`,
                fontFamily: THEME.mono,
                fontSize: 18,
                lineHeight: 1.6,
              }}
            >
              <div style={{color: THEME.muted}}>## 11. Open questions</div>
              <div style={{color: frame > 140 ? THEME.emerald : THEME.amber}}>
                {frame > 140
                  ? 'None  # All 11 sections validated'
                  : '- [ ] Confirm max booking window (blocks /sdd-prd)'}
              </div>
              <div style={{color: THEME.cyan, marginTop: 8}}>
                $ python validate_project_idea.py docs/project-idea.md
              </div>
            </div>
          </div>
        </div>
      </div>

      <SubtitleBar text={caption} />
    </AbsoluteFill>
  );
};
