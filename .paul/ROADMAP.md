# Roadmap: TriLayer

## Overview

TriLayer builds in five phases, each independently testable. Phase 1 proves the three layers wire together with real arXiv data. Phase 2 introduces Executor adaptation and the GraphMutation log — the core research artifact. Phase 3 adds HumanInput as a first-class blocking node. Phase 4 adds SQLite persistence for cross-process resumability. Phase 5 adds Rich visualization so mutation logs are legible without reading raw SQLite.

## Current Milestone

**v0.1 Research Pipeline** (v0.1.0)
Status: In progress
Phases: 1 of 5 complete

## Phases

| Phase | Name | Plans | Status | Completed |
|-------|------|-------|--------|-----------|
| 1 | Three-Layer Wiring | 4 | ✅ Complete | 2026-04-07 |
| 2 | Executor Adaptation | TBD | Not started | - |
| 3 | HumanInput | TBD | Not started | - |
| 4 | State Persistence | TBD | Not started | - |
| 5 | Rich Visualization | TBD | Not started | - |

## Phase Details

### Phase 1: Three-Layer Wiring

**Goal:** Prove all three layers (Planner → Executor → Node Agents) talk to each other with real typed data flowing through edges. `trilayer run <topic>` produces a summary of arXiv papers.
**Depends on:** Nothing (first phase)
**Research:** Likely (pydantic-graph mutable clone pattern; pydantic-ai subagent composition)
**Research topics:** pydantic-graph graph cloning for ExecutionGraph; pydantic-ai agent-within-agent patterns

**Scope:**
- Project setup: pyproject.toml, virtualenv, .env, `trilayer` CLI entry point
- GraphSpec schema: typed Node (AgentNode | HumanInputNode), Edge with payload schema, GraphSpec model
- Planner: given a topic, produce a 3-node GraphSpec (Search → Extract → Summarize)
- ExecutionGraph: mutable clone of GraphSpec
- Executor: pydantic-graph runner walking ExecutionGraph linearly
- Node Agents: arXiv search agent, abstract extraction agent, summarization agent
- Basic `trilayer run <topic>` command with terminal output

**Plans:**
- [x] 01-01: Project scaffolding and typed schema definitions
- [x] 01-02: Planner + ExecutionGraph
- [x] 01-03: Executor (linear walk) + Node Agents
- [x] 01-04: CLI wiring and end-to-end test

### Phase 2: Executor Adaptation

**Goal:** Executor detects weak node output and adapts by mutating the ExecutionGraph. GraphMutation log is populated with enum reason and before/after snapshots.
**Depends on:** Phase 1 (working ExecutionGraph and Executor)
**Research:** Unlikely (building on established Phase 1 patterns)

**Scope:**
- Adaptation trigger: fast-path threshold check + LLM judgment fallback
- GraphMutation model: type, target_node_id, reason (enum), before/after JSON snapshots
- Executor mutation logic: insert node, rewire edges, log GraphMutation
- GraphMutation reason enum: `INSUFFICIENT_RESULTS`, `LOW_CONFIDENCE`, `AMBIGUOUS_QUERY`, `HUMAN_CLARIFICATION_REQUIRED`
- Verify: vague topic triggers at least one mutation with correct before/after diff

**Plans:**
- [ ] 02-01: GraphMutation model + adaptation trigger logic
- [ ] 02-02: Executor mutation (insert node, rewire edges, log)
- [ ] 02-03: End-to-end test with vague topic

### Phase 3: HumanInput

**Goal:** HumanInputNode blocks execution, prompts user in terminal, resumes with clarified input. `trilayer resume <run-id>` works within the same process.
**Depends on:** Phase 2 (Executor with GraphMutation logic)
**Research:** Unlikely (terminal blocking is straightforward)

**Scope:**
- HumanInputNode implementation
- HumanInputRequest model
- Executor detects HumanInputNode, suspends, prompts via Rich
- Resume flow within same process
- `trilayer resume <run-id>` command (in-process for now)

**Plans:**
- [ ] 03-01: HumanInputNode + HumanInputRequest model + Executor suspension
- [ ] 03-02: Resume flow + CLI command

### Phase 4: State Persistence

**Goal:** All entities persisted to SQLite via SQLModel. `trilayer resume <run-id>` works across separate process invocations. `trilayer runs` lists all runs.
**Depends on:** Phase 3 (full ExecutionRun, NodeExecution, HumanInputRequest lifecycle)
**Research:** Unlikely (SQLModel patterns are established)

**Scope:**
- SQLModel table definitions for all entities (GraphSpec, ExecutionGraph, Node, Edge, ExecutionRun, NodeExecution, HumanInputRequest, GraphMutation)
- Persist state after each node completion
- Reload state on resume
- `trilayer runs` command
- Cross-process resume test: kill at HumanInput, restart, resume

**Plans:**
- [ ] 04-01: SQLModel schema + DB init
- [ ] 04-02: Persist/reload ExecutionRun state
- [ ] 04-03: Cross-process resume + `trilayer runs`

### Phase 5: Rich Visualization

**Goal:** `trilayer inspect <run-id>` renders full run breakdown (graph topology, node statuses, mutation log table, final output). Live progress panel during active runs.
**Depends on:** Phase 4 (full persisted state available)
**Research:** Unlikely (Rich layout patterns are documented)

**Scope:**
- Live Rich progress panel during `trilayer run`
- `trilayer inspect <run-id>` — full run breakdown with Rich layout
- GraphMutation table (enum reason, node, before/after diff summary)
- Final output panel

**Plans:**
- [ ] 05-01: Live progress panel during run
- [ ] 05-02: `trilayer inspect` full layout

---
*Roadmap created: 2026-04-06*
*Last updated: 2026-04-06*
