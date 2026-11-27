# ARCHITECTURE.md: Agent Semantic Cache Coherency Layer (ASCCL)

## 1. High-Level System Topology

The ASCCL acts as a transparent middleware proxy between the LLM Orchestrator (LangChain/LlamaIndex) and the Tool/Model execution layer. It intercepts request payloads, generates semantic fingerprints, and performs vector-space lookups.

```mermaid
graph TD
    A[Agent Orchestrator] -->|Request| B[ASCCL Middleware]
    B --> C{Semantic Lookup}
    C -->|Cache Hit| D[Response Cache]
    C -->|Cache Miss| E[LLM/Tool Execution]
    E -->|Store Result| D
    D -->|Return| B
    B -->|Response| A
    F[SQLite Vector Store] <--> D
    G[FastAPI Dashboard] -.->|Monitor| D
```

## 2. Tech Stack Rationale

*   **Python 3.11+**: Utilizes `TaskGroup` for concurrent cache invalidation and `Self` type hinting for fluent builder patterns.
*   **Pydantic v2**: Core data validation engine; utilizes Rust-based parsing for high-throughput serialization of embedding vectors.
*   **SQLite (w/ sqlite-vss)**: Chosen for local-first, zero-latency vector similarity search. Eliminates network overhead of external vector DBs (Pinecone/Milvus) for edge-deployed agents.
*   **FastAPI**: Asynchronous-native framework for the management dashboard; provides non-blocking hooks for cache telemetry.
*   **Tailwind CSS**: Utility-first styling for the dashboard, ensuring minimal CSS bundle size and rapid UI iteration for cache hit-rate visualization.
*   **Sentence-Transformers (ONNX Runtime)**: Used for local embedding generation to ensure data privacy and sub-10ms latency.

## 3. Module & Directory Layout

```text
asccl/
├── core/
│   ├── engine.py        # Similarity search logic & thresholding
│   ├── embedding.py     # ONNX-based vectorization
│   └── storage.py       # SQLite/VSS interface
├── middleware/
│   └── fastapi.py       # Interceptor implementation
├── schemas/
│   └── models.py        # Pydantic v2 cache entry definitions
├── api/
│   └── dashboard.py     # FastAPI routes for monitoring
├── static/              # Tailwind-compiled assets
└── tests/               # Unit/Integration test suite
```

## 4. Data Flow & Component Interaction Pipeline

1.  **Ingestion**: Incoming request is normalized (JSON canonicalization).
2.  **Fingerprinting**: The request payload is passed to the `EmbeddingEngine`. A 384/768-dim vector is generated.
3.  **Similarity Search**: `StorageEngine` executes a `k-NN` query against the SQLite VSS index using the configured `cosine_similarity` threshold (default: 0.95).
4.  **Staleness Check**: If a hit occurs, the `TTL` field is evaluated against `datetime.utcnow()`.
    *   If `Expired`: Trigger background re-fetch and return stale data (if `soft_ttl` enabled) or block.
    *   If `Valid`: Return cached payload immediately.
5.  **Eviction**: A background `AsyncIO` task runs on a cron-like interval to prune records exceeding the `max_ttl` or LRU capacity limits.

## 5. Security & Boundary Isolation

*   **Memory Isolation**: The cache layer operates in a separate process space from the Agent Orchestrator to prevent memory-leak propagation.
*   **Input Sanitization**: All incoming prompts are sanitized via `Pydantic` models before vectorization to prevent prompt-injection attacks from poisoning the cache.
*   **Boundary Enforcement**: The `ASCCL` does not store raw PII. All stored data is hashed or encrypted at rest using `cryptography.fernet` if the `ENCRYPTION_KEY` environment variable is present.
*   **Rate Limiting**: The FastAPI dashboard is protected by `slowapi` to prevent brute-force cache-probing attacks.
*   **Read-Only Operations**: The dashboard interface is strictly read-only for production environments; write-access to cache invalidation requires an `ADMIN_API_KEY` header.