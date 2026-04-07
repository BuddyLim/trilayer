---
phase: 02-executor-adaptation
plan: 02
subsystem: executor
tags: [pydantic-ai, mutation, graph, adaptation, retry]

requires:
  - plan: "02-01"
    provides: "AdaptationTrigger.evaluate(role, output) → MutationReason | None; GraphMutation model in execution.py"
provides:
  - "Executor.run() returns 3-tuple: (ExecutionRun, list[NodeExecution], list[GraphMutation])"
  - "Executor calls AdaptationTrigger.evaluate() after each node; on non-None reason: inserts retry node, rewires edges, logs GraphMutation"
  - "GraphMutation log populated with mutation_type='insert_node', reason, before/after ExecutionGraph snapshots"
  - "12 new mutation tests + 13 existing executor tests updated and green"
affects:
  - 02-03 (end-to-end test exercises full trigger → mutation path with real LLM; verifies before/after diff)
  - 04-02 (mutation log needs to be persisted alongside NodeExecution records)

tech-stack:
  added: []
  patterns:
    - "Executor accepts optional AdaptationTrigger in __init__ — dependency injection for test isolation"
    - "Index-based while loop over execution_graph.nodes — supports mid-run node insertion without skipping inserted nodes"
    - "node_input saved before each node execution — retry receives original input, not the weak output"
    - "GraphMutation.before/after = execution_graph.model_dump() snapshots — full structural diff captured"
    - "monkeypatch.setattr(AdaptationTrigger, 'evaluate', AsyncMock(...)) — class-level patch pattern for all tests"

key-files:
  created:
    - tests/test_executor_mutation.py
  modified:
    - src/trilayer/executor/__init__.py
    - src/trilayer/cli.py
    - tests/test_executor.py

key-decisions:
  - "retry_node.id = f'{node.id}_retry' — deterministic, human-readable, no UUID suffix"
  - "current_input reset to node_input after mutation — retry gets original topic, not weak output"
  - "autouse no_adaptation fixture in test_executor.py — existing tests remain LLM-free after Executor gained trigger"
  - "Edge rewiring: remove original out_edge, add current→retry + retry→original_next — preserves graph DAG structure"

patterns-established:
  - "Mutation log as structured artifact: each GraphMutation has run_id, type, reason, before/after snapshots"
  - "Executor 3-tuple return: (run, executions, mutations) — CLI and tests unpack accordingly"
  - "Test fixtures trigger_on_search / no_trigger control adaptation path independently of agent mocks"

duration: ~8min
started: 2026-04-07T00:00:00Z
completed: 2026-04-07T00:00:00Z
---

# Phase 2 Plan 02: Executor Mutation Summary

**Executor now inserts retry nodes, rewires edges, and logs GraphMutations with before/after snapshots when AdaptationTrigger fires — 12 new mutation tests + 13 existing executor tests green (53 total, excl. e2e).**

## Performance

| Metric | Value |
|--------|-------|
| Duration | ~8 min |
| Tasks | 2 completed |
| Files created | 1 |
| Files modified | 3 |
| Deviations | 0 |

## Acceptance Criteria Results

| Criterion | Status | Notes |
|-----------|--------|-------|
| AC-1: Adaptation trigger integrated | Pass | Executor calls evaluate() after each node; inserts retry, rewires edges, logs GraphMutation on non-None reason |
| AC-2: Retry node receives original input | Pass | node_input saved pre-execution; current_input reset to node_input after mutation |
| AC-3: before/after snapshots capture structural change | Pass | before=3 nodes/2 edges; after=4 nodes/3 edges confirmed by tests |
| AC-4: No adaptation → empty mutations list | Pass | no_trigger fixture → 0 mutations, 3 executions |
| AC-5: Return signature updated; existing tests and CLI pass | Pass | 13 existing tests green with autouse no_adaptation fixture; CLI 3-tuple unpack works |

## Accomplishments

- `Executor.run()` returns `(ExecutionRun, list[NodeExecution], list[GraphMutation])` — mutation log is a first-class return value
- Index-based while loop handles mid-run graph mutation: inserting a retry node at `i+1` causes it to execute next iteration automatically
- Edge rewiring is fully correct: original out_edge removed, two new edges added (current→retry, retry→original_next)
- `before`/`after` snapshots via `model_dump()` give a complete structural diff per mutation
- Retry node uses original node's input — it retries the task from scratch, not from the weak output

## Files Created/Modified

| File | Change | Purpose |
|------|--------|---------|
| `src/trilayer/executor/__init__.py` | Modified | AdaptationTrigger integration, while loop, mutation logic, 3-tuple return |
| `src/trilayer/cli.py` | Modified | 3-tuple unpack; display mutation count if mutations > 0 |
| `tests/test_executor.py` | Modified | autouse no_adaptation fixture; updated all 2-tuple → 3-tuple unpackings |
| `tests/test_executor_mutation.py` | Created | 12 tests: 10 mutation-path + 2 no-mutation-path |

## Decisions Made

| Decision | Rationale | Impact |
|----------|-----------|--------|
| `retry_node.id = f"{node.id}_retry"` | Deterministic, human-readable id; no extra UUID suffix needed for single-level retry | Plan 02-03 end-to-end test can assert on this id pattern |
| autouse `no_adaptation` fixture in test_executor.py | Existing tests must not call real LLM after Executor gained trigger; cleanest via module-level autouse | All existing tests remain fast and LLM-free |
| Reset `current_input = node_input` after mutation | Retry should re-execute the same task; using weak output as input would compound the problem | Ensures retry has a clean shot at the original task |

## Deviations from Plan

None — plan executed exactly as written.

## Issues Encountered

None.

## Next Phase Readiness

**Ready:**
- `Executor.run()` returns populated `list[GraphMutation]` — 02-03 end-to-end test can inspect it directly
- `GraphMutation.before/after` have node/edge counts verifiable with dict access — no schema changes needed
- `adaptation_judge` from 02-01 ready for real LLM calls (currently mocked in all tests)

**Concerns:**
- `adaptation_judge` quality on real LLM calls untested until 02-03 — may return unexpected reasons or None when trigger expected
- Single-level retry only: if retry node output is also weak, its evaluate() call returns None (no cascading adaptation)

**Blockers:** None — Plan 02-03 (end-to-end test with vague topic) can begin.

---
*Phase: 02-executor-adaptation, Plan: 02*
*Completed: 2026-04-07*
