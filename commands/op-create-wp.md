---
name: op-create-wp
description: Create a new work package in OpenProject interactively
---

Guide the user through creating a work package.

**Step 1 — Gather required info**

If the user hasn't provided it, ask for:
- Project (run `openproject-tool get-projects` to show choices if needed)
- Subject / title

**Step 2 — Gather optional info** (skip fields the user has already specified)

Offer to set:
- Type (run `openproject-tool get-types` and show list)
- Status (run `openproject-tool get-statuses` and show list)
- Priority (run `openproject-tool get-priorities` and show list)
- Assignee (run `openproject-tool get-assignees <project_id>` and show list)
- Description
- Due date

**Step 3 — Confirm**

Show a summary of what will be created and ask the user to confirm before running:

```
openproject-tool create-work-package <project_id> "<subject>" \
  [--type-id <id>] [--status-id <id>] [--priority-id <id>] \
  [--assignee-id <id>] [--description "<text>"] [--due-date YYYY-MM-DD]
```

**Step 4 — Display result**

Show the created work package ID and a link: `<OPENPROJECT_URL>/work_packages/<id>`
