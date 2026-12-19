## Frontmatter Fields

All fields use YAML frontmatter between `---` delimiters.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | string | yes | Unique ID. Format: `<PROJECT>-<TYPE>-<NUM>`. Must match filename. |
| `type` | enum | yes | `task` | `bug` | `story` | `spike` | `chore` |
| `status` | enum | yes | `todo` | `in-progress` | `review` | `on-hold` | `done` | `cancelled`. Default: `todo`. |
| `priority` | enum | yes | `critical` | `high` | `medium` | `low`. Default: `medium`. |
| `severity` | enum | null | `blocker` | `critical` | `major` | `minor` | `trivial`. Bug only. |
| `assignee` | string | null | GitHub username of person working this. |
| `reporter` | string | null | GitHub username of person who created this. |
| `labels` | string[] | yes | Tags. Examples: `tech-debt`, `retro-item`, `frontend`, `backend`. |
| `components` | string[] | yes | Affected area. Examples: `auth`, `api`, `ui`, `database`. |
| `story_points` | number | null | Estimation. Must be Fibonacci: 1, 2, 3, 5, 8, 13. |
| `epic` | string | null | Parent epic ID this belongs to. |
| `sprint` | string | null | Sprint name or ID this is assigned to. |
| `fix_version` | string | null | Release version this targets. |
| `resolution` | enum | null | `done` | `wontfix` | `duplicate` | `cannot-reproduce`. Only when `status` is `done` or `cancelled`. |
| `parent` | string | null | Parent item ID. Use `null` for top-level items. |
| `children` | string[] | yes | IDs of child items. Inverse of `parent`. |
| `depends_on` | string[] | yes | IDs this task blocks on. Cannot start until those are done. |
| `blocks` | string[] | yes | IDs that depend on this. Inverse of `depends_on`. |
| `related_to` | string[] | yes | IDs of related tasks. Purely informational — no status blocking. |
| `due_date` | string | null | Deadline. Format: `YYYY-MM-DD`. |
| `created` | string | yes | Creation date. Format: `YYYY-MM-DD`. |
| `updated` | string | yes | Last modification date. Format: `YYYY-MM-DD`. |

### Task ID Format

```
<PROJECT>-<TYPE>-<NUM>.md
```

| Part | Example | Meaning |
|------|---------|---------|
| PROJECT | `FE` | Frontend, Backend `BE`, API `API`, Mobile `MB` |
| TYPE | `TASK`, `BUG`, `STORY`, `SPIKE`, `CHORE`, `EPIC` | Agile work type |
| NUM | `001` | Sequential, minimum 3 digits |

Files reside in `tasks/` for TASK/BUG/STORY/SPIKE/CHORE, and `epics/` for EPIC.

### Project Configuration

```yaml
---
project_id: "FE"
name: "Frontend Application"
external_projects:
  BE: "../backend/.backlog"
  API: "../api/.backlog"
---
```

Resolution: extract prefix from task ID, look up in `external_projects`, resolve relative path. Unknown prefix = error.
