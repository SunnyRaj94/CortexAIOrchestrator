# Phase 4: Developer Tools & System Modals Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create `CommandPalette.tsx`, `SettingsModal.tsx`, and `DeveloperPanel.tsx`, and connect global `⌘K` keyboard listener and header triggers.

**Architecture:** Implement modal overlays for Command Palette and Settings. Integrate Developer Mode tab in `InspectorPanel.tsx`.

**Tech Stack:** React, TypeScript, Tailwind CSS, Lucide React icons.

## Global Constraints

- Global key listener for `⌘K` / `Ctrl+K`.
- Palette match: Canvas `#0B0C10`, Surface Panel `#111318`, Card `#171A21`, Border `#2B2F38`.

---

### Task 1: Create `CommandPalette.tsx` Component

**Files:**
- Create: `src/components/CommandPalette.tsx`

**Interfaces:**
- Consumes: `isOpen`, `onClose`
- Produces: Command palette modal with search, keyboard navigation (`ArrowUp/Down`, `Enter`), and action execution.

- [ ] **Step 1: Write `CommandPalette.tsx` component**

- [ ] **Step 2: Verify build**

Run: `npm run build`
Expected: PASS

- [ ] **Step 3: Commit**

```bash
git add src/components/CommandPalette.tsx
git commit -m "feat(ui): add CommandPalette modal component with ⌘K support"
```

---

### Task 2: Create `SettingsModal.tsx` Component

**Files:**
- Create: `src/components/SettingsModal.tsx`

**Interfaces:**
- Consumes: `isOpen`, `onClose`
- Produces: Tabbed settings modal dialog (Appearance, Backend API, AI Models, Tools, Developer, Shortcuts).

- [ ] **Step 1: Write `SettingsModal.tsx` component**

- [ ] **Step 2: Verify build**

Run: `npm run build`
Expected: PASS

- [ ] **Step 3: Commit**

```bash
git add src/components/SettingsModal.tsx
git commit -m "feat(ui): add tabbed SettingsModal component"
```

---

### Task 3: Create `DeveloperPanel.tsx` Component and Integrate Modals in `App.tsx`

**Files:**
- Create: `src/components/DeveloperPanel.tsx`
- Modify: `src/components/HeaderNav.tsx`
- Modify: `src/App.tsx`

**Interfaces:**
- Consumes: `CommandPalette`, `SettingsModal`, `DeveloperPanel`
- Produces: Fully interactive developer workspace with global `⌘K` shortcut handling.

- [ ] **Step 1: Create `DeveloperPanel.tsx` with raw HTTP/JSON payloads, token breakdown, and latency graph**

- [ ] **Step 2: Add Command Palette trigger icon to `HeaderNav.tsx`**

- [ ] **Step 3: Add `⌘K` keyboard event listener in `App.tsx` and render modals**

- [ ] **Step 4: Run build verification**

Run: `npm run build`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add src/components/DeveloperPanel.tsx src/components/HeaderNav.tsx src/App.tsx
git commit -m "feat(ui): integrate Phase 4 DeveloperPanel, CommandPalette, and SettingsModal"
```
