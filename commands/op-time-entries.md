---
name: op-time-entries
description: List time entries, optionally filtered by project or work package
---

Parse optional arguments:
- `--project <id>` — filter by project
- `--wp <id>` — filter by work package ID
- `--limit <n>` — default 25

Run `openproject-tool get-time-entries [flags]` and display as a table:

| ID | WP | Hours | Date | Comment | User | Activity |
|----|-----|-------|------|---------|------|----------|

Show a **total hours** summary at the bottom.

**Examples:**
- `/op-time-entries` — all recent entries
- `/op-time-entries --project 5` — entries in project 5
- `/op-time-entries --wp 42` — entries on WP 42
