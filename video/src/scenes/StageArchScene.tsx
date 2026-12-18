import React from 'react';
import {AbsoluteFill, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {BackgroundGrid} from '../components/BackgroundGrid';
import {GateBadge} from '../components/GateBadge';
import {PipelineBar} from '../components/PipelineBar';
import {SubtitleBar} from '../components/SubtitleBar';
import {THEME} from '../theme';

interface StageArchSceneProps {
  caption: string;
}

const ADR_CATEGORIES = [
  '1. Tech Stack',
  '2. Data & Storage',
  '3. Auth & Security',
  '4. Integrations',
  '5. Observability',
  '6. Testing Tooling',
  '7. Git & CI/CD',
];

const CI_GATES = ['Tests', 'Diff Coverage', 'Lint', 'Type-check', 'Deps Audit', 'SAST'];

export const StageArchScene: React.FC<StageArchSceneProps> = ({caption}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const designIn = spring({
    frame: frame - 70,
    fps,
    config: {damping: 13, stiffness: 110},
  });

  const standardsIn = spring({
    frame: frame - 160,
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
          gap: 24,
        }}
      >
        <PipelineBar activeStage={3} />

        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
          <div>
            <div style={{fontFamily: THEME.mono, fontSize: 19, color: THEME.cyan}}>
              STAGE 3 · ARCHITECTURE, SYSTEM DESIGN &amp; STANDARDS
            </div>
            <div style={{fontFamily: THEME.sans, fontSize: 42, fontWeight: 800, color: THEME.text}}>
              User-Chosen ADRs + <span style={{color: THEME.cyan}}>system-design.md</span> + CI
            </div>
          </div>
          <GateBadge label="validate_architecture.py PASS" color={THEME.emerald} delay={260} />
        </div>

        <div style={{display: 'grid', gridTemplateColumns: '0.92fr 1.12fr 0.96fr', gap: 24}}>
          {/* Column 1: 7 ADR categories */}
          <div
            style={{
              backgroundColor: THEME.panel,
              border: `1px solid ${THEME.borderBright}`,
              borderRadius: 16,
              padding: '22px 22px',
              display: 'flex',
              flexDirection: 'column',
              gap: 10,
            }}
          >
            <div style={{fontFamily: THEME.mono, fontSize: 17, color: THEME.cyan, marginBottom: 4}}>
              STEP 1: 7 ADR DECISIONS
            </div>
            {ADR_CATEGORIES.map((cat, i) => {
              const p = spring({
                frame: frame - (8 + i * 7),
                fps,
                config: {damping: 12, stiffness: 140},
              });
              return (
                <div
                  key={cat}
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    padding: '8px 12px',
                    borderRadius: 8,
                    backgroundColor: THEME.bgDeep,
                    fontFamily: THEME.mono,
                    fontSize: 16,
                    color: THEME.text,
                    opacity: p,
                    transform: `translateX(${(1 - p) * -18}px)`,
                  }}
                >
                  <span>{cat}</span>
                  <span style={{color: THEME.emerald, fontSize: 14}}>2-3 opts ✓</span>
                </div>
              );
            })}
          </div>

          {/* Column 2: System Design Blueprint */}
          <div
            style={{
              backgroundColor: THEME.panel,
              border: `1px solid ${THEME.cyan}66`,
              borderRadius: 16,
              padding: '22px 24px',
              display: 'flex',
              flexDirection: 'column',
              gap: 16,
              opacity: designIn,
              transform: `translateY(${(1 - designIn) * 20}px)`,
            }}
          >
            <div style={{fontFamily: THEME.mono, fontSize: 17, color: THEME.cyan}}>
              STEP 2: docs/architecture/system-design.md
            </div>
            {/* Mini Mermaid Component Flow */}
            <div
              style={{
                padding: '14px 16px',
                borderRadius: 12,
                backgroundColor: THEME.bgDeep,
                border: `1px solid ${THEME.border}`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                fontFamily: THEME.mono,
                fontSize: 16,
              }}
            >
              <span style={{padding: '8px 12px', borderRadius: 8, backgroundColor: THEME.surface, color: THEME.text}}>
                Web UI
              </span>
              <span style={{color: THEME.cyan}}>→</span>
              <span style={{padding: '8px 12px', borderRadius: 8, backgroundColor: `${THEME.cyan}22`, color: THEME.cyan}}>
                Booking API
              </span>
              <span style={{color: THEME.cyan}}>→</span>
              <span style={{padding: '8px 12px', borderRadius: 8, backgroundColor: `${THEME.violet}22`, color: THEME.violet}}>
                Postgres ERD
              </span>
            </div>

            {/* Mini ERD card */}
            <div
              style={{
                padding: '14px 16px',
                borderRadius: 12,
                backgroundColor: THEME.bgDeep,
                border: `1px solid ${THEME.border}`,
                fontFamily: THEME.mono,
                fontSize: 15,
                lineHeight: 1.55,
                color: THEME.muted,
              }}
            >
              <div style={{color: THEME.violet, fontWeight: 700}}>erDiagram · bookings ||--|| labs</div>
              <div style={{color: THEME.text}}>id (PK) · lab_id (FK) · start_utc (IDX)</div>
              <div style={{color: THEME.emerald}}>POST /api/v1/bookings → 201 | 409 (FR-1)</div>
            </div>
          </div>

          {/* Column 3: Standards, AGENTS.md & 6 CI Gates */}
          <div
            style={{
              backgroundColor: THEME.panel,
              border: `1px solid ${THEME.borderBright}`,
              borderRadius: 16,
              padding: '22px 22px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              opacity: standardsIn,
              transform: `translateY(${(1 - standardsIn) * 20}px)`,
            }}
          >
            <div>
              <div style={{fontFamily: THEME.mono, fontSize: 17, color: THEME.emerald, marginBottom: 10}}>
                STEP 3: ANTI-FLUFF + CI PARITY
              </div>
              <div
                style={{
                  padding: '12px 14px',
                  borderRadius: 10,
                  backgroundColor: THEME.bgDeep,
                  fontFamily: THEME.mono,
                  fontSize: 15,
                  color: THEME.text,
                  lineHeight: 1.5,
                  marginBottom: 12,
                }}
              >
                <div style={{color: THEME.cyan}}>AGENTS.md (&lt;100 lines)</div>
                <div style={{color: THEME.amber}}>✗ No unapproved 3rd-party deps</div>
                <div style={{color: THEME.muted}}>✓ 1:1 command parity with CI</div>
              </div>
            </div>

            <div>
              <div style={{fontFamily: THEME.mono, fontSize: 15, color: THEME.muted, marginBottom: 8}}>
                6 MANDATORY CI GATES
              </div>
              <div style={{display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8}}>
                {CI_GATES.map((gate) => (
                  <div
                    key={gate}
                    style={{
                      padding: '8px 10px',
                      borderRadius: 8,
                      backgroundColor: `${THEME.emerald}1A`,
                      border: `1px solid ${THEME.emerald}55`,
                      color: THEME.emerald,
                      fontFamily: THEME.mono,
                      fontSize: 15,
                      fontWeight: 700,
                    }}
                  >
                    ✓ {gate}
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>

      <SubtitleBar text={caption} />
    </AbsoluteFill>
  );
};
