# Phase 4: Developer Tools & System Modals Design Specification

## Overview
This specification details Phase 4 of the Agent Studio UI overhaul, introducing developer productivity utilities: a modal Command Palette (`⌘K`), a tabbed Settings dialog, and a collapsible Developer Inspection mode.

---

## 1. Command Palette (`CommandPalette.tsx` - Point 12)

- Triggered by pressing `⌘K` (Mac) or `Ctrl+K` (Windows/Linux) or clicking the command icon.
- Features:
  - Search input with auto-focus.
  - Keyboard navigation (`ArrowUp`, `ArrowDown`, `Enter`, `Escape`).
  - Action list grouped into categories:
    - **Conversations**: Search, New Chat, Clear Active.
    - **System & Runtime**: Switch to Live SSE Backend, Switch to Mock Simulator.
    - **Panels**: Toggle Inspector (`🧠`), Toggle Tracer (`🔧`), Toggle Developer Mode (`💻`).
    - **Preferences**: Open Settings, Theme Selector.

---

## 2. Settings Modal (`SettingsModal.tsx` - Point 13)

- Modal overlay dialog with left tab navigation:
  1. **Appearance**: Theme selection (Midnight Dark, High Contrast, Cursor, Dracula, Nord).
  2. **Backend API**: API Base URL config, Mock mode toggle, API Keys.
  3. **AI Models**: Model selection (GPT-5, Claude 3.5 Sonnet, Llama-3).
  4. **Tools & Plugins**: Enabled MCP servers, Webhooks.
  5. **Developer & Logs**: Verbose SSE logging toggle, Raw payload view.
  6. **Shortcuts**: Cheat sheet for keyboard shortcuts (`⌘K`, `Shift+Enter`, `Esc`).

---

## 3. Collapsible Developer Telemetry Panel (`DeveloperPanel.tsx` - Point 17)

- Accessible from the Inspector panel or Command Palette.
- Technical inspection tabs:
  - **HTTP/SSE Payload**: Raw JSON viewer with copy action.
  - **Telemetry Tokens**: Token count per step, total session tokens, estimated cost.
  - **Latency Graph**: Network & model execution time breakdown (e.g. 12ms network + 340ms inference).
