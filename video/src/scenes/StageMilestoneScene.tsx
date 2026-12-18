import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {BackgroundGrid} from '../components/BackgroundGrid';
import {GateBadge} from '../components/GateBadge';
import {PipelineBar} from '../components/PipelineBar';
import {SubtitleBar} from '../components/SubtitleBar';
import {THEME} from '../theme';

interface StageMilestoneSceneProps {
  caption: string;
}

const TDD_STEPS = [
  {label: 'RED', desc: 'test_fr1_rejects_overlap fails first', color: THEME.rose},
  {label: 'GREEN', desc: 'Minimal code passes FR-1 & NFR-1', color: THEME.emerald},
  {label: 'REFACTOR', desc: 'Clean up while all checks stay green', color: THEME.cyan},
];

export const StageMilestoneScene: React.FC<StageMilestoneSceneProps> = ({caption}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const activeTdd = frame < 150 ? 0 : frame < 230 ? 1 : 2;

  return (
    <AbsoluteFill>
      <BackgroundGrid accentColor={THEME.emerald} />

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
        <PipelineBar activeStage={4} />

        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
          <div>
            <div style={{fontFamily: THEME.mono, fontSize: 19, color: THEME.emerald}}>
              STAGE 4 · THIN-SLICE EXECUTION &amp; VERIFICATION
            </div>
            <div style={{fontFamily: THEME.sans, fontSize: 42, fontWeight: 800, color: THEME.text}}>
              /sdd-implement M1 → <span style={{color: THEME.emerald}}>Zero-Drift TDD</span>
            </div>
          </div>
          <GateBadge label="READY_FOR_CODE_REVIEW" color={THEME.emerald} delay={280} />
        </div>

        <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 30}}>
          {/* Left: Write Allowlist + Diff Guard */}
          <div
            style={{
              backgroundColor: THEME.panel,
              border: `1px solid ${THEME.borderBright}`,
              borderRadius: 16,
              padding: '24px 26px',
              display: 'flex',
              flexDirection: 'column',
              gap: 16,
            }}
          >
            <div style={{fontFamily: THEME.mono, fontSize: 18, color: THEME.cyan}}>
              m1-plan.md · WRITE ALLOWLIST BOUNDARY
            </div>
            <div
              style={{
                padding: '16px 18px',
                borderRadius: 12,
                backgroundColor: THEME.bgDeep,
                border: `1px solid ${THEME.border}`,
                fontFamily: THEME.mono,
                fontSize: 17,
                lineHeight: 1.7,
              }}
            >
              <div style={{color: THEME.emerald}}>+ Create: src/bookings/service.py</div>
              <div style={{color: THEME.emerald}}>+ Create: tests/test_fr1_booking.py</div>
              <div style={{color: THEME.cyan}}>~ Modify: src/api/routes.py</div>
              <div style={{color: THEME.rose, marginTop: 8}}>
                ✗ Blocked outside allowlist: src/billing/unapproved.py
              </div>
            </div>
            <div
              style={{
                padding: '14px 16px',
                borderRadius: 10,
                backgroundColor: `${THEME.amber}14`,
                border: `1px solid ${THEME.amber}66`,
                fontFamily: THEME.sans,
                fontSize: 19,
                color: THEME.text,
              }}
            >
              <strong style={{color: THEME.amber}}>Halt on Drift:</strong> Stops immediately if PRD, ADR, System Design, or dependencies must change.
            </div>
          </div>

          {/* Right: Strict TDD + 5-Step Fresh Verification */}
          <div style={{display: 'flex', flexDirection: 'column', gap: 18}}>
            <div
              style={{
                backgroundColor: THEME.panel,
                border: `1px solid ${THEME.borderBright}`,
                borderRadius: 16,
                padding: '22px 26px',
              }}
            >
              <div style={{fontFamily: THEME.mono, fontSize: 18, color: THEME.emerald, marginBottom: 14}}>
                IRON LAW 1: STRICT TDD (FR-# LINKED)
              </div>
              <div style={{display: 'flex', flexDirection: 'column', gap: 10}}>
                {TDD_STEPS.map((step, idx) => {
                  const isCurrent = idx === activeTdd;
                  const p = spring({
                    frame: frame - (50 + idx * 45),
                    fps,
                    config: {damping: 12, stiffness: 120},
                  });
                  return (
                    <div
                      key={step.label}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: 14,
                        padding: '10px 14px',
                        borderRadius: 10,
                        backgroundColor: isCurrent ? `${step.color}22` : THEME.bgDeep,
                        border: `1.5px solid ${isCurrent ? step.color : THEME.border}`,
                        opacity: p,
                      }}
                    >
                      <span
                        style={{
                          fontFamily: THEME.mono,
                          fontSize: 16,
                          fontWeight: 800,
                          color: step.color,
                          minWidth: 96,
                        }}
                      >
                        {step.label}
                      </span>
                      <span style={{fontFamily: THEME.mono, fontSize: 16, color: THEME.text}}>
                        {step.desc}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>

            <div
              style={{
                backgroundColor: THEME.panel,
                border: `1px solid ${THEME.emerald}66`,
                borderRadius: 16,
                padding: '18px 24px',
                fontFamily: THEME.mono,
                fontSize: 16,
                lineHeight: 1.65,
                color: THEME.text,
              }}
            >
              <div style={{color: THEME.emerald, fontWeight: 700}}>
                IRON LAW 2: 5-STEP FRESH VERIFICATION (m1-verification.md)
              </div>
              <div style={{color: THEME.muted}}>
                ✓ pytest · diff-cover &ge; 80% · ruff · mypy · pip-audit · bandit (exit 0)
              </div>
            </div>
          </div>
        </div>
      </div>

      <SubtitleBar text={caption} />
    </AbsoluteFill>
  );
};
