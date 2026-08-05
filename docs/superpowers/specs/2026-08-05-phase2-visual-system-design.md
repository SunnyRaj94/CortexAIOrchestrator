# Phase 2: Visual System, Hierarchy & Clean Aesthetics Design Specification

## Overview
This specification details Phase 2 of the Agent Studio UI redesign. The objective is to elevate the product polish from a developer tool to a high-end application (like Linear, Claude, or Cursor) by establishing a calm color hierarchy, reducing visual noise, enriching conversation cards, introducing themes, standardizing icon usage, expanding whitespace, and applying fluid micro-animations.

---

## 1. Color Palette & Accent Hierarchy (Point 4)

- **Canvas Background**: `#0B0C10`
- **Panel Surface**: `#111318`
- **Card / Container Surface**: `#171A21`
- **Border Default**: `#2B2F38`
- **Primary Accent (Purple/Indigo)**: `#7C5CFF` (Restricted to primary user actions, active tab selection, active focus rings).
- **Semantic Colors**:
  - **Success Green (`#10B981`)**: Strictly reserved for `✔ Completed` states.
  - **Running Blue (`#3B82F6`)**: Strictly for active agent execution / streaming states.
  - **Warning Orange (`#F59E0B`)**: Reserved for HITL user interventions & pending approvals.
  - **Error Red (`#EF4444`)**: Reserved for failures and exceptions.

---

## 2. Quiet System Events & Dividers (Point 5)

- Eliminate large, loud background block banners for routine workflow events.
- Re-style system event markers into subtle centered divider lines:
  `────────── ✓ Conversation Cleared ──────────`
  `────────── ⚡ Agent Execution Started ──────────`
  `────────── ✔ Agent Execution Completed ──────────`

---

## 3. Rich Conversation Cards (Point 6)

- Upgrade sidebar items from basic single-line text to informative cards:
  - Agent Title (e.g. "Healthcare Agent")
  - Relative Timestamp (e.g. "Yesterday", "2 mins ago")
  - Message counter badge (e.g. "23 msgs")
  - Status badge (e.g. `Running...` in blue or `Completed` in green).

---

## 4. Theme System Foundations (Point 14)

- Introduce theme selection state support:
  - Midnight (Default Dark)
  - Dark High Contrast
  - Cursor Dark
  - Dracula
  - Nord
  - Catppuccin

---

## 5. Icon-First UI & Whitespace Density (Points 18, 19)

- Standardize icon-first labels:
  - `🧠 Thinking`
  - `🔧 Tools`
  - `📄 Artifacts`
  - `📊 Metrics`
  - `🗄 Memory`
  - `🧩 Plugins`
  - `⚙ Settings`
- Increase container padding across inspect views & message wrappers from `16px` (`p-4`) to `24px` (`p-6`).

---

## 6. Micro-Animations (Point 20)

- Add CSS transition primitives:
  - Sidebar collapse: `180ms cubic-bezier(0.4, 0, 0.2, 1)`
  - Message entry: `150ms ease-out fade-in / slide-in`
  - Timeline expand: `200ms ease-in-out`
  - Card hover elevation: `transition-transform duration-150 hover:-translate-y-0.5`
