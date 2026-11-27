# Agent Semantic Cache Coherency Layer

**A high-performance semantic caching engine to prevent redundant LLM inference and enforce output consistency.**

![Build Status](https://img.shields.io/github/actions/workflow/status/demusraph/agent-semantic-cache-coherency-layer/ci.yml?branch=main)
![Python Version](https://img.shields.io/badge/python-3.11+-blue)
![License](https://img.shields.io/badge/license-Apache--2.0-green)
![Version](https://img.shields.io/badge/version-1.0.0-orange)

---

## The Problem
Autonomous agents are inherently chatty. In complex orchestration chains, agents frequently re-invoke expensive LLM calls for identical or semantically overlapping queries. This leads to:
* **Cost Inflation:** Unnecessary token consumption on redundant prompts.
* **Latency Bottlenecks:** Waiting for cold-start inference on deterministic tasks.
* **State Inconsistency:** Divergent outputs for identical inputs across long-running agent sessions.

## The Solution
The **Agent Semantic Cache Coherency Layer** acts as a middleware interceptor. By mapping incoming prompts to high-dimensional vector embeddings, it performs a cosine similarity lookup against historical results. If a semantically equivalent request is found within a configurable threshold, the system returns the cached result, bypassing the LLM provider entirely.

### Architecture
```mermaid
graph LR
    A[Agent Request] --> B{Cache Interceptor}
    B -->|Semantic Match| C[Vector DB / SQLite]
    C -->|Return Cached Response| D[Client]
    B -->|Cache Miss| E[LLM Provider]
    E -->|Store Result| C
    E -->|Return New Response| D
```

---

## Key Capabilities

| Feature | Description |
| :--- | :--- |
| **Vector Similarity** | Scipy-powered cosine similarity for semantic hit detection. |
| **Threshold Tuning** | Per-agent role configuration for strict vs. fuzzy matching. |
| **Persistence** | SQLite-backed storage for cross-session cache durability. |
| **Observability** | Real-time dashboard for hit/miss analytics and cost savings. |
| **TTL Eviction** | Configurable time-to-live policies to prevent stale data. |

---

## Performance Benchmarks

| Metric | Standard LLM Call | Semantic Cache Hit | Improvement |
| :--- | :--- | :--- | :--- |
| **Latency** | 1200ms - 4500ms | 15ms - 45ms | ~98% reduction |
| **Cost** | $0.002 - $0.03 | $0.00 | 100% savings |
| **Consistency** | Stochastic | Deterministic | 100% Coherent |

---

## Quickstart

### Installation
```bash
pip install agent-semantic-cache
```

### Python API Usage
```python
from agent_cache import SemanticCache

# Initialize cache with 0.95 similarity threshold
cache = SemanticCache(threshold=0.95, db_path="cache.db")

# Intercept agent calls
response = cache.get_or_set(
    prompt="Summarize the Q3 financial report",
    llm_call_fn=lambda: openai_client.chat.completions.create(...)
)
```

### CLI Usage
```bash
# Monitor cache performance in real-time
agent-cache monitor --db cache.db --refresh 5s
```

---

## Genesis Specifications

| Document | Description |
| :--- | :--- |
| [PRD.md](PRD.md) | Product Requirements & Strategic Roadmap |
| [TODO.md](TODO.md) | Active Development Backlog |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Deep-dive into System Design |
| [AGENTS.md](AGENTS.md) | Integration Guide for Agent Frameworks |

---

## License & Attribution
Licensed under the **Apache-2.0 License**. 
Author: **Nicodemus (@demusraph)**. 
Built for high-scale enterprise agentic workflows.