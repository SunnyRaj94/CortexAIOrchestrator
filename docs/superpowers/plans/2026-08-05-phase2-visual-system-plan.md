# Phase 2: Visual System, Hierarchy & Clean Aesthetics Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Refine the color hierarchy, reduce visual noise for system events, upgrade sidebar conversation cards with metadata, expand padding to 24px, add icon-first badges, and implement micro-animation tokens.

**Architecture:** Update color classes and theme tokens in `tailwind.config.js` and `index.css`. Update event line renderers in `ChatView.tsx`, `InspectorPanel.tsx`, and `Sidebar.tsx`.

**Tech Stack:** React, TypeScript, Tailwind CSS, Lucide React icons.

## Global Constraints

- Palette surfaces: Canvas `#0B0C10`, Panel `#111318`, Card `#171A21`, Border `#2B2F38`.
- Semantic color mapping: Success Green `#10B981`, Running Blue `#3B82F6`, Warning Orange `#F59E0B`, Error Red `#EF4444`.
- Padding standardization: `p-6` (24px) for content view containers.

---

### Task 1: Color Tokens, Micro-Animations & Theme Config Updates

**Files:**
- Modify: `tailwind.config.js`
- Modify: `src/index.css`

**Interfaces:**
- Consumes: Tailwind configuration
- Produces: CSS animation utility classes (`animate-fade-in-up`, `animate-pulse-subtle`), background color utilities (`bg-surface-canvas`, `bg-surface-panel`, `bg-surface-card`, `border-subtle`).

- [ ] **Step 1: Update `tailwind.config.js` with new color tokens and animation keyframes**

- [ ] **Step 2: Update `src/index.css` with smooth transition utility classes**

- [ ] **Step 3: Run build verification**

Run: `npm run build`
Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add tailwind.config.js src/index.css
git commit -m "feat(theme): configure color hierarchy tokens and micro-animation keyframes"
```

---

### Task 2: Quiet System Event Rendering & Centered Dividers in `ChatView.tsx`

**Files:**
- Modify: `src/components/ChatView.tsx`

**Interfaces:**
- Consumes: `events` list from `useAppStore`
- Produces: Centered divider event markers for execution start, complete, and clear events.

- [ ] **Step 1: Replace blocky system event cards with subtle centered divider lines**

- [ ] **Step 2: Apply 24px padding (`p-6`) and quiet semantic colors to event stream**

- [ ] **Step 3: Run build verification**

Run: `npm run build`
Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add src/components/ChatView.tsx
git commit -m "feat(ui): replace loud system event cards with quiet centered dividers and 24px spacing"
```

---

### Task 3: Rich Sidebar Cards & Icon-First Inspector Headers

**Files:**
- Modify: `src/components/Sidebar.tsx`
- Modify: `src/components/InspectorPanel.tsx`

**Interfaces:**
- Consumes: `conversations`, `events`
- Produces: Rich sidebar conversation items (message count, relative timestamp, status badge) and icon-first tab headers in Inspector.

- [ ] **Step 1: Enhance sidebar conversation list item layout in `Sidebar.tsx`**

- [ ] **Step 2: Update `InspectorPanel.tsx` with icon-first headers (`🧠 Thinking`, `🔧 Tools`, `📄 Artifacts`, `📊 Metrics`)**

- [ ] **Step 3: Run build verification**

Run: `npm run build`
Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add src/components/Sidebar.tsx src/components/InspectorPanel.tsx
git commit -m "feat(ui): add rich conversation cards and icon-first inspector tabs"
```
