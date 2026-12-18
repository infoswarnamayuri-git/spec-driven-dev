import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {THEME} from '../theme';

interface TerminalWindowProps {
  title?: string;
  command: string;
  typeStart?: number;
  charsPerFrame?: number;
  children?: React.ReactNode;
  width?: number | string;
}

export const TerminalWindow: React.FC<TerminalWindowProps> = ({
  title = 'agent-session — spec-driven-dev',
  command,
  typeStart = 8,
  charsPerFrame = 1.4,
  children,
  width = '100%',
}) => {
  const frame = useCurrentFrame();
  const visibleChars = Math.max(
    0,
    Math.min(command.length, Math.floor((frame - typeStart) * charsPerFrame))
  );
  const typed = command.slice(0, visibleChars);
  const isTyping = visibleChars < command.length;
  const cursorVisible = isTyping || Math.floor(frame / 14) % 2 === 0;
  const bodyOpacity = interpolate(frame - typeStart, [10, 22], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <div
      style={{
        width,
        backgroundColor: THEME.panel,
        border: `1px solid ${THEME.borderBright}`,
        borderRadius: 16,
        overflow: 'hidden',
        boxShadow: '0 24px 64px rgba(0, 0, 0, 0.48)',
      }}
    >
      {/* Window Chrome */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '12px 18px',
          backgroundColor: THEME.surface,
          borderBottom: `1px solid ${THEME.border}`,
        }}
      >
        <div style={{display: 'flex', gap: 8}}>
          <div style={{width: 12, height: 12, borderRadius: 99, backgroundColor: '#EF4444'}} />
          <div style={{width: 12, height: 12, borderRadius: 99, backgroundColor: '#F59E0B'}} />
          <div style={{width: 12, height: 12, borderRadius: 99, backgroundColor: '#10B981'}} />
        </div>
        <div
          style={{
            fontFamily: THEME.mono,
            fontSize: 15,
            color: THEME.muted,
          }}
        >
          {title}
        </div>
        <div style={{width: 44}} />
      </div>

      {/* Command Bar */}
      <div
        style={{
          padding: '22px 26px',
          fontFamily: THEME.mono,
          fontSize: 25,
          color: THEME.text,
          borderBottom: children ? `1px solid ${THEME.border}` : 'none',
          backgroundColor: THEME.bgDeep,
        }}
      >
        <span style={{color: THEME.emerald, marginRight: 12}}>$</span>
        <span style={{color: THEME.cyan}}>{typed}</span>
        {cursorVisible && (
          <span
            style={{
              display: 'inline-block',
              width: 11,
              height: 24,
              backgroundColor: THEME.cyan,
              marginLeft: 4,
              verticalAlign: 'middle',
            }}
          />
        )}
      </div>

      {children && (
        <div style={{padding: '22px 26px', opacity: bodyOpacity}}>{children}</div>
      )}
    </div>
  );
};
