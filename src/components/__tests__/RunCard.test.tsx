import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import React from 'react';
import { RunCard } from '../RunCard';

describe('RunCard', () => {
  it('renders user prompt and agent response in a compact grouped card', () => {
    render(
      <RunCard
        userPrompt="java vs python"
        agentResponse="Java is statically typed..."
        status="completed"
        timestamp="6:56 AM"
        agentName="Research Agent"
      />
    );
    expect(screen.getByText('java vs python')).toBeTruthy();
    expect(screen.getByText('Research Agent')).toBeTruthy();
    expect(screen.getByText('✓ Completed')).toBeTruthy();
  });
});
