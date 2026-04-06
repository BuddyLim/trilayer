# Project State

## Project Reference

See: .paul/PROJECT.md (updated 2026-04-06)

**Core value:** Produces a GraphMutation log that reveals exactly where declarative graph structure breaks down and imperative runtime judgment takes over.
**Current focus:** Phase 1 in progress — 01-02 complete, ready for 01-03 (Executor + Node Agents)

## Current Position

Milestone: v0.1 Research Pipeline
Phase: 1 of 5 (Three-Layer Wiring) — In Progress
Plan: 01-03 complete
Status: Ready for next PLAN
Last activity: 2026-04-06 — Unified 01-03 (3 tasks, 3 PASS, 3 auto-fixed)

Progress:
- Milestone: [░░░░░░░░░░] 0%
- Phase 1: [██████░░░░] 75%

## Loop Position

Current loop state:
```
PLAN ──▶ APPLY ──▶ UNIFY
  ✓        ✓        ✓     [Loop complete — ready for next PLAN]
```

## Accumulated Context

### Decisions

| Decision | Phase | Impact |
|----------|-------|--------|
| GraphSpec immutable; Executor works on mutable ExecutionGraph clone | Init | Shapes Phase 1 data model |
| Typed edge payloads — Planner declares all data flows | Init | Executor must wire edges explicitly when mutating |
| Executor IS pydantic-graph runtime, extended | Init | No separate orchestrator layer needed |
| pydantic-graph is static (type-time definitions); ExecutionGraph stays pure Pydantic BaseModel | 01-02 | Phase 2 mutations are plain list operations on ExecutionGraph; no pydantic-graph Graph class |
| pydantic-ai 1.77+ uses output_type= not result_type= | 01-03 | All future agent definitions must use output_type= |
| ANTHROPIC_API_KEY required at Agent() construction time (not run time) | 01-03 | Tests must set dummy key in conftest before any trilayer.agents import |
| Planner node IDs are stable strings ("search", "extract", "summarize") | 01-02 | Executor dispatches by node.id string key |
| Adaptation: LLM judgment primary, threshold fast-path | Init | Phase 2 implementation approach |
| GraphMutation.reason is structured enum | Init | Phase 2 schema |

### Deferred Issues

| Issue | Origin | Effort | Revisit |
|-------|--------|--------|---------|
| ~~pydantic-graph mutable clone pattern unvalidated~~ | Init | S | **Resolved 01-02**: pydantic-graph is static; ExecutionGraph as pure Pydantic BaseModel is correct approach |
| pydantic-ai subagent composition pattern unvalidated | Init | S | Phase 1 spike (01-01) |

### Blockers/Concerns
None yet.

## Session Continuity

Last session: 2026-04-06
Stopped at: Plan 01-02 unified
Next action: Run /paul:plan for Phase 1 Plan 04 (CLI wiring + end-to-end test)
Resume file: .paul/phases/01-three-layer-wiring/01-03-SUMMARY.md

---
*STATE.md — Updated after every significant action*
