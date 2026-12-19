## Status Lifecycle

```
todo ──> in-progress ──> review ──> done
  │          │            │
  │          │            │
  └── on-hold <───────────┘
         │  │
         │  └──> cancelled
         │
         └──> todo | in-progress | review
```

### Transitions

- `todo → in-progress`: Only if all `depends_on` are `done`.
- `todo → on-hold`: Deprioritized, not ready, or blocked externally.
- `in-progress → review`: Only if acceptance criteria met.
- `in-progress → on-hold`: Work paused — blocker encountered.
- `review → done`: Only after successful review. Set `resolution: done`.
- `review → in-progress`: If review fails or changes requested.
- `review → on-hold`: Review paused — waiting on author or input.
- `on-hold → todo`: Unblocked, needs fresh start.
- `on-hold → in-progress`: Unblocked, resume directly.
- `on-hold → review`: Issue resolved while held — resume verification.
- `on-hold → cancelled`: Abandoned while held.
- Any → `cancelled`: Set `resolution` to `wontfix`, `duplicate`, or `cannot-reproduce`.
- `done` and `cancelled` are terminal — no transitions out.

## Dependency Semantics

### depends_on
- Task X depends on Y: X cannot start until Y is `done`.
- Do not move X to `in-progress` if any dependency is not `done`.
- If Y is `cancelled` or permanently blocked, X needs re-evaluation.

### blocks
- Task X blocks Y: Y waits on X.
- When X reaches `done`, check all items in X.blocks — they can proceed.
- When X is `cancelled`, all items in X.blocks must be notified and re-evaluated.

### Bidirectional Consistency
- `depends_on: [FE-TASK-003]` → FE-TASK-003 must have `blocks: [this-task-ID]`.
- `blocks: [FE-TASK-004]` → FE-TASK-004 must have `depends_on: [this-task-ID]`.
- Validate on every update.

### No Circular Dependencies
- `depends_on` / `blocks` must never form a cycle. Validate DAG on every write.

### Cross-Project Resolution
- Reference by full ID: `depends_on: ["BE-API-003"]`.
- Extract project prefix (`BE`), look up `external_projects` in `project.md`.
- Read only that file's frontmatter — never anything outside `.backlog/`.
- When creating external dependency, update the external project's `blocks` field too.

### Related Tasks
- `related_to` = informational links only. No status implications.
- Bidirectional convention recommended but not enforced.
- Cross-project references resolve the same way as `depends_on`.

## Parent/Child Hierarchy

```
epic (level 3)
  └── story (level 2)
        └── task (level 1)
              └── sub-task (level 0)
```

### Rules
- `parent` points to immediate parent ID. `null` for top-level items.
- `children` lists immediate child IDs.
- **epic** → children are stories only.
- **story** → children are tasks.
- **task** → children are sub-tasks (optional).
- A story must have at least one child task to be estimable.
- No cross-level parenting (epic → task not allowed).

### Status Cascading
- If parent is `done`, all children should be `done`. Flag inconsistency.
- If all children are `done`, parent can move to `done` or `review`.
- If a child is `cancelled`, parent should be re-evaluated.
