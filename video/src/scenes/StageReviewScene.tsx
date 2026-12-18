import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {BackgroundGrid} from '../components/BackgroundGrid';
import {GateBadge} from '../components/GateBadge';
import {PipelineBar} from '../components/PipelineBar';
import {SubtitleBar} from '../components/SubtitleBar';
import {THEME} from '../theme';

interface StageReviewSceneProps {
  caption: string;
}

export const StageReviewScene: React.FC<StageReviewSceneProps> = ({caption}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const leftIn = spring({
    frame: frame - 35,
    fps,
    config: {damping: 14, stiffness: 115},
  });

  const rightIn = spring({
    frame: frame - 85,
    fps,
    config: {damping: 14, stiffness: 115},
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
          gap: 24,
        }}
      >
        <PipelineBar activeStage={5} />

        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
          <div>
            <div style={{fontFamily: THEME.mono, fontSize: 19, color: THEME.violet}}>
              POST-MILESTONE REVIEW · TWO INDEPENDENT AXES
            </div>
            <div style={{fontFamily: THEME.sans, fontSize: 42, fontWeight: 800, color: THEME.text}}>
              /sdd-code-review → <span style={{color: THEME.emerald}}>Zero Blind Spots</span>
            </div>
          </div>
          <GateBadge label="Review Verdict: APPROVED" color={THEME.emerald} delay={210} />
        </div>

        <div
          style={{
            padding: '14px 20px',
            borderRadius: 12,
            backgroundColor: THEME.panel,
            border: `1px solid ${THEME.borderBright}`,
            fontFamily: THEME.mono,
            fontSize: 17,
            color: THEME.cyan,
            display: 'flex',
            justifyContent: 'space-between',
          }}
        >
          <span>$ python prepare_review.py --root .</span>
          <span style={{color: THEME.emerald}}>
            Baseline: abc1234 · Verification: READY_FOR_CODE_REVIEW · Allowlist Drift: 0
          </span>
        </div>

        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 28}}>
          <div
            style={{
              backgroundColor: THEME.panel,
              border: `1.5px solid ${THEME.cyan}66`,
              borderRadius: 16,
              padding: '24px 28px',
              display: 'flex',
              flexDirection: 'column',
              gap: 14,
              opacity: leftIn,
              transform: `translateY(${(1 - leftIn) * 20}px)`,
            }}
          >
            <div style={{fontFamily: THEME.mono, fontSize: 18, color: THEME.cyan, fontWeight: 700}}>
              AXIS 1 · STANDARDS, SECURITY &amp; SMELLS
            </div>
            <div style={{fontFamily: THEME.mono, fontSize: 17, color: THEME.text, lineHeight: 1.65}}>
              <div>
                <span style={{color: THEME.emerald}}>✓</span> CODE-02 · Explicit error taxonomy
              </div>
              <div>
                <span style={{color: THEME.emerald}}>✓</span> SEC-03 · Approved deps &amp; input validation
              </div>
              <div>
                <span style={{color: THEME.emerald}}>✓</span> TEST-01 · FR-# linked unit + edge tests
              </div>
              <div>
                <span style={{color: THEME.emerald}}>✓</span> Smell baseline · No duplication or drift
              </div>
            </div>
          </div>

          <div
            style={{
              backgroundColor: THEME.panel,
              border: `1.5px solid ${THEME.violet}66`,
              borderRadius: 16,
              padding: '24px 28px',
              display: 'flex',
              flexDirection: 'column',
              gap: 14,
              opacity: rightIn,
              transform: `translateY(${(1 - rightIn) * 20}px)`,
            }}
          >
            <div style={{fontFamily: THEME.mono, fontSize: 18, color: THEME.violet, fontWeight: 700}}>
              AXIS 2 · SPEC, ADR &amp; ARCHITECTURE
            </div>
            <div style={{fontFamily: THEME.mono, fontSize: 17, color: THEME.text, lineHeight: 1.65}}>
              <div>
                <span style={{color: THEME.emerald}}>✓</span> FR-1 &amp; AC-1.1..1.3 · Verified end-to-end
              </div>
              <div>
                <span style={{color: THEME.emerald}}>✓</span> ADR-0001..0007 · Decisions respected
              </div>
              <div>
                <span style={{color: THEME.emerald}}>✓</span> system-design.md · API &amp; ERD match
              </div>
              <div>
                <span style={{color: THEME.emerald}}>✓</span> Write Allowlist · Zero unapproved files
              </div>
            </div>
          </div>
        </div>
      </div>

      <SubtitleBar text={caption} />
    </AbsoluteFill>
  );
};
