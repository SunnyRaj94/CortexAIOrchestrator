# Agent Directory

Agent Studio Backend supports modular, specialized agents. Each agent has its own configuration in `configs/local/agents/` and can be invoked either directly via slash commands (e.g. `/agent <agent_name> <message>`) or orchestrated asynchronously by the Global Planner.

---

## 📚 Available Agents

| Agent Name | Description | Configuration File | Documentation |
|---|---|---|---|
| **RagAgent** | Document indexing, storage, multi-index vector database retrieval, local re-ranking, and HITL CRUD workflow | `configs/local/agents/rag_agent.yaml` | [RAG_AGENT.md](RAG_AGENT.md) |
| **GlobalPlannerAgent** | System query decomposition, DAG task planning, and capability orchestration | `configs/local/agents/global_planner_agent.yaml` | [GLOBAL_PLANNER_AGENT.md](GLOBAL_PLANNER_AGENT.md) |
| **ResearchAgent** | Technical web browsing, DuckDuckGo search, and information synthesis | `configs/local/agents/research_agent.yaml` | [RESEARCH_AGENT.md](RESEARCH_AGENT.md) |
| **BillingAgent** | Billing, invoice query, and account subscription assistant | `configs/local/agents/billing_agent.yaml` | [BILLING_AGENT.md](BILLING_AGENT.md) |

---

## ⚡ Direct Execution vs Global Orchestration

1. **Direct Agent Execution**:
   * Syntax: `/agent <agent_name> <message>`
   * Example: `/agent rag_agent search for salary documents`
   * Behavior: Directly dispatches to the specified target agent capability, bypassing global planning decomposition.

2. **Global Planner Orchestration**:
   * Natural language queries (e.g. *"Find my tax statement and research the latest 2024 tax rules"*) are analyzed by `GlobalPlannerAgent`, decomposed into sub-tasks, and executed across sub-agents in parallel.
