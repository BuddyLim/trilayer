# TriLayer

> A research pipeline exploring three-layer agentic orchestration — where declarative structure ends and imperative judgment begins.

**Created:** 2026-04-05
**Type:** Application
**Stack:** Python 3.11 · pydantic-ai · pydantic-graph · SQLModel · SQLite · Typer · Rich
**Skill Loadout:** PAUL, AEGIS
**Quality Gates:** async test coverage, API key hygiene, mutation log correctness

---

## Problem Statement

TriLayer is a solo research tool built to answer a specific architectural question: *at what point does a declarative graph specification break down and require imperative runtime judgment?*

The pipeline has three layers:
- **Planner** — given a research topic, produces a typed `GraphSpec` declaring nodes, edges, and data flows
- **Executor** — navigates the graph at runtime, detects when node output is weak or wrong, and adapts by mutating the working `ExecutionGraph` (inserting nodes, rewiring edges)
- **Node Agents** — execute narrow research tasks (arXiv search, paper summarization, claim extraction) using their own pydantic-ai subagents

**HumanInput** is a first-class node type: when the Executor encounters ambiguity it cannot resolve autonomously, it blocks execution and prompts the user for clarification via the terminal. Runs are resumable.

The primary test domain is **academic paper research** — given a query like *"find recent papers on agentic orchestration"*, the pipeline searches arXiv, extracts key contributions, and produces a structured summary. The `GraphMutation` log — recording every Executor deviation from the Planner's intent — is the primary research artifact.

---

## Tech Stack

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Agent framework | pydantic-ai | Native async, typed tool use, pydantic-graph integration |
| Graph runtime | pydantic-graph | Typed node/edge specs, matches the declarative → runtime model |
| Database | SQLite + SQLModel | Zero-ops, local, SQLModel bridges Pydantic ↔ SQLAlchemy cleanly |
| CLI | Typer | Ergonomic CLI with no HTTP overhead needed |
| Terminal UI | Rich | Graph visualization, progress, mutation log, HumanInput prompts |
| Testing | pytest + pytest-asyncio | Async-native testing for agents |
| Config | python-dotenv | API key management via .env |
| arXiv integration | arxiv (Python library) | Free, no auth, clean Python wrapper |
| Deployment | Local only | Research tool, no cloud needed |

### Research Needed
- pydantic-graph mutable graph patterns (how to clone a GraphSpec into a mutable ExecutionGraph)
- pydantic-ai subagent composition (Node Agents spawning their own subagents)

---

## Data Model

### Entities

| Entity | Key Fields | Relationships |
|--------|-----------|---------------|
| `GraphSpec` | id, topic, nodes, edges, created_at | immutable; 1:1 with ExecutionRun |
| `ExecutionGraph` | id, run_id, nodes, edges, status | mutable clone of GraphSpec; 1:1 with ExecutionRun |
| `Node` | id, type (AgentNode\|HumanInputNode), config | belongs to GraphSpec or ExecutionGraph |
| `Edge` | id, source_node_id, target_node_id, payload_schema | typed; declared by Planner or injected by Executor |
| `ExecutionRun` | id, spec_id, graph_id, status, created_at, resumed_at | ties GraphSpec → ExecutionGraph |
| `NodeExecution` | id, run_id, node_id, status, input, output, retries | per-node execution state |
| `HumanInputRequest` | id, node_exec_id, prompt, response, resolved_at | blocking clarification |
| `GraphMutation` | id, run_id, mutation_type, target_node_id, reason, before, after | Executor deviation log |

### Notes
- `GraphSpec` is **immutable** after Planner produces it — Executor works on `ExecutionGraph` (a mutable copy)
- `Edge.payload_schema` stores a JSON-serialized Pydantic model schema — typed data flows between nodes
- `GraphMutation` captures `before`/`after` as JSON snapshots — this is the primary research artifact
- `ExecutionRun.status` values: `running | suspended | resumed | completed | failed`

---

## API Surface

No HTTP API. Surface is the Typer CLI.

### Commands

| Command | Purpose |
|---------|---------|
| `trilayer run <topic>` | Planner → GraphSpec → Executor loop; blocks on HumanInput if needed |
| `trilayer resume <run-id>` | Resume a suspended run after HumanInput is resolved |
| `trilayer inspect <run-id>` | Rich display: graph state, node statuses, mutation log |
| `trilayer runs` | List all ExecutionRuns with status |

### Auth Strategy
None — local tool. Anthropic API key via `.env`.

---

## Deployment Strategy

### Local Development

```
Python 3.11+ virtualenv
.env for ANTHROPIC_API_KEY
SQLite file at ./trilayer.db
```

No Docker needed. `pyproject.toml` with `[project.scripts]` entry point for `trilayer` CLI command.

### Production
N/A — research tool, local only.

---

## Security Considerations

- **Secrets management:** Anthropic API key via `.env` + `python-dotenv`. `.env` in `.gitignore`. No hardcoded keys.
- **Input validation:** Typer handles CLI arg types. Topic strings passed to arXiv API should be sanitized (no shell injection risk since we use the Python library, not subprocess).
- **OWASP concerns:** Minimal surface — no web layer, no user accounts, no database exposed to network.
- **Rate limiting:** arXiv API has informal rate limits; add a small delay between paginated requests.

---

## UI/UX Needs

### Design System
Terminal only — Rich library.

### Key Views

| View | Purpose | Complexity |
|------|---------|------------|
| Graph progress panel | Live node execution status during a run | Medium — updates as nodes complete |
| Mutation log table | Tabular display of Executor adaptations | Low — static after run |
| HumanInput prompt | Blocking clarification request with context | Low — simple Rich prompt |
| Run inspector | Full run breakdown: graph, nodes, mutations, output | High — Rich layout with panels |

### Real-Time Requirements
Rich `Live` display for in-progress runs. No WebSockets needed.

---

## Integration Points

| Integration | Type | Purpose | Auth |
|------------|------|---------|------|
| arXiv API | Python library (`arxiv`) | Search and retrieve academic papers | None |
| Anthropic API | pydantic-ai | LLM inference for all three layers | API key via .env |
| Semantic Scholar API | REST (optional, Phase 4+) | Richer paper metadata, citations | None (free tier) |

---

## Phase Breakdown

### Phase 1: Three-Layer Wiring
- **Build:** Planner produces a hardcoded 3-node GraphSpec (Search → Extract → Summarize). Executor walks it linearly without adaptation. AgentNode searches arXiv and summarizes abstracts. Typed edge payloads flow between nodes. Basic `trilayer run <topic>` command works.
- **Testable:** Given a topic, a summary of arXiv papers is produced. Node outputs are typed and flow correctly through edges.
- **Outcome:** Proof that all three layers talk to each other with real data.

### Phase 2: Executor Adaptation
- **Build:** Executor detects weak node output (low result count, low confidence). Inserts a "Refine Query" node into `ExecutionGraph`. Wires new typed edges. Logs `GraphMutation` with reason. `GraphSpec` remains untouched.
- **Testable:** A deliberately vague topic triggers at least one mutation. Mutation log shows `before`/`after` graph diff.
- **Outcome:** The declarative/imperative boundary is visible and recorded.

### Phase 3: HumanInput
- **Build:** `HumanInputNode` type implemented. Executor inserts one when topic is ambiguous. Execution blocks with a Rich prompt. User responds in terminal. Run resumes with clarified input. `trilayer resume <run-id>` works within the same process.
- **Testable:** An ambiguous topic (e.g., "transformers") triggers a HumanInput pause and continues correctly after user response.
- **Outcome:** Blocking clarification works end-to-end.

### Phase 4: State Persistence
- **Build:** All entities persisted to SQLite via SQLModel. `trilayer resume <run-id>` works across separate process invocations (kill and restart). `trilayer runs` lists historical runs.
- **Testable:** Start a run, kill the process at a HumanInput pause, restart, resume — output is correct.
- **Outcome:** Runs survive crashes and terminal sessions.

### Phase 5: Rich Visualization
- **Build:** `trilayer inspect <run-id>` renders full run breakdown: graph topology, node statuses, mutation log table, final output. Live progress panel during active runs.
- **Testable:** Inspect a completed run with at least one mutation — all data visible and readable.
- **Outcome:** Research artifacts are legible without reading raw SQLite.

---

## Skill Loadout & Quality Gates

### Skills Used During Build

| Skill | When It Fires | Purpose |
|-------|--------------|---------|
| PAUL | All phases | Milestone and phase management |
| AEGIS | Post Phase 5 | Security and quality audit |

### Quality Gates

| Gate | Threshold | When |
|------|-----------|------|
| Async test coverage | Key agent flows tested | Each phase |
| API key hygiene | No keys in code or git history | Phase 1 |
| Mutation log correctness | before/after diffs accurate | Phase 2 |
| Resume correctness | Run state survives process restart | Phase 4 |

---

## Design Decisions

1. **GraphSpec is immutable:** Executor works on a mutable `ExecutionGraph` clone — preserves the Planner's original intent for comparison and research analysis.
2. **Typed edge payloads (explicit wiring):** Planner declares all data flows upfront; Executor must wire edges when inserting new nodes. Forces judgment to be explicit and traceable.
3. **HumanInput is blocking (terminal):** No async suspension across processes until Phase 4. Simpler to implement, still valid for research purposes.
4. **No FastAPI:** Typer + Rich is sufficient for a local research tool. No HTTP overhead, no unnecessary abstraction.
5. **GraphMutation as primary artifact:** The log of Executor deviations is the core research output — designed to be inspectable and exportable.
6. **arXiv as primary integration:** Free, no auth, stable Python library. Semantic Scholar deferred to Phase 4+ as optional enrichment.
7. **Executor is pydantic-graph's runtime, extended:** The Executor layer is not a separate orchestrator — it is pydantic-graph's graph runner augmented with mutation capabilities. pydantic-ai handles LLM inference within Node Agents.
8. **Adaptation trigger — LLM judgment primary, threshold fallback:** The Executor uses LLM judgment as the primary mechanism for deciding when to adapt vs retry. A threshold (e.g., < 3 results) or confidence score acts as a fast-path fallback before invoking LLM judgment.
9. **GraphMutation.reason is a structured enum:** Enables programmatic analysis of mutation patterns across runs. Values to be defined during Phase 2 (e.g., `INSUFFICIENT_RESULTS`, `LOW_CONFIDENCE`, `AMBIGUOUS_QUERY`, `HUMAN_CLARIFICATION_REQUIRED`).

---

## Open Questions

None — all resolved. See Design Decisions.

---

## Next Actions

- [ ] `/seed launch trilayer` — graduate and initialize PAUL for managed build
- [ ] Set up `pyproject.toml` with dependencies and `trilayer` CLI entry point
- [ ] Define pydantic-graph schemas for `GraphSpec`, `Node`, `Edge` types
- [ ] Spike pydantic-graph to validate mutable graph cloning pattern

---

## References

- [pydantic-graph docs](https://ai.pydantic.dev/graph/)
- [pydantic-ai docs](https://ai.pydantic.dev/)
- [arxiv Python library](https://github.com/lukasschwab/arxiv.py)
- [Rich documentation](https://rich.readthedocs.io/)

---

*Last updated: 2026-04-05*
