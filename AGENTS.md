# AGENTS.md: Agent Semantic Cache Coherency Layer

## 1. Project Overview & Core Mission
The **Agent Semantic Cache Coherency Layer** provides a distributed, low-latency synchronization primitive for LLM-based agentic workflows. Its mission is to ensure that semantic embeddings and their associated metadata remain consistent across heterogeneous cache nodes (Redis/In-Memory) during high-concurrency vector operations.

**Core Objectives:**
*   **Atomic Invalidation:** Guarantee O(1) cache invalidation for semantic clusters.
*   **Eventual Consistency:** Implement CRDT-based state reconciliation for distributed vector stores.
*   **Zero-Copy Serialization:** Utilize `msgpack` for high-throughput inter-node communication.

## 2. Local PowerShell Commands
All operations must be executed from the project root. Ensure `venv` is activated.

*   **Setup:** `python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt; pip install -e .`
*   **Test:** `pytest tests/ --cov=src --cov-report=term-missing --durations=10`
*   **Run:** `python -m src.main --config ./config/prod.yaml --log-level INFO`
*   **Lint:** `mypy src/ --strict; flake8 src/; black --check src/`
*   **Clean:** `Get-ChildItem -Path . -Include __pycache__,.pytest_cache,.mypy_cache -Recurse | Remove-Item -Force -Recurse`

## 3. Engineering Invariants
*   **Zero-Placeholder Mandate:** No `TODO`, `FIXME`, or `// TODO` comments allowed in production code. If a feature is incomplete, it must be gated by a `NotImplementedError` or a feature flag.
*   **Typing Strictness:** Every function, method, and class attribute must have explicit type annotations. Use `typing.Final`, `typing.Protocol`, and `typing.Optional` where applicable. `mypy --strict` must return zero errors.
*   **CRLF/LF Preservation:** Repository enforces `LF` line endings. Ensure `.gitattributes` is respected.
*   **Modular Decoupling:** Business logic must remain agnostic of the transport layer (Redis vs. Memory). Use Dependency Injection for all IO-bound operations.
*   **Exception Handling:** No bare `except:` blocks. Catch specific exceptions and wrap them in custom `CacheCoherencyError` hierarchies.

## 4. Self-Healing & Error Recovery Protocol
When an agent encounters a runtime failure or a test regression:

1.  **Traceback Analysis:**
    *   Locate the `src/exceptions.py` definition.
    *   If the error is a `ConsistencyViolationError`, inspect the `state_vector` dump in the logs.
    *   If the error is a `SerializationError`, verify the `msgpack` schema against the `models.py` definition.
2.  **Local Reproduction:**
    *   Create a minimal reproduction script in `tests/repro/repro_<issue_id>.py`.
    *   Execute: `pytest tests/repro/repro_<issue_id>.py`.
3.  **Fix Implementation:**
    *   Apply the fix.
    *   Run `mypy` and `pytest` locally.
    *   If the fix involves a state transition, update the `StateTransitionGraph` documentation in `ARCHITECTURE.md`.
4.  **Verification:**
    *   Run the full test suite. If the regression persists, revert and re-evaluate the architectural assumption.

## 5. Definition of Done (DoD) Quality Gate
A task is only considered complete when the following conditions are met:

1.  **Code Coverage:** Unit test coverage is $\ge 95\%$.
2.  **Static Analysis:** `mypy --strict` passes with zero warnings.
3.  **Performance:** P99 latency for cache invalidation is $< 5ms$ under a load of 1000 req/s.
4.  **Documentation:** All public-facing APIs are documented with Google-style docstrings, including `Args`, `Returns`, and `Raises` sections.
5.  **Peer Review:** Code has been audited for race conditions (specifically in the `SyncManager` module).
6.  **Integration:** The feature is successfully integrated into the CI/CD pipeline without breaking existing `main` branch builds.