---
phase: 01-three-layer-wiring
plan: 04
subsystem: cli
tags: [typer, rich, dotenv, asyncio, e2e-test]

requires:
  - plan: "01-03"
    provides: "Executor.run(spec) → (ExecutionRun, list[NodeExecution]); SummarizeResult output model"
provides:
  - "`trilayer run <topic>` fully wired: Planner → Executor → SummarizeResult → Rich terminal output"
  - "Missing API key exits 1 with human-readable error"
  - "End-to-end CLI test (mocked) via typer.testing.CliRunner — 2 tests, 33/33 suite passing"
affects:
  - Phase 2 (Executor adaptation wires into same cli.py run command; add Rich progress later in Phase 5)
  - Phase 3 (resume command stub in cli.py ready for wiring)

tech-stack:
  added: []
  patterns:
    - "Lazy imports inside cli command body — avoids pydantic-ai agent construction at CLI import time"
    - "CliRunner().invoke(app, [...]) for e2e CLI tests — synchronous; asyncio.run() inside cli handles async"
    - "patch.object(agent_instance, 'run', AsyncMock) — same pattern as executor tests; works through CLI layer"
    - "os.environ.setdefault at top of test file before any trilayer imports — guards pydantic-ai key check"

key-files:
  created:
    - tests/test_e2e.py
  modified:
    - src/trilayer/cli.py

key-decisions:
  - "Lazy imports (Planner, Executor, SummarizeResult) inside run() body — pydantic-ai constructs agents at import; lazy import defers this to command invocation, avoiding startup cost and key check on --help"
  - "API key check via os.getenv before asyncio.run — fails fast with human-readable error before any LLM calls"

patterns-established:
  - "CLI e2e test pattern: CliRunner + patch.object on agent instances + make_agent_result MagicMock"
  - "SummarizeResult(**node_executions[-1].output) — reconstruct typed result from last NodeExecution dict"

duration: ~10min
started: 2026-04-07T00:00:00Z
completed: 2026-04-07T00:00:00Z
---

# Phase 1 Plan 04: CLI Wiring + End-to-End Test Summary

**`trilayer run <topic>` fully wired end-to-end — Planner → Executor → Rich output — with mocked e2e tests; Phase 1 complete, 33/33 tests passing.**

## Performance

| Metric | Value |
|--------|-------|
| Duration | ~10 min |
| Tasks | 2 completed |
| Files created | 1 |
| Files modified | 1 |
| Deviations | 1 (scope addition, positive) |

## Acceptance Criteria Results

| Criterion | Status | Notes |
|-----------|--------|-------|
| AC-1: CLI run command produces summary output | Pass | CliRunner test confirms output contains SummarizeResult.summary; Rich formatting applied |
| AC-2: Mocked e2e test passes without real API calls | Pass | `test_run_prints_summary` exits 0 with "Test summary text" in output; 0 real API calls |
| AC-3: Missing API key produces clear error | Pass | `test_run_missing_api_key_exits_nonzero` confirms exit_code != 0; typer.echo to stderr |

## Accomplishments

- `trilayer run <topic>` is now a working CLI command: load .env → Planner.plan → asyncio.run(Executor.run) → SummarizeResult → Rich print
- Lazy imports inside the run command body defer pydantic-ai agent construction to invocation time (not CLI startup) — `trilayer --help` is fast and doesn't require ANTHROPIC_API_KEY
- Two e2e CLI tests cover the happy path and the missing-key error path

## Files Created/Modified

| File | Change | Purpose |
|------|--------|---------|
| `src/trilayer/cli.py` | Modified | `run` command wired with Planner → Executor → Rich output; load_dotenv; API key guard |
| `tests/test_e2e.py` | Created | 2 e2e tests via CliRunner with all three agents mocked |

## Decisions Made

| Decision | Rationale | Impact |
|----------|-----------|--------|
| Lazy imports inside `run()` body | pydantic-ai constructs agents (and checks ANTHROPIC_API_KEY) at `Agent()` call time — lazy import defers this so `trilayer --help` works without a key | All future CLI commands should follow same lazy-import pattern if they use agents |
| `SummarizeResult(**node_executions[-1].output)` | NodeExecution.output stores model_dump() dict; reconstruct typed result for attribute access | Phase 4 (SQLModel) stores same dict; same reconstruction pattern will apply |

## Deviations from Plan

### Summary

| Type | Count | Impact |
|------|-------|--------|
| Scope additions | 1 | Positive — extra AC-3 test added |

**Total impact:** Positive addition. Plan specified 1 test; 2 tests written to cover both AC-2 (happy path) and AC-3 (missing key) explicitly.

### Scope Additions

**1. Added `test_run_missing_api_key_exits_nonzero` test**
- **Found during:** Task 2 (test writing)
- **Reason:** AC-3 (missing key exits non-zero) was an acceptance criterion in the plan; adding a test to verify it directly was the right call
- **Impact:** +1 test (33 total vs 32 projected); no boundary violations

## Issues Encountered

None.

## Next Phase Readiness

**Ready:**
- `trilayer run <topic>` works end-to-end — Phase 1 milestone delivered
- `resume`, `inspect`, `runs` stubs in cli.py ready for Phase 3/4 wiring
- All 33 tests passing; clean foundation for Phase 2
- `TRILAYER_MODEL` env var configurable without code change (extract/summarize agents)
- arXiv rate limit (delay_seconds=1.0) already in place

**Concerns:**
- `search_agent` hardcodes `"anthropic:claude-sonnet-4-6"` instead of using `f"anthropic:{MODEL}"` — deprecation warning appears in test output. Minor; doesn't affect correctness. Should fix in Phase 2 agents work.
- Real arXiv + LLM integration untested — requires valid ANTHROPIC_API_KEY in .env for actual smoke test

**Blockers:** None — Phase 2 can begin.

---
*Phase: 01-three-layer-wiring, Plan: 04*
*Completed: 2026-04-07*
