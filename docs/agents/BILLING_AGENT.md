# BillingAgent Specification & Guide

`BillingAgent` handles account billing queries, invoice lookups, and subscription management.

---

## ⚙️ Configuration (`configs/local/agents/billing_agent.yaml`)

```yaml
agent:
  name: "BillingAgent"
  description: "Handles billing, invoice queries, and account subscription details."
  model:
    provider: "openai"
    model_id: "gemma-4-e4b"
    temperature: 0.0
```
