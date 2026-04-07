# Project State

## Project Reference

See: .paul/PROJECT.md (updated 2026-04-07)

**Core value:** Produces a GraphMutation log that reveals exactly where declarative graph structure breaks down and imperative runtime judgment takes over.
**Current focus:** Phase 1 complete — ready to plan Phase 2 (Executor Adaptation)

## Current Position

Milestone: v0.1 Research Pipeline
Phase: 2 of 5 (Executor Adaptation) — Planning
Plan: 02-01 complete
Status: Ready for next PLAN
Last activity: 2026-04-07 — Unified 02-01 (2 tasks, 2 PASS, 0 deviations)

Progress:
- Milestone: [██░░░░░░░░] 20%
- Phase 2: [███░░░░░░░] 33%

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
| GraphSpec immutable; Executor works on mutable ExecutionGraph clone | Init | Shapes Phase 2 mutation model |
| Typed edge payloads — Planner declares all data flows | Init | Executor must wire edges explicitly when mutating |
| Executor IS pydantic-graph runtime, extended | Init | No separate orchestrator layer needed |
| pydantic-graph is static; ExecutionGraph stays pure Pydantic BaseModel | 01-02 | Phase 2 mutations are plain list operations on ExecutionGraph |
| pydantic-ai 1.77+ uses output_type= not result_type= | 01-03 | All future agent definitions must use output_type= |
| ANTHROPIC_API_KEY required at Agent() construction time | 01-03 | Tests must set dummy key in conftest before any trilayer.agents import |
| Planner node IDs are stable strings ("search", "extract", "summarize") | 01-02 | Executor dispatches by node.id string key |
| Lazy imports inside CLI command body | 01-04 | Defers agent construction; `trilayer --help` works without API key |
| Adaptation: LLM judgment primary, threshold fast-path | Init | Phase 2 implementation approach |
| GraphMutation.reason is structured enum | Init | Phase 2 schema |

### Deferred Issues

| Issue | Origin | Effort | Revisit |
|-------|--------|--------|---------|
| ~~pydantic-graph mutable clone pattern unvalidated~~ | Init | S | **Resolved 01-02** |
| ~~pydantic-ai subagent composition pattern unvalidated~~ | Init | S | **Resolved 01-03** |
| search_agent hardcodes model string instead of using MODEL var | 01-04 | XS | Fix in Phase 2 agents work (deprecation warning only) |

### Blockers/Concerns
None.

### Git State
Last commit: 1a85150 feat(01-three-layer-wiring): Phase 1 complete
Branch: main

## Session Continuity

Last session: 2026-04-07
Stopped at: Phase 1 complete, Phase 2 ready to plan
Next action: /paul:plan for Phase 2 Plan 02 (Executor mutation — insert node, rewire edges, log GraphMutation)
Resume file: .paul/phases/02-executor-adaptation/02-01-SUMMARY.md

---
*STATE.md — Updated after every significant action*
