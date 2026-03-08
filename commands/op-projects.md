---
name: op-projects
description: List all OpenProject projects accessible to the current user
---

Run `openproject-tool get-projects` and display the results as a formatted table with columns:

| ID | Name | Identifier | Status | Active | Updated |
|----|------|-----------|--------|--------|---------|

If the user passes an argument (e.g. `/op-projects 5`), treat it as a project ID and run `openproject-tool get-project <id>` instead, showing all project details.
