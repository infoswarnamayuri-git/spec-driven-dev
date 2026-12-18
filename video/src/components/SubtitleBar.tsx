import React from 'react';
import {interpolate, useCurrentFrame} from 'remotion';
import {THEME} from '../theme';

interface SubtitleBarProps {
  text: string;
}

export const SubtitleBar: React.FC<SubtitleBarProps> = ({text}) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 10], [0, 1], {
    extrapolateRight: 'clamp',
  });

  return (
    <div
      style={{
        position: 'absolute',
        bottom: 34,
        left: '50%',
        transform: 'translateX(-50%)',
        maxWidth: 1460,
        padding: '12px 26px',
        borderRadius: 12,
        backgroundColor: 'rgba(6, 10, 20, 0.86)',
        border: `1px solid ${THEME.border}`,
        color: THEME.text,
        fontFamily: THEME.sans,
        fontSize: 24,
        fontWeight: 500,
        lineHeight: 1.4,
        textAlign: 'center',
        opacity,
        boxShadow: '0 10px 30px rgba(0, 0, 0, 0.45)',
      }}
    >
      {text}
    </div>
  );
};
