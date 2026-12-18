import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {THEME} from '../theme';

interface BackgroundGridProps {
  accentColor?: string;
}

export const BackgroundGrid: React.FC<BackgroundGridProps> = ({
  accentColor = THEME.cyan,
}) => {
  const frame = useCurrentFrame();
  const drift = interpolate(frame, [0, 400], [0, 48], {
    extrapolateRight: 'wrap',
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: THEME.bg,
        overflow: 'hidden',
      }}
    >
      {/* Subtle radial glow */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(circle at 22% 18%, ${accentColor}1E 0%, transparent 48%), radial-gradient(circle at 82% 78%, ${THEME.violet}18 0%, transparent 50%)`,
        }}
      />
      {/* Blueprint grid */}
      <div
        style={{
          position: 'absolute',
          inset: -60,
          backgroundImage: `linear-gradient(${THEME.border}26 1px, transparent 1px), linear-gradient(90deg, ${THEME.border}26 1px, transparent 1px)`,
          backgroundSize: '64px 64px',
          transform: `translate(${drift * 0.4}px, ${drift * 0.25}px)`,
        }}
      />
    </AbsoluteFill>
  );
};
