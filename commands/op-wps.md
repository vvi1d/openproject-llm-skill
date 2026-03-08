---
name: op-wps
description: List work packages — optionally filter by project, status or type
---

Parse the user's arguments (all are optional):
- `--project <id>` or `-p <id>` — project ID or identifier
- `--status <name>` — e.g. "New", "In Progress", "Closed"
- `--type <name>` — e.g. "Task", "Bug", "Feature"
- `--assignee <id>` — user ID
- `--limit <n>` — default 25

Build and run the appropriate `openproject-tool get-work-packages` command.

Display results as a table:

| ID | Subject | Type | Status | Assignee | Priority | Due | Updated |
|----|---------|------|--------|----------|----------|-----|---------|

If no project is specified, note that results are from all projects.

**Example:** `/op-wps --project myproject --status "In Progress" --type Bug`
