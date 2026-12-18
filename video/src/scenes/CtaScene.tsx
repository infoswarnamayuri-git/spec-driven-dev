import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {BackgroundGrid} from '../components/BackgroundGrid';
import {SubtitleBar} from '../components/SubtitleBar';
import {TerminalWindow} from '../components/TerminalWindow';
import {THEME} from '../theme';

interface CtaSceneProps {
  caption: string;
}

export const CtaScene: React.FC<CtaSceneProps> = ({caption}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const ctaPop = spring({
    frame: frame - 65,
    fps,
    config: {damping: 12, stiffness: 120},
  });

  return (
    <AbsoluteFill>
      <BackgroundGrid accentColor={THEME.emerald} />

      <div
        style={{
          position: 'relative',
          padding: '56px 90px',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
          gap: 32,
        }}
      >
        <div style={{display: 'grid', gridTemplateColumns: '1.1fr 0.9fr', gap: 36, alignItems: 'center'}}>
          <TerminalWindow
            title="sdd-status — always know the next gate"
            command="/sdd-status"
            typeStart={6}
            charsPerFrame={1.6}
          >
            <div style={{fontFamily: THEME.mono, fontSize: 17, lineHeight: 1.65, color: THEME.text}}>
              <div>1. Idea         : <span style={{color: THEME.emerald}}>VALID</span> | READY_FOR_PRD</div>
              <div>2. PRD          : <span style={{color: THEME.emerald}}>VALID</span> | docs/prd-v2.md (M1, M2)</div>
              <div>3. Architecture : <span style={{color: THEME.emerald}}>VALID</span> | 7 ADRs + system-design.md</div>
              <div>4. Milestones   : M1=<span style={{color: THEME.emerald}}>APPROVED</span> | M2=NO_PLAN</div>
              <div style={{color: THEME.cyan, marginTop: 10, fontWeight: 700}}>
                Next recommended: /sdd-implement M2
              </div>
            </div>
          </TerminalWindow>

          <div
            style={{
              backgroundColor: THEME.panel,
              border: `1.5px solid ${THEME.cyan}88`,
              borderRadius: 18,
              padding: '32px 34px',
              display: 'flex',
              flexDirection: 'column',
              gap: 20,
              transform: `scale(${0.92 + 0.08 * ctaPop})`,
              opacity: ctaPop,
            }}
          >
            <div style={{fontFamily: THEME.mono, fontSize: 18, color: THEME.violet}}>
              POST-REVIEW EVOLUTION · MIT LICENSE
            </div>
            <div style={{fontFamily: THEME.sans, fontSize: 38, fontWeight: 800, color: THEME.text, lineHeight: 1.2}}>
              Ship faster without losing traceability.
            </div>
            <div style={{fontFamily: THEME.sans, fontSize: 21, color: THEME.muted, lineHeight: 1.45}}>
              Evolve <code style={{color: THEME.cyan}}>prd-v2.md</code> with <code style={{color: THEME.amber}}>[Deprecated]</code> IDs &amp; superseded ADRs—never breaking shipped audit trails.
            </div>
            <div
              style={{
                padding: '14px 18px',
                borderRadius: 10,
                backgroundColor: THEME.bgDeep,
                border: `1px solid ${THEME.emerald}77`,
                fontFamily: THEME.mono,
                fontSize: 19,
                color: THEME.emerald,
                fontWeight: 700,
              }}
            >
              https://spec-driven-dev.bredgetech.com
            </div>
          </div>
        </div>
      </div>

      <SubtitleBar text={caption} />
    </AbsoluteFill>
  );
};
