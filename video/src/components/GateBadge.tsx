import React from 'react';
import {spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {THEME} from '../theme';

interface GateBadgeProps {
  label: string;
  color?: string;
  delay?: number;
  icon?: 'check' | 'alert';
}

export const GateBadge: React.FC<GateBadgeProps> = ({
  label,
  color = THEME.emerald,
  delay = 0,
  icon = 'check',
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();

  const pop = spring({
    frame: frame - delay,
    fps,
    config: {damping: 12, stiffness: 140},
  });

  if (frame < delay) {
    return null;
  }

  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 12,
        padding: '12px 22px',
        borderRadius: 999,
        backgroundColor: `${color}1C`,
        border: `2px solid ${color}`,
        color,
        fontFamily: THEME.mono,
        fontSize: 22,
        fontWeight: 700,
        letterSpacing: '0.03em',
        boxShadow: `0 0 32px ${color}33`,
        transform: `scale(${pop})`,
        opacity: pop,
      }}
    >
      <span
        style={{
          display: 'inline-flex',
          alignItems: 'center',
          justifyContent: 'center',
          width: 28,
          height: 28,
          borderRadius: 999,
          backgroundColor: color,
          color: THEME.bg,
          fontSize: 16,
          fontWeight: 900,
        }}
      >
        {icon === 'check' ? '✓' : '!'}
      </span>
      <span>{label}</span>
    </div>
  );
};
