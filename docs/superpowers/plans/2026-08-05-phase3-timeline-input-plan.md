# Phase 3: Conversation Stream, Execution Timeline & Input Experience Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create `ExecutionTimeline.tsx`, `WelcomeState.tsx`, and `ClaudeInputBox.tsx`, and update `ChatView.tsx` with event-separated message cards.

**Architecture:** Create modular components for timeline rendering, empty workspace cards, and prompt input box, then integrate into `ChatView.tsx`.

**Tech Stack:** React, TypeScript, Tailwind CSS, Lucide React icons.

## Global Constraints

- Palette match: Canvas `#0B0C10`, Panel `#111318`, Card `#171A21`, Border `#2B2F38`.
- Support `Shift+Enter` for line breaks and `Enter` for message dispatch.

---

### Task 1: Create `ExecutionTimeline.tsx` Component

**Files:**
- Create: `src/components/ExecutionTimeline.tsx`

**Interfaces:**
- Consumes: `events` list
- Produces: Visual vertical timeline graph showing step progression (`● Planning` -> `● Search` -> `● Tool` -> `✔ Complete`).

- [ ] **Step 1: Write `ExecutionTimeline.tsx` component**

- [ ] **Step 2: Verify build**

Run: `npm run build`
Expected: PASS

- [ ] **Step 3: Commit**

```bash
git add src/components/ExecutionTimeline.tsx
git commit -m "feat(ui): add ExecutionTimeline vertical step graph component"
```

---

### Task 2: Create `WelcomeState.tsx` & `ClaudeInputBox.tsx` Components

**Files:**
- Create: `src/components/WelcomeState.tsx`
- Create: `src/components/ClaudeInputBox.tsx`

**Interfaces:**
- Consumes: `onSubmit`, `onQuickAction`
- Produces: Empty workspace onboarding cards and Claude-style rich input container.

- [ ] **Step 1: Write `WelcomeState.tsx` component with quick-start action cards**

- [ ] **Step 2: Write `ClaudeInputBox.tsx` component with action triggers (`+`, `@`, `#`, `/`) and file/audio/web buttons**

- [ ] **Step 3: Verify build**

Run: `npm run build`
Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add src/components/WelcomeState.tsx src/components/ClaudeInputBox.tsx
git commit -m "feat(ui): add WelcomeState and ClaudeInputBox components"
```

---

### Task 3: Integrate Timeline, Welcome State, and Claude Input Box into `ChatView.tsx`

**Files:**
- Modify: `src/components/ChatView.tsx`

**Interfaces:**
- Consumes: `ExecutionTimeline`, `WelcomeState`, `ClaudeInputBox`
- Produces: Enhanced chat interface with role-separated message cards (`👤 You`, `🤖 Planner`, `🔧 Tool`, `🧠 Reasoner`).

- [ ] **Step 1: Update `ChatView.tsx` to render `WelcomeState` when empty**

- [ ] **Step 2: Add `ExecutionTimeline` accordion header to conversation stream**

- [ ] **Step 3: Replace standard message cards with role-separated event cards**

- [ ] **Step 4: Replace old input form with `ClaudeInputBox`**

- [ ] **Step 5: Run build verification**

Run: `npm run build`
Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add src/components/ChatView.tsx
git commit -m "feat(ui): integrate Phase 3 timeline, role-separated event cards, and Claude input box"
```
