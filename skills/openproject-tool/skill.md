# OpenProject Tool Skill

## Trigger

Auto-activate when the user mentions: OpenProject work packages, tasks, issues, sprints, versions, milestones, time tracking/logging, projects in OpenProject, or asks to query/update their project management system — without requiring an explicit slash command.

## What this skill enables

You have access to the `openproject-tool` CLI to interact with OpenProject via the REST API v3. Use it to answer questions and perform actions on the user's OpenProject instance.

## Authentication

Credentials are loaded automatically from the environment:
- `OPENPROJECT_BASE_URL` — your OpenProject instance URL (e.g. `https://company.openproject.com`)
- `OPENPROJECT_API_KEY` — personal access token from _My Account → Access token_

Verify connection with: `openproject-tool whoami`

## Available Commands

### Discovery / Read
```
openproject-tool whoami
openproject-tool get-projects [--filter JSON] [--sort-by JSON]
openproject-tool get-project <project_id>
openproject-tool get-statuses
openproject-tool get-types [--project-id ID]
openproject-tool get-priorities
openproject-tool get-versions <project_id>
openproject-tool get-users [--status active|locked] [--name NAME]
openproject-tool get-members <project_id>
openproject-tool get-activities
```

### Work Packages
```
openproject-tool get-work-packages [--project-id ID] [--status STATUS] [--assignee me|ID] [--type TYPE] [--version ID] [--filter JSON] [--sort-by JSON]
openproject-tool get-work-package <id>
openproject-tool create-work-package --project-id ID --subject "Title" [--type-id ID] [--status-id ID] [--assignee-id ID] [--priority-id ID] [--description TEXT] [--start-date YYYY-MM-DD] [--due-date YYYY-MM-DD] [--estimated-hours "2h"] [--version-id ID] [--parent-id ID]
openproject-tool update-work-package <id> [--subject TEXT] [--status-id ID] [--assignee-id ID] [--priority-id ID] [--description TEXT] [--start-date DATE] [--due-date DATE] [--estimated-hours "4h"] [--percentage-done 50] [--version-id ID]
```

### Comments & Activities
```
openproject-tool get-comments <work_package_id> [--only-comments]
openproject-tool add-comment <work_package_id> "Comment text"
```

### Time Tracking
```
openproject-tool get-time-entries [--project-id ID] [--work-package-id ID] [--user-id me|ID] [--from-date YYYY-MM-DD] [--to-date YYYY-MM-DD]
openproject-tool add-time-entry --work-package-id ID --hours "2h 30m" --activity-id ID [--spent-on YYYY-MM-DD] [--comment TEXT]
openproject-tool delete-time-entry <id>
```

## Behavior Guidelines

### Read operations
- Run commands directly without asking for confirmation
- Summarize results clearly; don't dump raw JSON at the user
- For large result sets, highlight the most relevant items

### Write operations (create, update, add-comment, add-time, delete)
- **Always show a preview** of what will be created/changed before executing
- Ask for confirmation: "Shall I proceed?"
- After executing, show the normalized result

### Resolving IDs
- When the user says "Project Alpha", run `get-projects` first to resolve to an ID
- When they say "assign to me", use `whoami` to get the current user ID
- When they mention a sprint/version by name, run `get-versions` to resolve the ID
- When they say a type like "Bug" or "Feature", run `get-types` to resolve
- Cache resolved IDs within the conversation to avoid redundant calls

### Error handling
- If a command returns `{"error": true, ...}`, explain the error to the user
- Suggest fixes for common issues (missing permissions, wrong IDs, etc.)

### Duration formatting
Accepted formats for `--hours`: `"2h"`, `"90m"`, `"1h 30m"`, `"1.5h"`. The tool converts these to ISO 8601 durations internally.

### Filter syntax
Filters follow OpenProject's JSON filter format:
```json
[{"status": {"operator": "o", "values": []}}, {"assignee": {"operator": "=", "values": ["me"]}}]
```
Common operators: `"="` (equals), `"!"` (not equals), `"o"` (open), `"c"` (closed), `">="`, `"<="`.

## Example Interactions

**"Show me open bugs assigned to me in Project Alpha"**
```bash
# 1. Resolve project
openproject-tool get-projects
# 2. Get filtered work packages
openproject-tool get-work-packages --project-id 42 --type Bug --assignee me --status 1
```

**"Log 2 hours of development on WP #123 for today"**
```bash
# 1. Get activity IDs
openproject-tool get-activities
# 2. Preview and confirm, then:
openproject-tool add-time-entry --work-package-id 123 --hours "2h" --activity-id 9 --comment "Development work"
```

**"What's the status of our current sprint?"**
```bash
openproject-tool get-versions PROJECT_ID
openproject-tool get-work-packages --project-id PROJECT_ID --version SPRINT_ID
```
