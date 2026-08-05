# Phase 3: Conversation Stream, Execution Timeline & Input Experience Design Specification

## Overview
This specification details Phase 3 of the Agent Studio UI overhaul, focusing on elevating the central workspace interaction: event-separated message cards, a vertical step-by-step execution timeline, rich welcoming empty states, and a Claude-inspired interactive prompt input box.

---

## 1. Event-Separated Message Cards (Point 9)

Distinct visual identities for each event role in the telemetry stream:
- **User Prompt (`👤 You`)**: Clean card with subtle border and blue/purple highlight.
- **Planner Agent (`🤖 Planner`)**: Dedicated card showing active strategy or decomposition steps.
- **Tool Executions (`🔧 Tool Call`)**: Distinct expandable card with input/output tabs.
- **Reasoner Agent (`🧠 Reasoner / Thinking`)**: Monospace styled card with subtle glowing border.
- **Final Response (`🤖 Assistant`)**: Styled markdown response block with action copy buttons.

---

## 2. Execution Timeline Component (Point 10)

A collapsible node graph timeline rendering agent progression:
- Nodes: `● Planning` ➔ `● Web Search` ➔ `● Python Code` ➔ `✔ Complete`
- Connected by vertical guideline tracks (`│`).
- Live pulse indicator on current running node (`● Searching...`).

---

## 3. Welcome & Empty Workspace Cards (Point 15)

When a conversation has 0 messages or when no conversation is selected:
- Headline: `👋 Welcome to Agent Studio`
- Subtitle: `What would you like to build today?`
- Action Cards:
  1. `[⚡ New Agent Workflow]`
  2. `[📁 Import Workflow Schema]`
  3. `[📄 Upload Context Files]`
  4. `[💡 Browse Agent Examples]`

---

## 4. Claude-Style Input Box (Point 16)

Upgrade the input box container:
- Top Toolbar: Quick insert buttons (`+ Context`, `@ Agent`, `# Variable`, `/ Slash Command`)
- Main Textarea: Multi-line support with auto-expand (`Shift+Enter` for newline, `Enter` to submit).
- Bottom Actions:
  - Left: `📎 Attach File`, `🎤 Voice Input`, `📷 Image Input`, `🌐 Web Search Enable`
  - Right: Model selector pill (`GPT-5`) & Send button.
