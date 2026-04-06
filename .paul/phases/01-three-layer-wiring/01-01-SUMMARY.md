---
phase: 01-three-layer-wiring
plan: 01
subsystem: foundation
tags: [pydantic, pydantic-ai, typer, schema, models]

requires: []
provides:
  - Installable trilayer package with CLI entry point (4 stub commands)
  - Data-layer schema models: GraphSpec, ExecutionGraph, NodeSpec, EdgeSpec
  - Execution models: ExecutionRun, NodeExecution, HumanInputRequest, GraphMutation
  - All enums: NodeType, MutationReason, RunStatus, NodeExecutionStatus
affects:
  - 01-02 (Planner builds GraphSpec instances)
  - 01-03 (Executor uses ExecutionGraph; Node Agents produce typed outputs)
  - 01-04 (CLI stubs get wired to real logic)
  - 04 (SQLModel persistence wraps these same models)

tech-stack:
  added: [pydantic-ai, pydantic-graph, sqlmodel, typer, rich, python-dotenv, arxiv, pytest, pytest-asyncio]
  patterns: [src layout, pure Pydantic data layer separate from execution layer, UTC-aware datetimes, deep-copy clone for ExecutionGraph]

key-files:
  created:
    - src/trilayer/models/graph.py
    - src/trilayer/models/execution.py
    - src/trilayer/cli.py
    - pyproject.toml

key-decisions:
  - "pydantic-ai[anthropic] extra does not exist in v1.77+; split into pydantic-ai + anthropic"
  - "datetime.utcnow() deprecated in Python 3.12; use datetime.now(UTC) throughout"

patterns-established:
  - "Data-layer models are pure Pydantic BaseModel — no SQLModel until Phase 4"
  - "ExecutionGraph is always created via GraphSpec.clone_to_execution_graph() — never constructed directly from scratch"
  - "All IDs use uuid4() via Field(default_factory); all timestamps use datetime.now(UTC)"

duration: ~20min
started: 2026-04-06T00:00:00Z
completed: 2026-04-06T00:00:00Z
---

# Phase 1 Plan 01: Project Scaffolding + Schema Models Summary

**Installable `trilayer` package with CLI stub and complete data-layer schema (GraphSpec, ExecutionGraph, all execution models) as the typed foundation for plans 02–04.**

## Performance

| Metric | Value |
|--------|-------|
| Duration | ~20 min |
| Tasks | 2 completed |
| Files created | 11 |
| Deviations | 2 (both auto-fixed) |

## Acceptance Criteria Results

| Criterion | Status | Notes |
|-----------|--------|-------|
| AC-1: CLI entry point installed and discoverable | Pass | `trilayer --help` lists run, resume, inspect, runs |
| AC-2: Schema models importable and structurally correct | Pass | All imports succeed, fields resolve correctly |
| AC-3: GraphSpec and ExecutionGraph are independent | Pass | Clone independence assertion: mutating `eg.nodes` leaves `spec.nodes` untouched |

## Accomplishments

- Complete data-layer schema defined: `GraphSpec` (immutable Planner output), `ExecutionGraph` (mutable runtime clone), `NodeSpec`, `EdgeSpec`, and all execution models
- `GraphSpec.clone_to_execution_graph()` established as the canonical way to produce a mutable copy — enforces the immutability contract from design
- `MutationReason` enum defined with all 4 values: `INSUFFICIENT_RESULTS`, `LOW_CONFIDENCE`, `AMBIGUOUS_QUERY`, `HUMAN_CLARIFICATION_REQUIRED`
- Package installs cleanly in fresh virtualenv; `trilayer` CLI available as a system command

## Task Commits

| Task | Commit | Description |
|------|--------|-------------|
| Task 1 + Task 2 | `2c53f3e` | Phase 1 Plan 01: project scaffolding and schema models |

## Files Created

| File | Purpose |
|------|---------|
| `pyproject.toml` | Package config, all dependencies, `trilayer` CLI entry point |
| `.env.example` | API key template |
| `.gitignore` | Python + project-specific ignores |
| `src/trilayer/cli.py` | Typer app with 4 stub commands |
| `src/trilayer/models/graph.py` | `GraphSpec`, `ExecutionGraph`, `NodeSpec`, `EdgeSpec`, `NodeType` enum |
| `src/trilayer/models/execution.py` | `ExecutionRun`, `NodeExecution`, `HumanInputRequest`, `GraphMutation` + all enums |
| `src/trilayer/{models,planner,executor,agents}/__init__.py` | Submodule stubs |
| `src/trilayer/__init__.py` | Package root |

## Deviations from Plan

### Summary

| Type | Count | Impact |
|------|-------|--------|
| Auto-fixed | 2 | Essential corrections, no scope change |

### Auto-fixed Issues

**1. Dependency: `pydantic-ai[anthropic]` extra removed**
- **Found during:** Task 1 (pip install)
- **Issue:** pydantic-ai 1.77.0 bundles the Anthropic provider — the `[anthropic]` extra no longer exists, producing a pip warning
- **Fix:** Split into `pydantic-ai` + `anthropic` as separate dependencies in pyproject.toml
- **Verification:** `pip install -e .` completes with no warnings

**2. Datetime: `utcnow()` → `datetime.now(UTC)`**
- **Found during:** Task 2 verification (DeprecationWarning in Python 3.12)
- **Issue:** `datetime.utcnow()` is deprecated and scheduled for removal; produces warnings on Python 3.12+
- **Fix:** Replaced all `datetime.utcnow` default factories with `lambda: datetime.now(UTC)` in both model files
- **Verification:** Verify command runs with no warnings

## Next Phase Readiness

**Ready:**
- All typed models for Plan 02 (Planner produces `GraphSpec`; Executor clones to `ExecutionGraph`)
- `MutationReason` enum ready for Plan 02 (Executor adaptation)
- `HumanInputRequest` model ready for Plan 03
- CLI stubs ready for Plan 04 wiring

**Concerns:**
- `EdgeSpec.payload_type` is a string descriptor only — typed enforcement deferred to Phase 3. Plan 02 should document which payload type strings each edge uses for consistency.
- pydantic-graph mutable clone pattern still unvalidated in actual pydantic-graph API — Plan 02 spike needed before committing to the Planner implementation approach.

**Blockers:** None

---
*Phase: 01-three-layer-wiring, Plan: 01*
*Completed: 2026-04-06*
