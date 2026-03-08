# OpenProject Skill

## Auto-trigger conditions

Activate this skill whenever the user mentions any of the following:
- OpenProject, work package(s), WP, issue(s), task(s) in the context of OpenProject
- sprint, milestone, version in OpenProject
- project status, roadmap, backlog
- logging time, time entry, spent time in OpenProject
- assigning tasks, changing status, closing issues in OpenProject

## What you can do

You have access to the `openproject-tool` CLI. Use it to read and write data in the connected OpenProject instance.

### Reading data

```bash
openproject-tool whoami
openproject-tool get-projects
openproject-tool get-project <id_or_identifier>
openproject-tool get-work-packages [--project <id>] [--status <name>] [--type <name>] [--assignee <id>] [--limit 50]
openproject-tool get-work-package <id>
openproject-tool get-comments <wp_id>
openproject-tool get-time-entries [--project <id>] [--wp <id>]
openproject-tool get-me
openproject-tool get-users
openproject-tool get-assignees <project_id>
openproject-tool get-statuses
openproject-tool get-types
openproject-tool get-priorities
openproject-tool get-versions <project_id>
```

### Writing data

```bash
# Create a work package
openproject-tool create-work-package <project_id> "Subject text" \
  [--type-id <id>] [--status-id <id>] [--priority-id <id>] \
  [--assignee-id <id>] [--description "text"] \
  [--start-date YYYY-MM-DD] [--due-date YYYY-MM-DD] [--story-points N]

# Update a work package
openproject-tool update-work-package <id> \
  [--subject "new subject"] [--status-id <id>] [--assignee-id <id>] \
  [--priority-id <id>] [--due-date YYYY-MM-DD] [--percent-done N] \
  [--description "text"]

# Add a comment
openproject-tool add-comment <wp_id> "Comment text"

# Log time (hours as decimal, e.g. 1.5 = 1h 30m)
openproject-tool log-time <wp_id> <hours> [--date YYYY-MM-DD] [--comment "text"]

# Delete a time entry
openproject-tool delete-time-entry <entry_id>
```

## Workflow guidelines

1. **Always verify the connection first** with `whoami` if there is any doubt.
2. **Resolve names to IDs** before writing: use `get-statuses`, `get-types`, `get-priorities` and `get-users` to map human names to the numeric IDs the API requires.
3. **Confirm before writing** — always summarise what you are about to create/update and ask for confirmation unless the user has already confirmed.
4. **Compact output** — the CLI returns compact JSON. When presenting results, format them clearly as a table or bullet list rather than raw JSON.
5. **Error handling** — if the CLI returns `{"error": "..."}`, surface the message to the user and suggest a fix.

## Example interactions

- "Show me all open bugs in project X" → `get-work-packages --project X --type Bug --status "In Progress"`
- "What's the status of WP 42?" → `get-work-package 42`
- "Create a task 'Fix login page' in project 5" → resolve IDs then `create-work-package`
- "Log 2h on WP 100 with comment 'code review'" → `log-time 100 2 --comment "code review"`
- "What did I work on this week?" → `get-time-entries`, filter by user
