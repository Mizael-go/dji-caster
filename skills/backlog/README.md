# Backlog Skill

Structured task management system for AI agents — YAML frontmatter, status lifecycle, dependency DAG, Fibonacci estimation, and cross-project coordination.

## About

Activates when `.backlog/` exists in project root or user mentions backlog/tasks/tickets. Tasks live as individual markdown files with typed frontmatter; a dashboard (`backlog.md`) groups them by status. Dependencies form a directed acyclic graph — no circular chains, no orphan children.

## Quick Start

- Create `.backlog/` in project root with a `project.md`, `backlog.md`, `tasks/`, `epics/`, and `sprints/`
- Read `backlog.md` first for task overview, then drill into `tasks/<ID>.md`
- Create tasks using the template in `SKILL.md`, fill all `<< >>` placeholders
- Change status in frontmatter, keep `backlog.md` dashboard in sync
- Run `python .backlog/scripts/export_estimate.py` to generate PDF estimation reports
- Commit format: `type(scope): [TASK-ID] message`

## Structure

```
.backlog/
├── project.md        # Project config + external_projects map
├── AGENTS.md         # Backlog system instructions for AI
├── backlog.md        # Task dashboard grouped by status
├── tasks/            # TASK, BUG, STORY, SPIKE, CHORE
├── epics/            # Epics only
├── sprints/          # Sprint definitions
```

## Reference Files

- `rules/field-reference.md` — Full frontmatter field table, task ID format, project config schema
- `rules/workflow-reference.md` — Status lifecycle (6 states, 11 transitions), dependency semantics, parent/child hierarchy, cascading
- `rules/process-reference.md` — Type-specific rules (story/bug/spike/chore), quality rules, estimation (Fibonacci), maintenance (5% tech debt), git integration

## Scripts

- `scripts/export_estimate.py` — Export story point estimation data as PDF reports
- `scripts/generate_invoices.py` — Generate invoice documents from backlog data

## Status Lifecycle

![Backlog Status Lifecycle](status-lifecycle.svg)

Open `status-lifecycle.excalidraw` in [Excalidraw](https://excalidraw.com) for the interactive diagram.

Core rule: `todo → in-progress` only if all `depends_on` are `done`.

## Development

This directory is a git repo (branch `develop`). Commits follow Angular conventional commits format. No push without approval.

## License

MIT — see [LICENSE](LICENSE).
