---
phase: 02-executor-adaptation
plan: 01
subsystem: executor
tags: [pydantic-ai, adaptation, threshold, llm-judge, mutation]

requires:
  - plan: "01-03"
    provides: "MutationReason enum + GraphMutation model already in execution.py; MODEL env var from agents"
provides:
  - "AdaptationTrigger class: check_threshold (sync fast-path) + judge (LLM) + evaluate (two-stage orchestration)"
  - "AdaptationDecision pydantic output model: reason: MutationReason | None, explanation: str"
  - "adaptation_judge pydantic-ai Agent — reuses MODEL from trilayer.agents"
  - "10 tests covering all 5 ACs across threshold/judge/evaluate paths"
affects:
  - 02-02 (Executor calls AdaptationTrigger.evaluate(role, output) after each node)
  - 02-03 (end-to-end test exercises the full trigger → mutation path)

tech-stack:
  added: []
  patterns:
    - "Two-stage trigger: check_threshold (sync, 0 LLM cost) → judge (async, LLM) — threshold short-circuits"
    - "AdaptationTrigger.evaluate returns MutationReason | None — None means no mutation, non-None means mutate"
    - "adaptation_judge uses same MODEL var as other agents — TRILAYER_MODEL env configures all agents uniformly"
    - "os.environ.setdefault at top of test file — same pattern as test_executor.py and test_e2e.py"

key-files:
  created:
    - src/trilayer/executor/adaptation.py
    - tests/test_adaptation.py

key-decisions:
  - "MIN_SEARCH_RESULTS = 2 as module-level constant — easy to tune without touching class logic"
  - "check_threshold only handles 'search' role for now — extract/summarize pass through (threshold-less)"
  - "judge always awaits adaptation_judge.run() — no caching; fresh LLM call per evaluation"

patterns-established:
  - "Trigger returns MutationReason | None — None is the happy path; Executor branches on non-None in 02-02"
  - "Threshold before LLM — fast-path fires first; judge only called when threshold passes"

duration: ~10min
started: 2026-04-07T00:00:00Z
completed: 2026-04-07T00:00:00Z
---

# Phase 2 Plan 01: AdaptationTrigger Summary

**Two-stage adaptation trigger implemented: sync threshold check (no LLM) short-circuits to `INSUFFICIENT_RESULTS`; LLM judge fires only when threshold passes — 10/10 new tests, 43/43 suite passing.**

## Performance

| Metric | Value |
|--------|-------|
| Duration | ~10 min |
| Tasks | 2 completed |
| Files created | 2 |
| Files modified | 0 |
| Deviations | 0 |

## Acceptance Criteria Results

| Criterion | Status | Notes |
|-----------|--------|-------|
| AC-1: Threshold fires for < MIN_SEARCH_RESULTS papers | Pass | 0 and 1 paper → INSUFFICIENT_RESULTS; no judge call |
| AC-2: Threshold passes for ≥ MIN_SEARCH_RESULTS papers | Pass | 2 and 3 papers → None from check_threshold |
| AC-3: LLM judge returns structured AdaptationDecision | Pass | Mocked judge; decision.reason == LOW_CONFIDENCE confirmed |
| AC-4: evaluate() skips judge when threshold triggers | Pass | mock_judge.assert_not_called() passes with 0 papers |
| AC-5: evaluate() calls judge and returns its reason when threshold passes | Pass | 2 papers + judge mocked to LOW_CONFIDENCE → LOW_CONFIDENCE returned |

## Accomplishments

- `AdaptationTrigger.evaluate()` correctly routes: 0-1 papers → `INSUFFICIENT_RESULTS` instantly (0 LLM cost); 2+ papers → calls judge and returns its `MutationReason | None`
- `adaptation_judge` agent wired with `output_type=AdaptationDecision` — ready for real LLM calls in 02-03
- `MIN_SEARCH_RESULTS = 2` as a tunable module constant

## Files Created/Modified

| File | Change | Purpose |
|------|--------|---------|
| `src/trilayer/executor/adaptation.py` | Created | AdaptationTrigger, AdaptationDecision, adaptation_judge |
| `tests/test_adaptation.py` | Created | 10 tests: 5 threshold, 2 judge, 3 evaluate |

## Decisions Made

| Decision | Rationale | Impact |
|----------|-----------|--------|
| `check_threshold` only handles "search" role | Search result count is the clearest fast signal; extract/summarize quality is subtler and better handled by LLM judge | Plan 02-02 may add extract/summarize thresholds if needed |
| `judge` always calls LLM — no caching | Simplest correct implementation; caching is premature optimization for a local research tool | If latency is a concern post-Phase 2, memoize on (role, output hash) |

## Deviations from Plan

None — plan executed exactly as written.

## Issues Encountered

None.

## Next Phase Readiness

**Ready:**
- `AdaptationTrigger.evaluate(role, output)` is the interface Plan 02-02 will call after each node execution
- Returns `MutationReason | None` — Executor branches: `None` → continue; non-`None` → mutate graph
- `adaptation_judge` ready for real LLM calls; will be exercised in 02-03 end-to-end test

**Concerns:**
- `check_threshold` only covers "search" role — if extract/summarize outputs are also weak, they'll always go to LLM judge (correct behavior, just potentially slower)
- Real LLM judge quality untested until 02-03

**Blockers:** None — Plan 02-02 can begin.

---
*Phase: 02-executor-adaptation, Plan: 01*
*Completed: 2026-04-07*
