---
phase: 01-three-layer-wiring
plan: 03
subsystem: agents-executor
tags: [pydantic-ai, arxiv, agents, executor, structured-output, mocking]

requires:
  - plan: "01-02"
    provides: "Planner.plan() → GraphSpec with stable node IDs; conftest fixtures"
provides:
  - Three pydantic-ai agents: search_agent (with arXiv tool), extract_agent, summarize_agent
  - Structured output models: Paper, SearchResult, PaperExtraction, ExtractResult, SummarizeResult
  - Executor class: async run(spec) → (ExecutionRun, list[NodeExecution]) with linear walk
  - 13 passing executor tests (all mocked)
affects:
  - 01-04 (CLI run command calls Executor().run(spec); final output is SummarizeResult)
  - Phase 2 (Executor mutation logic extends this Executor)
  - Phase 4 (SQLModel wraps ExecutionRun + NodeExecution — same models, already used here)

tech-stack:
  added: []
  patterns:
    - "os.environ.setdefault for test API keys — set BEFORE imports in conftest.py"
    - "patch.object(agent, 'run', AsyncMock) — not patch('module.name') — to intercept AGENT_DISPATCH dict"
    - "AGENT_DISPATCH dict keyed by node.config['role'] for Executor dispatch"
    - "output.model_dump() for output chaining between nodes"

key-files:
  created:
    - src/trilayer/agents/__init__.py
    - tests/test_executor.py
  modified:
    - src/trilayer/executor/__init__.py
    - tests/conftest.py

key-decisions:
  - "pydantic-ai 1.77+ uses output_type= not result_type= — renamed in this version"
  - "patch.object on actual agent instances, not module names — AGENT_DISPATCH holds direct references"
  - "os.environ.setdefault('ANTHROPIC_API_KEY', 'test-key') in conftest before imports — pydantic-ai validates key at Agent construction"
  - "MODEL from TRILAYER_MODEL env var (default: anthropic:claude-3-5-sonnet-latest) — configurable without code change"

patterns-established:
  - "Executor dispatch: AGENT_DISPATCH[node.config['role']] maps to pydantic-ai Agent"
  - "Output chaining: ne.output = result.output.model_dump(); current_input = ne.output"
  - "Prompt format: '{description}\n\nInput:\n{json.dumps(current_input, indent=2)}'"
  - "Test mocking: patch.object(agent_instance, 'run', AsyncMock(return_value=make_agent_result(output)))"

duration: ~25min
started: 2026-04-06T00:00:00Z
completed: 2026-04-06T00:00:00Z
---

# Phase 1 Plan 03: Node Agents + Executor Linear Walk Summary

**Three pydantic-ai agents (search/extract/summarize) with structured output models and an arXiv tool, plus an Executor that walks GraphSpec nodes linearly, dispatching by role and chaining outputs — 31/31 tests pass, all mocked.**

## Performance

| Metric | Value |
|--------|-------|
| Duration | ~25 min |
| Tasks | 3 completed |
| Files created | 2 |
| Files modified | 2 |
| Deviations | 3 (all auto-fixed) |

## Acceptance Criteria Results

| Criterion | Status | Notes |
|-----------|--------|-------|
| AC-1: Agents module exports correct types and instances | Pass | All imports resolve; output_type set correctly on each agent |
| AC-2: Executor walks all nodes linearly and chains outputs | Pass | 3 NodeExecutions in order, output chaining confirmed by test assertions |
| AC-3: 13 executor tests pass with no real API calls | Pass | 31/31 total tests pass including 18 from 01-02 |

## Accomplishments

- All three pydantic-ai agents functional with structured Pydantic output types — ready for real LLM calls in Plan 01-04
- arXiv search tool wired on `search_agent` with `delay_seconds=1.0` per PROJECT.md constraint
- Executor linear walk complete: dispatch by role, output chaining, ExecutionRun + NodeExecution tracking, FAILED status on exception
- `TRILAYER_MODEL` env var makes model selection configurable without code change

## Files Created/Modified

| File | Change | Purpose |
|------|--------|---------|
| `src/trilayer/agents/__init__.py` | Created | Output models + three Agent instances with arXiv tool |
| `src/trilayer/executor/__init__.py` | Created | Executor linear walker with AGENT_DISPATCH |
| `tests/conftest.py` | Modified | Added execution_graph + mock output fixtures; ANTHROPIC_API_KEY env shim |
| `tests/test_executor.py` | Created | 13 tests across 4 classes |

## Decisions Made

| Decision | Rationale | Impact |
|----------|-----------|--------|
| `output_type=` not `result_type=` | pydantic-ai 1.77+ renamed this parameter | Must use `output_type=` in all future agent definitions |
| `patch.object(agent_instance, "run", ...)` | AGENT_DISPATCH dict holds direct references to agent objects at import time; module-name patching doesn't intercept them | All executor tests use `patch.object` pattern |
| `os.environ.setdefault` before imports | pydantic-ai instantiates AnthropicProvider at Agent construction time, failing if key absent | Set dummy key before any `trilayer.agents` import in test files |

## Deviations from Plan

### Summary

| Type | Count | Impact |
|------|-------|--------|
| Auto-fixed | 3 | Essential compatibility fixes, no scope change |

### Auto-fixed Issues

**1. `result_type=` → `output_type=`**
- **Found during:** Task 1 (import of agents module)
- **Issue:** pydantic-ai 1.77.0 removed the `result_type` kwarg; now uses `output_type`
- **Fix:** Replaced all three agent definitions
- **Verification:** Import succeeds without UserError

**2. `ANTHROPIC_API_KEY` required at Agent construction**
- **Found during:** Task 3 (pytest conftest import)
- **Issue:** pydantic-ai creates the AnthropicProvider at `Agent()` call time, not at `.run()` time
- **Fix:** `os.environ.setdefault("ANTHROPIC_API_KEY", "test-key-not-used-in-tests")` at top of conftest.py before imports
- **Verification:** conftest loads without UserError

**3. Mock interception: `patch.object` vs `patch` by name**
- **Found during:** Task 3 (first test run — all dispatch/chaining tests failed)
- **Issue:** `patch("trilayer.executor.search_agent")` replaces the module attribute, but `AGENT_DISPATCH` dict already captured the original object reference at import time — patches don't affect it
- **Fix:** `patch.object(search_agent, "run", AsyncMock(...))` patches the method on the actual instance both `AGENT_DISPATCH` and the module name point to
- **Verification:** 13/13 tests pass, 0 real API calls

## Next Phase Readiness

**Ready:**
- All three agents importable and configured — Plan 01-04 just needs to call `Executor().run(spec)` and print `SummarizeResult.summary`
- `NodeExecution.output` contains `.model_dump()` of each agent's structured result — ready for Phase 4 SQLite persistence
- arXiv rate limit constraint already handled (`delay_seconds=1.0`)
- `TRILAYER_MODEL` env var ready for `.env` configuration

**Concerns:**
- `EdgeSpec.payload_type` is still a string descriptor only — the Executor doesn't enforce that search output matches the declared `SearchResult` payload type on the edge. This is acceptable for Phase 1 but should be noted for Phase 3.
- Real arXiv + LLM integration untested until Plan 01-04. The `ANTHROPIC_API_KEY` in `.env` must be valid for the end-to-end test to work.

**Blockers:** None

---
*Phase: 01-three-layer-wiring, Plan: 03*
*Completed: 2026-04-06*
