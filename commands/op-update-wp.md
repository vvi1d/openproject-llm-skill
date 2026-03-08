---
name: op-update-wp
description: Update fields on an existing work package
---

Require one argument: the work package ID.

First, run `openproject-tool get-work-package <id>` to show current values.

Then ask which fields to change (or use any flags the user already provided):
- `--subject` — new title
- `--status-id` — run `get-statuses` to list options
- `--assignee-id` — run `get-assignees <project_id>` to list options
- `--priority-id` — run `get-priorities` to list options
- `--due-date` — YYYY-MM-DD
- `--percent-done` — 0–100
- `--description` — plain text

Confirm the changes before applying, then run:

```
openproject-tool update-work-package <id> [flags...]
```

Display the updated work package summary.

**Example:** `/op-update-wp 42 --status-id 3 --percent-done 100`
