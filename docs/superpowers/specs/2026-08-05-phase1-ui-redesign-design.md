# Spec Design: Phase 1 UI Redesign (Markdown, Information Density & Run Card Timeline)

## Date
2026-08-05

## Status
Approved by User

---

## 1. Overview & Objectives

AgentStudioUI current interface resembles an engineering tool but has low information density due to excess vertical whitespace, full-width status banners, plain text message rendering, and unconstrained paragraph widths.

Phase 1 focuses on transforming the reading and execution experience into a high-density, professional engineering console:
1. **Full Markdown Engine**: Support rich formatting (GFM tables, syntax highlighted code blocks, lists, quotes, math LaTeX formulas).
2. **Information Density & Compact Spacing**: Reduce vertical padding and margins by 40–50%, set readable max-width bounds on message bubbles (720–820px), and refine font size hierarchy.
3. **Agent Run Card Grouping & Compact Timeline**: Replace full-width `AGENT RUN STARTED` / `FINISHED` banners with compact timeline chips (`● Started`, `✓ Completed`), grouping prompt $\rightarrow$ agent response $\rightarrow$ execution lifecycle into cohesive Run Cards.
4. **Backend API & Test Verification**: Verify rendering against backend API calls (`api.getConversations()`, event processing) and Vitest suite prior to completion.

---

## 2. Architecture & Components

### 2.1 MarkdownRenderer Component (`src/components/MarkdownRenderer.tsx`)
- Lightweight, secure markdown rendering wrapper.
- **Dependencies**: `react-markdown`, `remark-gfm`, `rehype-highlight`, `remark-math`, `rehype-katex`.
- **Elements Supported**:
  - Headings (`#`, `##`, `###`) with proportional font sizes and subtle margins.
  - Lists (ordered, unordered, task list checkboxes).
  - GFM Tables (`| col | col |`) with compact padding and subtle borders.
  - Code Blocks (fenced markdown ```) with language syntax highlighting and copy-to-clipboard action.
  - Inline code (`code`) with distinct badge styling.
  - Math expressions (`$E=mc^2$`, `$$...$$`).
  - Blockquotes and links.

### 2.2 Compact Spacing & Layout Design System (`src/components/ChatView.tsx`, `src/index.css`)
- **Vertical Spacing**:
  - Message container padding reduced from ~32px to 14–16px (`p-3.5` / `p-4`).
  - Vertical gaps between chat messages reduced from `space-y-6`/`mb-8` to `space-y-2.5`/`mb-3`.
- **Bubble Max-Width**:
  - Main message bubble body constrained to `max-w-[760px]` for high readability.
- **Typography Scale**:
  - Sender Header: 12px semibold (`text-xs font-semibold`).
  - Timestamp: 11px font-mono (`text-[11px] text-neutral-500`).
  - Message Body: 14px leading-relaxed (`text-[14px] leading-relaxed`).
  - Status Badges: 11px font-medium (`text-[11px]`).

### 2.3 Run Card Component & Timeline (`src/components/RunCard.tsx` / `src/components/ChatView.tsx`)
- **Run Card Grouping**:
  - Group user prompt and agent lifecycle events into a single visual container.
  - Vertical connection timeline line (`│`) visually linking prompt $\rightarrow$ agent response $\rightarrow$ lifecycle events.
- **Timeline Badges**:
  - Replace full banners with compact inline chips:
    - `● Started` (animated pulse indicator)
    - `✓ Completed` (compact green badge)
    - `✕ Failed` (compact red badge)

---

## 3. Data Flow & Backend Integration

1. `ChatView.tsx` subscribes to conversation data from backend API (`api.getConversations()` / state store).
2. Lifecycle events (`run_started`, `tool_call`, `run_completed`) map to compact timeline chips within the `RunCard`.
3. Agent text content passes through `MarkdownRenderer` for formatted output.

---

## 4. Verification & Testing Plan

1. **Backend API Call Verification**:
   - Execute backend API mock/live fetch via `api.getConversations()` and verify telemetry event serialization.
2. **Vitest Suite**:
   - `npm run test` must pass cleanly.
   - Add unit tests for `MarkdownRenderer` and `RunCard` grouped rendering.
3. **Build Check**:
   - `npm run build` must compile clean TypeScript with 0 errors.
