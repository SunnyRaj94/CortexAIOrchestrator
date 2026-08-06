# Agent Studio Backend 🚀

Universal Agent Execution & Streaming Backend for Agent Studio Console. Built with **FastAPI**, **LangChain**, **Pydantic v2**, and **aiosqlite**.

---

## 🌟 Overview

Agent Studio Backend is an enterprise-grade agent execution system supporting real-time Server-Sent Events (SSE) streaming, Human-In-The-Loop (HITL) tool authorization, user session isolation, dynamic `/agent` slash command overrides, and SQLite persistent event logging.

- **Repository**: [CortexAIOrchestrator](https://github.com/SunnyRaj94/CortexAIOrchestrator.git)
- **Branch**: `backend`

---

## 📐 Global Agent Execution Architecture & Flow

```mermaid
flowchart TD

A[User Input] --> B{Slash Command?}

B -->|Yes| C[Execute Capability Directly]
C -->|Invalid Params| C_ERR[Help & Usage Syntax Guidance]

B -->|No| D[Global Chat Agent]

D --> E[Planner Agent]

E --> F[LangGraph Execution Graph]

F --> G[Research Agent]
F --> H[JIRA Agent]
F --> I[RAG Agent]
F --> J[Python Tool]
F --> K[Web Search]
F --> L[MCP Server]

G --> M[Merge Results]
H --> M
I --> M
J --> M
K --> M
L --> M

C_ERR --> O[UI]
C --> O
M --> N[Global Response]
N --> O
```

### Execution Pipeline Overview
1. **Slash Command Fast-Path Router:** Prompts starting with `/` (e.g. `/jira`, `/python`) bypass LLM planning to execute capability functions directly. On argument validation failures, returns immediate syntax usage guidance.
2. **LangGraph Global Agent Orchestration:** Natural language inputs enter a stateful LangGraph pipeline:
   - **Planner Agent Node:** Breaks input into a structured DAG task plan.
   - **Parallel Sub-Agent Execution Nodes:** Asynchronous fan-out execution across Research, JIRA, RAG, Python, Web Search, and MCP sub-agents.
   - **Merge Results Node:** Aggregates and synthesizes sub-agent outputs into a unified response for UI streaming while preserving backward API compatibility.

---

## 🤖 Agent Directory

Agent Studio Backend supports modular specialized agents. Each agent has its own configuration in `configs/local/agents/` and can be invoked either directly via slash commands (e.g. `/agent <agent_name> <message>`) or orchestrated asynchronously by the Global Planner.

For detailed agent documentation, configuration specs, and usage examples, see **[docs/agents/README.md](docs/agents/README.md)**:

| Agent Name | Description | Configuration File | Specification & Guide |
|---|---|---|---|
| **RagAgent** | Document storage, multi-index ChromaDB vector DB, local re-ranking (`nomic-embed-text` + `CrossEncoder`), & HITL CRUD workflow | [`configs/local/agents/rag_agent.yaml`](configs/local/agents/rag_agent.yaml) | 👉 **[docs/agents/RAG_AGENT.md](docs/agents/RAG_AGENT.md)** |
| **GlobalPlannerAgent** | System query decomposition, DAG task planning, & capability orchestration | [`configs/local/agents/global_planner_agent.yaml`](configs/local/agents/global_planner_agent.yaml) | 👉 **[docs/agents/GLOBAL_PLANNER_AGENT.md](docs/agents/GLOBAL_PLANNER_AGENT.md)** |
| **ResearchAgent** | Technical web browsing, DuckDuckGo search, & information synthesis | [`configs/local/agents/research_agent.yaml`](configs/local/agents/research_agent.yaml) | 👉 **[docs/agents/RESEARCH_AGENT.md](docs/agents/RESEARCH_AGENT.md)** |
| **BillingAgent** | Billing, invoice query, & account subscription assistant | [`configs/local/agents/billing_agent.yaml`](configs/local/agents/billing_agent.yaml) | 👉 **[docs/agents/BILLING_AGENT.md](docs/agents/BILLING_AGENT.md)** |

---

## 🏗️ Project Architecture

```
AgentStudioBE/
├── configs/               # Agent configuration YAML files (system prompts, tools)
│   └── local/agents/      # Local agent configs (e.g. research_agent.yaml)
├── data/                  # SQLite database (agent_studio.db) & runtime logs
├── docs/                  # Technical documentation & detailed API specs
│   └── API_DOCUMENTATION.md  # Complete API reference guide
├── notebooks/             # Interactive Jupyter Notebook API guides
│   └── apis/              # 01_health_check through 07_users notebooks & FRONTEND_API_GUIDE.md
├── src/agent_studio/      # Source code
│   ├── api/v1/            # FastAPI REST & SSE routers
│   ├── agents/            # Sandboxed agent executor & streaming loop
│   ├── core/              # Config, HITL manager, slash commands, logging, queues
│   ├── interfaces/        # Session manager abstract interfaces
│   ├── models/            # Pydantic schemas (Chat, User, HITL, Events)
│   ├── providers/         # SQLite session & event storage
│   └── tools/             # Built-in tools (web_search with DuckDuckGo fallback)
└── tests/                 # Pytest test suite
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+
- `uv` (recommended) or `pip` / `venv`

### 2. Environment Setup

Clone the repository and set up a virtual environment:

```bash
# Using uv (Recommended)
uv venv
source .venv/bin/activate
uv pip install -e .

# OR using standard Python venv
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 3. Environment Variables

Create a `.env` file in the project root (copied from `.env.example`):

```bash
cp .env.example .env
```

Ensure your `.env` contains your OpenAI / LLM API key and configuration:

```env
OPENAI_API_KEY=your_openai_api_key_here
SQLITE_DB_PATH=data/agent_studio.db
LOG_LEVEL=INFO
```

---

## 🏃 Running the Server

Start the FastAPI development server using `uvicorn`:

```bash
uvicorn agent_studio.main:app --reload --host 127.0.0.1 --port 8000
```

The API will be available at:
- **Base URL**: `http://localhost:8000`
- **Swagger Interactive Docs**: `http://localhost:8000/docs`
- **ReDoc API Specs**: `http://localhost:8000/redoc`

---

## 🧪 Running Tests

Run the test suite using `pytest`:

```bash
# Run unit & integration tests
.venv/bin/pytest -v

# Run specific test modules
.venv/bin/pytest tests/test_slash_agent_command.py tests/test_executor_streaming.py -v
```

---

## 📚 Interactive Notebook Guides

You can test every API endpoint using pre-built Jupyter notebooks located in `notebooks/apis/`:

| Notebook | Topic |
|---|---|
| [`01_health_check.ipynb`](notebooks/apis/01_health_check.ipynb) | System Health Check |
| [`02_conversations.ipynb`](notebooks/apis/02_conversations.ipynb) | Conversation CRUD |
| [`03_events.ipynb`](notebooks/apis/03_events.ipynb) | Event History & Timeline |
| [`04_chat_streaming.ipynb`](notebooks/apis/04_chat_streaming.ipynb) | SSE Chat & Input Streaming |
| [`05_hitl_approval.ipynb`](notebooks/apis/05_hitl_approval.ipynb) | Human-In-The-Loop Authorization |
| [`06_slash_commands.ipynb`](notebooks/apis/06_slash_commands.ipynb) | Slash Command Execution |
| [`07_users.ipynb`](notebooks/apis/07_users.ipynb) | User Registration & Management |

For frontend integration instructions, see [`docs/API_DOCUMENTATION.md`](docs/API_DOCUMENTATION.md) and [`notebooks/apis/FRONTEND_API_GUIDE.md`](notebooks/apis/FRONTEND_API_GUIDE.md).

---

## 📄 Documentation

For full API specifications, JSON payloads, cURL examples, and event stream lifecycle, refer to:
👉 **[docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md)**
