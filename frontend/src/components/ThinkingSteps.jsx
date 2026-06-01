import React from 'react';

const TOOL_METADATA = {
  get_zodiac_sign: { name: 'Zodiac Determinator', icon: '♈' },
  geocode_location: { name: 'Terrestrial Geocoder', icon: '🌍' },
  get_planet_positions: { name: 'Planet Position Calculator', icon: '🪐' },
  get_birth_chart_summary: { name: 'Birth Chart Synthesis', icon: '📜' },
  get_daily_horoscope: { name: 'Daily Horoscope Reader', icon: '🔮' },
};

export default function ThinkingSteps({ activeTools }) {
  if (!activeTools || activeTools.length === 0) return null;

  return (
    <div className="thinking-steps-container">
      <div className="thinking-title">
        <span className="star-pulsar">
          <span></span>
          <span></span>
          <span></span>
        </span>
        Cosmic Agent Operations
      </div>
      <div className="thinking-grid">
        {activeTools.map((step, index) => {
          const meta = TOOL_METADATA[step.tool] || { name: step.tool, icon: '🔧' };
          const isActive = step.status === 'active';
          const isCompleted = step.status === 'completed';

          return (
            <div 
              key={index} 
              className={`tool-step ${isActive ? 'active' : ''} ${isCompleted ? 'completed' : ''}`}
            >
              <span className="tool-icon">{isActive ? '🌀' : meta.icon}</span>
              <span>{meta.name}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
