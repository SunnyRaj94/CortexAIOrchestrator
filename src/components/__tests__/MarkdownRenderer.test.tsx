import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import React from 'react';
import { MarkdownRenderer } from '../MarkdownRenderer';

describe('MarkdownRenderer', () => {
  it('renders headings and bold text correctly', () => {
    render(<MarkdownRenderer content={"# Hello World\n\nThis is **bold** text."} />);
    const heading = screen.getByRole('heading', { level: 1 });
    expect(heading.textContent).toBe('Hello World');
    const boldEl = screen.getByText('bold');
    expect(boldEl.tagName).toBe('STRONG');
  });

  it('renders GFM tables correctly', () => {
    const tableMd = '| Lang | Type |\n|---|---|\n| Java | Static |';
    render(<MarkdownRenderer content={tableMd} />);
    expect(screen.getByText('Lang')).toBeTruthy();
    expect(screen.getByText('Java')).toBeTruthy();
  });
});
