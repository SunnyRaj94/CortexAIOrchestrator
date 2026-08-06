# ResearchAgent Specification & Guide

`ResearchAgent` is specialized for web search, technical browsing, and information synthesis.

---

## 🌟 Key Features

* **DuckDuckGo Web Search**: Uses `web_search` tool with automatic HTTP fallback.
* **Document Inspection**: Inspects local technical files using `view_file`.
* **Report Generation**: Synthesizes technical queries into concise summaries.

---

## ⚙️ Configuration (`configs/local/agents/research_agent.yaml`)

```yaml
agent:
  name: "ResearchAgent"
  description: "Responsible for search, technical web browsing, and information synthesis."
  model:
    provider: "openai"
    model_id: "gemma-4-e4b"
    temperature: 0.1
  tools:
    builtins:
      - "search_web"
      - "view_file"
```
