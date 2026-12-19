## Type-Specific Rules

### story
- Requires `## Acceptance Criteria` section with minimum 3 checkboxes.
- Format: `- [ ] <concrete, testable condition>`.
- AC must be verifiable without ambiguity.
- A story is not done unless all AC checkboxes are ticked.

### bug
- Requires `## Reproducer` section with numbered steps to reproduce.
- Requires `## Environment` section with OS, browser, version fields.
- Must have `severity` set (not null).
- Invalid until minimum viable reproducer is documented.
- Bugs always take implicit priority over equivalent new feature work.

### spike
- Purpose: research, exploration, proof-of-concept, decision.
- Not done until it produces at least one follow-up:
  - A concrete `task` or `story` for implementation.
  - A decision record or ADR link.
  - A documented "no action needed" conclusion.

### epic
- Lives in `epics/` directory, not `tasks/`.
- Represents a large initiative spanning multiple sprints.
- Children are stories (not tasks directly).

### chore
- Maintenance, CI/CD, tooling, infrastructure, refactoring.
- No user-facing change expected.
- No acceptance criteria required unless complex.

## Process Rules

### Definition of Done (universal)
Before any item moves to `done`, ALL must be true:
- Code merged to target branch.
- All acceptance criteria met.
- Peer review completed.
- Tests pass (unit + integration).
- No regression introduced.
- Documentation updated if applicable.

### WIP Limit
- Maximum 1-3 items `in-progress` per person at any time.
- Warn if WIP limit is exceeded.

### No Orphan Tasks
- Every item must have a `parent` ID or explicitly be standalone (`parent: null`).

### Sprint Scope Frozen
- Once a sprint starts, no new additions without removing equal effort.

## Quality Rules

### Bug Before Feature
- Bugs always take implicit priority over equivalent-scope new feature work.

### Minimal Reproducer Required
- Bug tasks are invalid until `## Reproducer` has concrete steps.
- Steps must be reproducible by someone other than the reporter.

### Task Size Limit
- Maximum 13 story points. If estimate > 13, split.
- A task spanning more than 1 sprint is a code smell.

### No Circular Dependencies
- `depends_on` / `blocks` must form a DAG. Validate on every update.

## Estimation Rules

### Fibonacci Scale
- Story points must be from: 1, 2, 3, 5, 8, 13.
- No fractional, negative, or non-Fibonacci values.
- Points represent relative effort, complexity, and uncertainty combined.

### Spikes Produce Output
- A spike is done only when it produces concrete output:
  - Follow-up `task` or `story` with estimate, OR
  - A documented decision with rationale, OR
  - Explicit conclusion that no action is needed.

## Maintenance Rules

### 5% Tech Debt Per Sprint
- Each sprint must allocate minimum 5% of capacity to items labeled `tech-debt`.

### Retro Items Become Tasks
- Every retrospective improvement item gets a task within 48 hours.
- Label: `labels: ["retro-item"]`.

### Stale Task Rule
- If a task stays `todo` for 3+ consecutive sprints, re-evaluate: split, reprioritize, or cancel.

## Backlog Health

### Top 10 Completion
- Top 10 priority items must have complete frontmatter before sprint planning.
- No nulls in: `assignee`, `priority`, `story_points`, `epic`.

### Dependency Freshness
- When a task changes status, check its `blocks` list.
- When a dependency changes to `cancelled`, dependent must be re-evaluated.

## Hierarchy Validation

### Epic Completeness
- An epic is not `done` unless all descendant stories are `done`.

### Story Completeness
- A story must have at least one child task to be estimable.
- A story with no child tasks cannot have `story_points` set.

### Cross-Project Dependencies
- Resolve via `project.md` → `external_projects` map.
- Read only task frontmatter — never code or files outside `.backlog/`.

## Git Integration

### Branch Naming
- Format: `feature/<task-id>-<kebab-case-summary>`.
- Branch off `develop`.

### Commits
- Format: `type(scope): [TASK-ID] message`.
- Example: `feat(auth): [FE-TASK-001] implement login form`.
- Subject line ≤72 characters.

### Pull Requests
- Title references task ID.
- Description lists which dependencies/blocks are resolved.
- Body includes link to backlog item.
