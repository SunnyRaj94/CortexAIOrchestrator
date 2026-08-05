# Spec: Exposing GlobalPlannerAgent as System-Wide Default API Endpoint

**Date**: 2026-08-05  
**Status**: Proposed  

---

## Objective

Set the 2-Phase `GlobalPlannerAgent` as the default agent exposed across the backend chat streaming APIs (`POST /api/v1/chat/stream` and `GET /api/v1/conversations/{id}/stream`).

---

## Changes Required

1. **Configuration**:
   - Create `configs/local/agents/global_planner_agent.yaml`:
     ```yaml
     agent:
       name: "GlobalPlannerAgent"
       description: "Global Orchestrator Agent using 2-Phase Planning & Capability Orchestration."
       model:
         provider: "openai"
         model_id: "gpt-4o-mini"
         temperature: 0.0
       sandbox:
         max_execution_time_seconds: 300
         max_tool_iterations: 20
         allow_file_write: true
       tools:
         builtins:
           - "file_system"
           - "shell_executor"
           - "code_executor"
           - "search_web"
       system_prompt: |
         You are GlobalPlannerAgent, the main orchestrator agent.
     ```

2. **API Default Agent**:
   - Update `src/agent_studio/api/v1/chat.py`:
     - Change default parameter `agent_name: str = "GlobalPlannerAgent"` in `ChatStreamRequest`, `chat_get_stream`, and `LooseMessageRequest`.

---

## User Review Gate

Please review this proposed update to set `GlobalPlannerAgent` as the default agent across the API endpoints. Let me know if this looks good to proceed to implementation!
