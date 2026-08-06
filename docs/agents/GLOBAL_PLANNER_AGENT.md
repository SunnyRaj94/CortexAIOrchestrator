# GlobalPlannerAgent Specification & Guide

`GlobalPlannerAgent` is the primary task decomposition and orchestration agent in `AgentStudioBE`. It analyzes incoming user prompts, discovers active capabilities in `capability_registry`, and produces a structured Directed Acyclic Graph (DAG) `ExecutionPlan`.

---

## 🌟 Key Responsibilities

* **Query Analysis**: Interprets complex user goals and determines intent.
* **Capability Discovery**: Inspects all registered sub-agents, MCP servers, and tools.
* **DAG Plan Generation**: Generates JSON execution plans with task dependencies and inputs.
* **Execution Engine Handoff**: Hands the plan to `ExecutionEngine` for parallel task dispatch and result aggregation.

---

## ⚙️ Configuration (`configs/local/agents/global_planner_agent.yaml`)

```yaml
agent:
  name: "GlobalPlannerAgent"
  description: "Decomposes complex requests into executable multi-step plans and orchestrates sub-agents."
  model:
    provider: "openai"
    model_id: "gemma-4-e4b"
    temperature: 0.0
```
