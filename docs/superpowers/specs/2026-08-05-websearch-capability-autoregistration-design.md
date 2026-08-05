# Architecture Spec: WebSearch Capability Conversion & Builtin Tool Auto-Registration

**Date**: 2026-08-05  
**Status**: Proposed  

---

## Executive Summary

Currently, `web_search.py` inherits from LangChain's `BaseTool` directly and handles low-level callback hooks manually. In addition, built-in tools (`FileSystemTool`, `ShellExecutorTool`, `CodeExecutorTool`) are manually registered line-by-line inside `SandboxedAgentExecutor`.

This spec proposes:
1. Converting `WebSearchTool` to subclass `Capability` (`CapabilityType.TOOL`) with structured `input_schema` and configurable `requires_hitl`.
2. Providing a clean `register_all_builtins()` function inside `src/agent_studio/tools/__init__.py` to automatically register all built-in capabilities into `capability_registry`.

---

## Proposed Component Specification

### 1. `WebSearchTool` (`src/agent_studio/tools/web_search.py`)

```python
import httpx
from bs4 import BeautifulSoup
from typing import Dict, Any
from agent_studio.capabilities.base import Capability, CapabilityType

class WebSearchTool(Capability):
    id: str = "web_search"
    name: str = "Web Search Tool"
    type: CapabilityType = CapabilityType.TOOL
    description: str = "Perform DuckDuckGo/Bing web queries to fetch matching organic search results."
    input_schema: Dict[str, Any] = {
        "query": "Search query string (required)"
    }
    requires_hitl: bool = True

    async def execute(self, inputs: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        query = inputs.get("query", "")
        # Execution logic scraping DuckDuckGo HTML
        ...
```

### 2. Auto-Registration (`src/agent_studio/tools/__init__.py`)

```python
from agent_studio.capabilities.registry import capability_registry
from agent_studio.tools.file_system import FileSystemTool
from agent_studio.tools.shell_executor import ShellExecutorTool
from agent_studio.tools.code_executor import CodeExecutorTool
from agent_studio.tools.web_search import WebSearchTool

def register_all_builtins() -> None:
    """Automatically register all core built-in tool capabilities into the central registry."""
    capability_registry.register(FileSystemTool())
    capability_registry.register(ShellExecutorTool())
    capability_registry.register(CodeExecutorTool())
    capability_registry.register(WebSearchTool())

__all__ = [
    "FileSystemTool",
    "ShellExecutorTool",
    "CodeExecutorTool",
    "WebSearchTool",
    "register_all_builtins",
]
```

### 3. Clean Executor Integration (`src/agent_studio/agents/executor.py`)

In `SandboxedAgentExecutor.__init__`:
```python
from agent_studio.tools import register_all_builtins

# Auto-register all core tool capabilities once
register_all_builtins()
```

---

## User Review Gate

Please review this design spec for converting `WebSearchTool` to a `Capability` and providing `register_all_builtins()`. Let me know if you approve so we can proceed to the implementation plan!
