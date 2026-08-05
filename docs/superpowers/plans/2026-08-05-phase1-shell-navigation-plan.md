# Phase 1: Shell & Navigation Engine Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement resizable and collapsible three-panel layout (Sidebar, Chat Workspace, Inspector), Cursor-style left sidebar with search, sections, and profile popup menu, header navigation bar with telemetry/status, and bottom global status bar.

**Architecture:** Use custom React state and mouse drag handlers in `App.tsx` for resizable panels with min/max bounds and collapse toggles. Decouple Sidebar sub-components into focused modules (`Sidebar.tsx`, `SidebarProfileMenu.tsx`, `HeaderNav.tsx`, `StatusBar.tsx`).

**Tech Stack:** React, TypeScript, Tailwind CSS, Lucide React icons.

## Global Constraints

- Panel min/max width limits: Sidebar (Min: 220px, Max: 420px, Default: 280px), Inspector (Min: 300px, Max: 600px, Default: 380px).
- Zero external panel resizing libraries; use lightweight React mouse drag handlers.
- Dark theme palette matching: Canvas `#0b0c10`, Border `#1f2937`.

---

### Task 1: Resizable & Collapsible Layout System in `App.tsx`

**Files:**
- Modify: `src/App.tsx`

**Interfaces:**
- Consumes: `useAppStore`, `useUserStore`
- Produces: `leftWidth`, `rightWidth`, `isSidebarCollapsed`, `isInspectorCollapsed`, draggable handle components

- [ ] **Step 1: Update `App.tsx` state and drag logic**

```tsx
// Add width & collapse state with drag event handlers to App.tsx
```

- [ ] **Step 2: Add draggable splitters between Sidebar, Chat, and Inspector**

- [ ] **Step 3: Run dev build verification**

Run: `npm run build`
Expected: PASS with 0 errors.

- [ ] **Step 4: Commit**

```bash
git add src/App.tsx
git commit -m "feat(shell): implement resizable and collapsible three-panel layout"
```

---

### Task 2: Cursor-Style Redesigned Sidebar & User Profile Dropdown

**Files:**
- Create: `src/components/SidebarProfileMenu.tsx`
- Modify: `src/components/Sidebar.tsx`

**Interfaces:**
- Consumes: `useAppStore`, `useUserStore`
- Produces: `SidebarProfileMenu` component, updated `Sidebar` with search filter, pinned/recent list, and triggers drawer.

- [ ] **Step 1: Create `SidebarProfileMenu.tsx`**

Implement profile menu with options: Profile, Preferences, API Keys, Theme, Keyboard Shortcuts, About, Sign Out.

- [ ] **Step 2: Redesign `Sidebar.tsx`**

Integrate search input, `+ New Chat` button, Pinned and Recent sections, and `SidebarProfileMenu`.

- [ ] **Step 3: Verify build**

Run: `npm run build`
Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add src/components/SidebarProfileMenu.tsx src/components/Sidebar.tsx
git commit -m "feat(sidebar): redesign sidebar with search, sections, and profile menu"
```

---

### Task 3: Top Navigation Bar & Global Telemetry Status Bar

**Files:**
- Create: `src/components/HeaderNav.tsx`
- Create: `src/components/StatusBar.tsx`
- Modify: `src/components/ChatView.tsx`

**Interfaces:**
- Consumes: `useAppStore`
- Produces: Header bar with live agent details & status bar at footer. Removes old floating purple action buttons.

- [ ] **Step 1: Create `HeaderNav.tsx` and `StatusBar.tsx`**

- [ ] **Step 2: Integrate into `ChatView.tsx` and `App.tsx`**

- [ ] **Step 3: Verify build**

Run: `npm run build`
Expected: PASS

- [ ] **Step 4: Commit**

```bash
git add -f src/components/HeaderNav.tsx src/components/StatusBar.tsx src/components/ChatView.tsx src/App.tsx
git commit -m "feat(shell): add top navigation bar and global status bar"
```
