---
name: op-wp
description: Show full details of a single work package including comments
---

Require one argument: the work package ID.

Run in parallel:
1. `openproject-tool get-work-package <id>`
2. `openproject-tool get-comments <id>`

Display a structured summary:

**Work Package #<id> — <subject>**

| Field | Value |
|-------|-------|
| Type | ... |
| Status | ... |
| Priority | ... |
| Project | ... |
| Assignee | ... |
| Version | ... |
| Start date | ... |
| Due date | ... |
| % Done | ... |
| Est. time | ... |
| Spent time | ... |
| Story points | ... |
| Created | ... |
| Updated | ... |

**Description:**
<description>

**Comments (<count>):**
For each comment: `[date] <author>: <text>`

**Example:** `/op-wp 42`
