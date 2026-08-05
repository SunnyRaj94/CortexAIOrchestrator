import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import { MarkdownRenderer } from '../MarkdownRenderer';

describe('System Markdown Rendering', () => {
  it('renders system markdown tables and headings correctly', () => {
    const sysContent = '### 🤖 Configured Agents\n\n| Agent Name | Description |\n|---|---|\n| `billing_agent` | Agent config |';
    render(<MarkdownRenderer content={sysContent} />);
    const heading = screen.getByRole('heading', { level: 3 });
    expect(heading.textContent).toContain('Configured Agents');
    expect(screen.getByText('billing_agent')).toBeTruthy();
  });
});
