# Architecture Spec: Modular ResearchAgent (Simple vs Deep Research & File Persistence)

**Date**: 2026-08-05  
**Status**: Proposed  

---

## Executive Summary

Modularize `ResearchAgent` into its own directory under `src/agent_studio/agents/research/`.

`ResearchAgent` will support:
1. **Simple vs Deep Research Modes**:
   - **Simple Research**: Performs 1-2 focused web queries.
   - **Deep Research**: Performs multiple iterative web queries to explore complex topics thoroughly.
2. **File System Integration**:
   - If requested by the user or Planner, saves research findings to disk via `file_system` (`write`).
   - Otherwise, compiles a clean Markdown summary.

---

## Directory Structure

```text
src/agent_studio/agents/research/
├── __init__.py
├── agent.py               # ResearchAgent implementation
├── prompt.py              # System prompt guidelines
└── schemas.py             # Input/Output schemas
```

---

## Sub-Agent Capability Integration

`SubAgentCapability` in `src/agent_studio/agents/__init__.py` will delegate `execute()` to `ResearchAgent.execute_research()` when invoked by the Orchestrator Engine.

---

## User Review Gate

Please review this design spec for the modular `ResearchAgent`. Let me know if you approve so we can proceed to implementation!
