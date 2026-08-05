# Phase 1: Shell & Navigation Engine Design Specification

## Overview
This specification details Phase 1 of the Agent Studio UI redesign, focusing on transforming the overall shell into a modern, three-panel, highly customizable developer workspace inspired by tools like Cursor, VS Code, and Linear.

---

## 1. Layout & Panel Resizing

### 1.1 Panel Architecture
- **Left Panel (Sidebar)**:
  - Default width: `280px`
  - Min width: `220px`
  - Max width: `420px`
  - Collapse mode: Collapses to `0px` or a `56px` quick rail via toggle `☰`.
- **Center Panel (Workspace / Chat)**:
  - Flexible width (`flex-1`), minimum width `400px`.
- **Right Panel (Inspector)**:
  - Default width: `380px`
  - Min width: `300px`
  - Max width: `600px`
  - Toggleable visibility (Optional/on-demand).

### 1.2 Resizer Handles
- Custom lightweight React mouse drag handlers (`onMouseDown`, `mousemove`, `mouseup`).
- Hover glow with subtle accent highlight.
- Double-click action to reset panel width back to default.

---

## 2. Sidebar Redesign

### 2.1 Top Bar & Search
- Header containing Collapse Toggle `☰`, App Brand `Agent Studio`, and Quick Settings icon `⚙`.
- Quick Search bar with filter functionality for recent conversations.
- Prominent `+ New Chat` action button.

### 2.2 Navigation Sections
- **Pinned Conversations**: Quick access to starred agent sessions.
- **Recent Conversations**: Sorted by last activity with message counts and status indicators.
- **Integrations Rail**: Collapsible groups for Plugins, MCP Servers, and Active Triggers.

### 2.3 Bottom User Profile Menu
- Displays user avatar and name ("Sunny") with a chevron trigger `▼`.
- Context menu dropdown options:
  1. Profile
  2. Preferences
  3. API Keys
  4. Theme
  5. Keyboard Shortcuts
  6. About
  7. Sign Out

---

## 3. Top Navigation & Header Bar

- **Left Section**: Active Conversation Title ("Healthcare Agent"), Edit/Rename button.
- **Center Section**: Connection badge ("Connected • LangGraph"), Model tag ("GPT-5").
- **Right Section**: Runtime counter ("Runtime 2m 13s"), Inspector Panel Toggle Button (`🧠 Inspector`), Execution Trace Toggle (`🔧 Trace`).

---

## 4. Global Telemetry Status Bar

- Clean, persistent footer bar across the bottom of the workspace:
  `Connected • FastAPI • LangGraph • GPT-5 • SSE • 24ms • 18 Tools • Ready`

---

## 5. Floating Action Buttons Cleanup

- Remove bottom-right mobile-style floating purple action buttons.
- Relocate panel toggle triggers cleanly into the top header navigation.
