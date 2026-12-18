import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {BackgroundGrid} from '../components/BackgroundGrid';
import {GateBadge} from '../components/GateBadge';
import {PipelineBar} from '../components/PipelineBar';
import {SubtitleBar} from '../components/SubtitleBar';
import {TerminalWindow} from '../components/TerminalWindow';
import {THEME} from '../theme';

interface StagePrdSceneProps {
  caption: string;
}

export const StagePrdScene: React.FC<StagePrdSceneProps> = ({caption}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const panelIn = spring({
    frame: frame - 30,
    fps,
    config: {damping: 13, stiffness: 110},
  });

  const goldfishIn = spring({
    frame: frame - 140,
    fps,
    config: {damping: 12, stiffness: 130},
  });

  return (
    <AbsoluteFill>
      <BackgroundGrid accentColor={THEME.violet} />

      <div
        style={{
          position: 'relative',
          padding: '44px 76px',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          gap: 26,
        }}
      >
        <PipelineBar activeStage={2} />

        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
          <div>
            <div style={{fontFamily: THEME.mono, fontSize: 19, color: THEME.violet}}>
              STAGE 2 · STRICTLY SOURCED REQUIREMENTS
            </div>
            <div style={{fontFamily: THEME.sans, fontSize: 44, fontWeight: 800, color: THEME.text}}>
              Traceable IDs &amp; Slices → <span style={{color: THEME.violet}}>docs/prd.md</span>
            </div>
          </div>
          <GateBadge label="READY_FOR_ARCHITECTURE" color={THEME.emerald} delay={210} />
        </div>

        <div style={{display: 'grid', gridTemplateColumns: '1fr 1.05fr', gap: 32}}>
          <TerminalWindow
            title="stage-2 — sdd-prd"
            command="/sdd-prd"
            typeStart={6}
            charsPerFrame={1.5}
          >
            <div style={{display: 'flex', flexDirection: 'column', gap: 14, fontFamily: THEME.mono, fontSize: 18}}>
              <div style={{color: THEME.emerald}}>✓ Source: docs/project-idea.md ONLY (anti-weeds)</div>
              <div style={{color: THEME.text}}>
                - <strong style={{color: THEME.cyan}}>FR-1</strong> [Must] [M1] [US-1]: Reject overlapping slot bookings with HTTP 409.
              </div>
              <div style={{color: THEME.text}}>
                - <strong style={{color: THEME.violet}}>NFR-1</strong> (Performance): Conflict check p95 &le; 200 ms.
              </div>
              <div style={{color: THEME.muted}}>
                - <strong style={{color: THEME.emerald}}>AC-1.1</strong> (FR-1): Given booked slot, When submitted, Then return 409.
              </div>
              <div style={{color: THEME.amber, marginTop: 4}}>
                ✓ Non-Happy-Path Check: Empty · Error · Offline · 401/403 · Boundary
              </div>
            </div>
          </TerminalWindow>

          <div style={{display: 'flex', flexDirection: 'column', gap: 20, opacity: panelIn}}>
            <div
              style={{
                backgroundColor: THEME.panel,
                border: `1px solid ${THEME.borderBright}`,
                borderRadius: 16,
                padding: '22px 26px',
              }}
            >
              <div style={{fontFamily: THEME.mono, fontSize: 18, color: THEME.cyan, marginBottom: 12}}>
                §11 THIN VERTICAL MILESTONES (NOT HORIZONTAL LAYERS)
              </div>
              <div style={{display: 'flex', flexDirection: 'column', gap: 10, fontFamily: THEME.mono, fontSize: 18}}>
                <div style={{padding: '10px 14px', borderRadius: 8, backgroundColor: THEME.bgDeep, color: THEME.text}}>
                  <span style={{color: THEME.emerald, fontWeight: 700}}>M1 — Core Booking:</span> Covers FR-1, FR-2, NFR-1
                </div>
                <div style={{padding: '10px 14px', borderRadius: 8, backgroundColor: THEME.bgDeep, color: THEME.muted}}>
                  <span style={{color: THEME.violet, fontWeight: 700}}>M2 — Lab Admin Approval:</span> Covers FR-3, FR-4
                </div>
              </div>
            </div>

            <div
              style={{
                backgroundColor: `${THEME.amber}14`,
                border: `1.5px solid ${THEME.amber}88`,
                borderRadius: 16,
                padding: '20px 24px',
                transform: `scale(${0.92 + 0.08 * goldfishIn})`,
                opacity: goldfishIn,
              }}
            >
              <div style={{fontFamily: THEME.mono, fontSize: 19, fontWeight: 700, color: THEME.amber, marginBottom: 6}}>
                ★ OPTIONAL GOLDFISH COMPREHENSION REVIEW
              </div>
              <div style={{fontFamily: THEME.sans, fontSize: 20, color: THEME.text, lineHeight: 1.4}}>
                Zero-context subagent reads <strong>only</strong> <code style={{color: THEME.cyan}}>docs/prd.md</code> (zero chat history) to catch ambiguities before architecture starts.
              </div>
            </div>
          </div>
        </div>
      </div>

      <SubtitleBar text={caption} />
    </AbsoluteFill>
  );
};
