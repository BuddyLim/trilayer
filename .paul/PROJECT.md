# TriLayer

## What This Is

A research pipeline exploring three-layer agentic orchestration. The Planner produces a typed, immutable GraphSpec from a research topic. The Executor (pydantic-graph's runtime, extended) navigates and adapts the graph at runtime — inserting nodes, rewiring edges, logging every deviation. Node Agents execute narrow research tasks (arXiv search, paper summarization, claim extraction) via pydantic-ai subagents. HumanInput is a first-class node type that blocks execution and prompts the user for clarification when the Executor cannot resolve ambiguity autonomously. Runs persist to SQLite and are resumable across processes.

## Core Value

Produces a GraphMutation log that reveals exactly where declarative graph structure breaks down and imperative runtime judgment takes over.

## Current State

| Attribute | Value |
|-----------|-------|
| Type | Application |
| Version | 0.0.1 |
| Status | Active |
| Last Updated | 2026-04-07 |

## Requirements

### Core Features

- Planner generates a typed GraphSpec (nodes, edges, typed payloads) from a research topic
- Executor navigates and adapts the ExecutionGraph at runtime using LLM judgment (threshold as fast-path fallback)
- Node Agents execute arXiv search, paper extraction, and summarization tasks
- HumanInput node blocks execution and resumes from terminal input
- GraphMutation log captures every Executor deviation with structured enum reason and before/after snapshots

### Validated (Shipped)
- ✓ Phase 1: Three-Layer Wiring — `trilayer run <topic>` produces arXiv-backed research summary via Planner → Executor → Node Agents — 2026-04-07

### Active (In Progress)
None yet.

### Planned (Next)
- Phase 2: Executor Adaptation — detect weak output, insert nodes, log GraphMutation
- Phase 2: Executor Adaptation — detect weak output, insert nodes, log GraphMutation
- Phase 3: HumanInput — blocking clarification, terminal resume
- Phase 4: State Persistence — SQLite, cross-process resume
- Phase 5: Rich Visualization — `trilayer inspect` renders graph + mutation log

### Out of Scope

- FastAPI / HTTP API — Typer + Rich sufficient for local research tool
- Semantic Scholar integration — deferred to post-Phase 5 (optional enrichment)
- Web UI — CLI only
- Cloud deployment — local research tool

## Target Users

**Primary:** Solo researcher (the builder)
- Wants to observe where declarative graph structure yields to imperative judgment
- Evaluates output quality by domain knowledge of agentic orchestration literature
- Runs the pipeline locally; inspects mutation logs as primary research artifact

## Context

**Technical Context:**
- pydantic-graph provides the typed graph runtime; the Executor is pydantic-graph's runner extended with mutation capabilities
- pydantic-ai handles LLM inference within Node Agents
- GraphSpec is immutable after Planner produces it; Executor works on a mutable ExecutionGraph clone
- Edge payloads are typed — Planner declares all data flows; Executor must wire new edges explicitly when inserting nodes

## Constraints

### Technical Constraints
- Python 3.11+ required (pydantic-ai / pydantic-graph dependency)
- Anthropic API key required (via .env)
- arXiv API has informal rate limits — small delay needed between paginated requests
- pydantic-graph mutable graph cloning pattern needs a spike to validate approach

### Business Constraints
- Local only — no cloud deployment, no ops
- Solo project — no team coordination needed
- Research artifact — correctness of GraphMutation log is more important than performance

### Compliance Constraints
- None — no PII, no external user data, no regulated domains

## Key Decisions

| Decision | Rationale | Date | Status |
|----------|-----------|------|--------|
| GraphSpec is immutable; Executor works on mutable ExecutionGraph clone | Preserves original Planner intent for research comparison | 2026-04-06 | Active |
| Typed edge payloads (explicit wiring) | Forces Executor deviations to be explicit and traceable; Planner declares all data flows upfront | 2026-04-06 | Active |
| HumanInput is blocking (terminal) | Simpler to implement; valid for research purposes | 2026-04-06 | Active |
| No FastAPI | Typer + Rich sufficient for local research tool; no unnecessary abstraction | 2026-04-06 | Active |
| GraphMutation.reason is a structured enum | Enables programmatic analysis of mutation patterns across runs | 2026-04-06 | Active |
| Executor is pydantic-graph's runtime, extended | Not a separate orchestrator; pydantic-ai handles LLM inference within Node Agents | 2026-04-06 | Active |
| Adaptation trigger: LLM judgment primary, threshold fallback | Fast-path threshold fires first; LLM judgment invoked when threshold alone is insufficient | 2026-04-06 | Active |
| arXiv as primary integration | Free, no auth, stable Python library | 2026-04-06 | Active |
| pydantic-ai 1.77+ uses `output_type=` not `result_type=` | API renamed in 1.77; all agent definitions must use output_type= | 2026-04-07 | Active |
| ANTHROPIC_API_KEY checked at Agent() construction time | pydantic-ai instantiates AnthropicProvider at Agent(), not at .run(); tests must set dummy key before imports | 2026-04-07 | Active |
| Lazy imports inside CLI command body | Defers agent construction to command invocation; `trilayer --help` works without API key | 2026-04-07 | Active |
| pydantic-graph is static; ExecutionGraph is pure Pydantic BaseModel | Phase 2 mutations are plain list operations on ExecutionGraph; no pydantic-graph Graph class | 2026-04-07 | Active |

## Success Metrics

| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| Phase 1: arXiv search + summarize end-to-end | Working `trilayer run <topic>` with real output | Shipped 2026-04-07 | Complete |
| Phase 2: GraphMutation log correctness | before/after diffs accurate; at least one mutation triggered on vague topic | - | Not started |
| Phase 3: HumanInput resume | Ambiguous topic blocks, user responds, run continues correctly | - | Not started |
| Phase 4: Cross-process resume | Kill at HumanInput pause, restart, resume — output correct | - | Not started |
| Phase 5: Inspect readability | Full run + mutations visible without reading raw SQLite | - | Not started |

## Tech Stack

| Layer | Technology | Notes |
|-------|------------|-------|
| Agent framework | pydantic-ai | Native async, typed tool use |
| Graph runtime | pydantic-graph | Typed node/edge specs; Executor is this runtime extended |
| Database | SQLite + SQLModel | Zero-ops, local, Pydantic ↔ SQLAlchemy bridge |
| CLI | Typer | Ergonomic CLI, no HTTP overhead |
| Terminal UI | Rich | Graph viz, progress, mutation log, HumanInput prompts |
| Testing | pytest + pytest-asyncio | Async-native agent testing |
| Config | python-dotenv | API key management |
| arXiv integration | arxiv (Python library) | Free, no auth |

---
*PROJECT.md — Updated when requirements or context change*
*Last updated: 2026-04-07 after Phase 1*
