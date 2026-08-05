# Phase 1 UI Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transform AgentStudioUI chat interface into a high-density, professional engineering console with rich Markdown rendering, tight vertical spacing, readable 760px max-width message bubbles, compact timeline chips, and unified Run Cards.

**Architecture:** Create a modular `MarkdownRenderer` for rich text (GFM, syntax highlighting, LaTeX math), a `RunCard` component for grouping prompt + events + agent response with compact timeline chips, and update `ChatView.tsx` with tightened spacing and max-width layout bounds.

**Tech Stack:** React 18, TypeScript, Tailwind CSS, `react-markdown`, `remark-gfm`, `rehype-highlight`, `remark-math`, `rehype-katex`, `lucide-react`, Vitest.

## Global Constraints

- **Spacing & Padding**: Container padding reduced from 32px to 14-16px (`p-3.5`/`p-4`). Message gaps reduced from 24px/32px to 10-12px (`mb-3`/`space-y-2.5`).
- **Max Width**: Chat message bubble body max-width capped at `max-w-[760px]`.
- **Markdown Elements**: Support headings, bullet lists, GFM tables, syntax-highlighted code blocks, inline code, quotes, task list checkboxes, LaTeX math `$E=mc^2$`.
- **Run Cards**: Replace `AGENT RUN STARTED` / `FINISHED` banners with compact timeline chips (`● Started`, `✓ Completed`). Group prompt + agent response + events into Run Cards.
- **Backend API & Testing**: Must pass `npm run test` and verify serialization of events from `src/services/api.ts`.

---

### Task 1: Markdown Rendering Engine & Dependencies

**Files:**
- Modify: `package.json`
- Create: `src/components/MarkdownRenderer.tsx`
- Create: `src/components/__tests__/MarkdownRenderer.test.tsx`

**Interfaces:**
- Consumes: Raw text string (markdown/plain text)
- Produces: `<MarkdownRenderer content={content} className={className} />`

- [ ] **Step 1: Write the failing unit test for MarkdownRenderer**

Create `src/components/__tests__/MarkdownRenderer.test.tsx`:
```tsx
import { render, screen } from '@testing-library/react';
import { describe, it, expect } from 'vitest';
import React from 'react';
import { MarkdownRenderer } from '../MarkdownRenderer';

describe('MarkdownRenderer', () => {
  it('renders headings and bold text correctly', () => {
    render(<MarkdownRenderer content="# Hello World\nThis is **bold** text." />);
    expect(screen.getByRole('heading', { level: 1 })).toHaveTextContent('Hello World');
    expect(screen.getByText('bold')).toHaveProperty('tagName', 'STRONG');
  });

  it('renders GFM tables correctly', () => {
    const tableMd = '| Lang | Type |\n|---|---|\n| Java | Static |';
    render(<MarkdownRenderer content={tableMd} />);
    expect(screen.getByText('Lang')).toBeInTheDocument();
    expect(screen.getByText('Java')).toBeInTheDocument();
  });
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `npx vitest run src/components/__tests__/MarkdownRenderer.test.tsx`
Expected: FAIL with "Cannot find module '../MarkdownRenderer'"

- [ ] **Step 3: Install markdown dependencies and implement MarkdownRenderer**

Run dependency installation:
`npm install react-markdown remark-gfm rehype-highlight remark-math rehype-katex katex`
`npm install --save-dev @types/katex`

Create `src/components/MarkdownRenderer.tsx`:
```tsx
import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeHighlight from 'rehype-highlight';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';

interface MarkdownRendererProps {
  content: string;
  className?: string;
}

export const MarkdownRenderer: React.FC<MarkdownRendererProps> = ({ content, className = '' }) => {
  return (
    <div className={`markdown-content text-neutral-200 text-[14px] leading-relaxed space-y-2 ${className}`}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm, remarkMath]}
        rehypePlugins={[rehypeHighlight, rehypeKatex]}
        components={{
          h1: ({ children }) => <h1 className="text-lg font-semibold text-neutral-100 mt-3 mb-1.5">{children}</h1>,
          h2: ({ children }) => <h2 className="text-base font-semibold text-neutral-100 mt-2.5 mb-1">{children}</h2>,
          h3: ({ children }) => <h3 className="text-sm font-medium text-neutral-200 mt-2 mb-1">{children}</h3>,
          p: ({ children }) => <p className="mb-2 last:mb-0">{children}</p>,
          ul: ({ children }) => <ul className="list-disc list-inside space-y-1 my-1.5 pl-1">{children}</ul>,
          ol: ({ children }) => <ol className="list-decimal list-inside space-y-1 my-1.5 pl-1">{children}</ol>,
          li: ({ children }) => <li className="text-neutral-300">{children}</li>,
          blockquote: ({ children }) => (
            <blockquote className="border-l-2 border-primary/50 pl-3 my-2 text-neutral-400 italic bg-neutral-900/40 py-1 rounded-r">
              {children}
            </blockquote>
          ),
          table: ({ children }) => (
            <div className="overflow-x-auto my-2 rounded border border-neutral-800">
              <table className="min-w-full divide-y divide-neutral-800 text-xs text-left">{children}</table>
            </div>
          ),
          thead: ({ children }) => <thead className="bg-neutral-900/80 font-semibold text-neutral-300">{children}</thead>,
          th: ({ children }) => <th className="px-3 py-1.5 font-semibold text-neutral-200">{children}</th>,
          td: ({ children }) => <td className="px-3 py-1.5 border-t border-neutral-800/60 text-neutral-300">{children}</td>,
          code({ node, inline, className, children, ...props }: any) {
            if (inline) {
              return (
                <code className="bg-neutral-800/80 text-primary-300 px-1.5 py-0.5 rounded text-xs font-mono" {...props}>
                  {children}
                </code>
              );
            }
            return (
              <div className="my-2 rounded bg-neutral-950 border border-neutral-800/80 overflow-hidden font-mono text-xs">
                <pre className="p-3 overflow-x-auto text-neutral-200">{children}</pre>
              </div>
            );
          },
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
};
```

- [ ] **Step 4: Run test to verify it passes**

Run: `npx vitest run src/components/__tests__/MarkdownRenderer.test.tsx`
Expected: PASS

- [ ] **Step 5: Commit Task 1**

```bash
git add package.json package-lock.json src/components/MarkdownRenderer.tsx src/components/__tests__/MarkdownRenderer.test.tsx
git commit -m "feat: add MarkdownRenderer component with GFM, syntax highlighting and LaTeX support"
```

---

### Task 2: Compact Timeline Chips & Run Card Component

**Files:**
- Create: `src/components/RunCard.tsx`
- Create: `src/components/__tests__/RunCard.test.tsx`

**Interfaces:**
- Consumes: `userPrompt: string`, `agentResponse?: string`, `status: 'running' | 'completed' | 'failed'`, `timestamp: string`, `agentName: string`
- Produces: Compact grouped Run Card UI component with timeline connector

- [ ] **Step 1: Write failing unit test for RunCard**

Create `src/components/__tests__/RunCard.test.tsx`:
```tsx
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
    expect(screen.getByText('java vs python')).toBeInTheDocument();
    expect(screen.getByText('Research Agent')).toBeInTheDocument();
    expect(screen.getByText('✓ Completed')).toBeInTheDocument();
  });
});
```

- [ ] **Step 2: Run test to verify it fails**

Run: `npx vitest run src/components/__tests__/RunCard.test.tsx`
Expected: FAIL with "Cannot find module '../RunCard'"

- [ ] **Step 3: Implement RunCard component**

Create `src/components/RunCard.tsx`:
```tsx
import React from 'react';
import { MarkdownRenderer } from './MarkdownRenderer';
import { CheckCircle2, Loader2, XCircle, User, Bot } from 'lucide-react';

interface RunCardProps {
  userPrompt: string;
  agentResponse?: string;
  status: 'running' | 'completed' | 'failed';
  timestamp: string;
  agentName?: string;
  className?: string;
}

export const RunCard: React.FC<RunCardProps> = ({
  userPrompt,
  agentResponse,
  status,
  timestamp,
  agentName = 'Agent',
  className = '',
}) => {
  return (
    <div className={`max-w-[760px] mx-auto w-full bg-neutral-900/60 border border-neutral-800/80 rounded-lg p-3.5 space-y-3 shadow-sm ${className}`}>
      {/* User Section */}
      <div className="flex items-start gap-2.5">
        <div className="w-6 h-6 rounded-full bg-primary/20 text-primary flex items-center justify-center flex-shrink-0 text-xs mt-0.5">
          <User className="w-3.5 h-3.5" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-baseline justify-between gap-2 mb-1">
            <span className="text-xs font-semibold text-neutral-300">You</span>
            <span className="text-[11px] text-neutral-500 font-mono">{timestamp}</span>
          </div>
          <p className="text-sm text-neutral-200 leading-normal">{userPrompt}</p>
        </div>
      </div>

      {/* Connection Line */}
      <div className="pl-3 py-0.5">
        <div className="h-2 border-l border-neutral-700/50" />
      </div>

      {/* Agent Response & Status Section */}
      <div className="flex items-start gap-2.5">
        <div className="w-6 h-6 rounded-full bg-neutral-800 text-neutral-300 flex items-center justify-center flex-shrink-0 text-xs mt-0.5">
          <Bot className="w-3.5 h-3.5" />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center justify-between gap-2 mb-1.5">
            <span className="text-xs font-semibold text-neutral-200">{agentName}</span>
            <div className="flex items-center gap-1.5 text-[11px] font-medium">
              {status === 'running' && (
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-blue-500/10 text-blue-400 border border-blue-500/20">
                  <Loader2 className="w-3 h-3 animate-spin" /> ● Started
                </span>
              )}
              {status === 'completed' && (
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                  <CheckCircle2 className="w-3 h-3" /> ✓ Completed
                </span>
              )}
              {status === 'failed' && (
                <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-red-500/10 text-red-400 border border-red-500/20">
                  <XCircle className="w-3 h-3" /> ✕ Failed
                </span>
              )}
            </div>
          </div>
          {agentResponse ? (
            <MarkdownRenderer content={agentResponse} />
          ) : (
            <p className="text-xs text-neutral-500 italic">Thinking...</p>
          )}
        </div>
      </div>
    </div>
  );
};
```

- [ ] **Step 4: Run test to verify it passes**

Run: `npx vitest run src/components/__tests__/RunCard.test.tsx`
Expected: PASS

- [ ] **Step 5: Commit Task 2**

```bash
git add src/components/RunCard.tsx src/components/__tests__/RunCard.test.tsx
git commit -m "feat: add RunCard component with compact status chips and timeline grouping"
```

---

### Task 3: Overhaul ChatView Spacing, Max-Width Bounds & Integration

**Files:**
- Modify: `src/components/ChatView.tsx`

**Interfaces:**
- Refactor ChatView message list to utilize `MarkdownRenderer` and `RunCard` with tightened padding and max-width bounds.

- [ ] **Step 1: Refactor `ChatView.tsx` layout and message rendering**

Update `ChatView.tsx`:
- Import `MarkdownRenderer` and `RunCard`.
- Replace wide isolated event cards with compact timeline chips and `RunCard` grouping for prompt-response execution flows.
- Tighten container padding to `p-3.5 md:p-4`, reduce item margins, and constrain message container width to `max-w-[760px] mx-auto`.

- [ ] **Step 2: Run test suite to verify tests pass**

Run: `npx vitest run`
Expected: PASS

- [ ] **Step 3: Commit Task 3**

```bash
git add src/components/ChatView.tsx
git commit -m "refactor: apply compact spacing, max-width bounds, and Markdown rendering to ChatView"
```

---

### Task 4: Backend API Verification & Final Test Suite

**Files:**
- Modify/Check: `src/services/__tests__/api.test.ts`

- [ ] **Step 1: Execute API verification tests**

Run: `npx vitest run src/services/__tests__/api.test.ts`
Expected: PASS (all 19 backend API tests passing cleanly).

- [ ] **Step 2: Run full build check**

Run: `npm run build`
Expected: 0 errors, successful bundle compilation.

- [ ] **Step 3: Commit Task 4**

```bash
git add .
git commit -m "test: verify backend API integration and complete Phase 1 UI redesign"
```
