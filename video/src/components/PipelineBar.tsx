import React from 'react';
import {THEME} from '../theme';

interface PipelineBarProps {
  activeStage: 1 | 2 | 3 | 4 | 5;
}

const STAGES = [
  {num: 1, cmd: '/sdd-discover', output: 'project-idea.md'},
  {num: 2, cmd: '/sdd-prd', output: 'prd.md'},
  {num: 3, cmd: '/sdd-architecture', output: 'ADRs + System Design'},
  {num: 4, cmd: '/sdd-implement', output: 'TDD + Verification'},
] as const;

export const PipelineBar: React.FC<PipelineBarProps> = ({activeStage}) => {
  return (
    <div
      style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        gap: 16,
        padding: '18px 28px',
        backgroundColor: `${THEME.panel}EE`,
        border: `1px solid ${THEME.border}`,
        borderRadius: 16,
      }}
    >
      {STAGES.map((stage, idx) => {
        const isDone = stage.num < activeStage;
        const isActive = stage.num === activeStage;
        const accent = isDone ? THEME.emerald : isActive ? THEME.cyan : THEME.muted;

        return (
          <React.Fragment key={stage.num}>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 14,
                padding: '10px 16px',
                borderRadius: 12,
                backgroundColor: isActive ? `${THEME.cyan}1A` : 'transparent',
                border: isActive ? `1px solid ${THEME.cyan}88` : '1px solid transparent',
                flex: 1,
              }}
            >
              <div
                style={{
                  width: 34,
                  height: 34,
                  borderRadius: 99,
                  backgroundColor: isDone || isActive ? accent : THEME.surface,
                  color: isDone || isActive ? THEME.bg : THEME.muted,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontFamily: THEME.mono,
                  fontSize: 17,
                  fontWeight: 800,
                  flexShrink: 0,
                }}
              >
                {isDone ? '✓' : stage.num}
              </div>
              <div>
                <div
                  style={{
                    fontFamily: THEME.mono,
                    fontSize: 17,
                    fontWeight: 700,
                    color: isActive || isDone ? THEME.text : THEME.muted,
                  }}
                >
                  {stage.cmd}
                </div>
                <div
                  style={{
                    fontFamily: THEME.sans,
                    fontSize: 14,
                    color: THEME.muted,
                  }}
                >
                  {stage.output}
                </div>
              </div>
            </div>
            {idx < STAGES.length - 1 && (
              <div
                style={{
                  fontFamily: THEME.mono,
                  fontSize: 22,
                  color: isDone ? THEME.emerald : THEME.borderBright,
                  flexShrink: 0,
                }}
              >
                →
              </div>
            )}
          </React.Fragment>
        );
      })}
    </div>
  );
};
