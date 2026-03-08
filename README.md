# OpenProject Tool

Compact CLI for the [OpenProject](https://www.openproject.org/) REST API v3, designed for natural-language interaction via [Claude Code](https://claude.ai/code).

Compresses verbose HATEOAS API responses (30–100 KB) into lean normalized JSON (1–3 KB) that LLMs can process efficiently.

## Features

- **Full CRUD** on work packages, comments, and time entries
- **Smart response normalization** — strips `_links`/`_embedded`/`_type` noise, converts ISO 8601 durations to `"Xh Ym"`, formats timestamps
- **Auto-pagination** — fetches all pages transparently
- **Flexible duration input** — `"2h"`, `"90m"`, `"1h 30m"`, `"1.5h"` all accepted
- **Claude Code plugin** — auto-triggering skill, slash commands, session hook, and analyst agent
- **Single env config** — just `OPENPROJECT_BASE_URL` + `OPENPROJECT_API_KEY`

## Requirements

- Python 3.11+
- [`uv`](https://docs.astral.sh/uv/) package manager

## Installation

```bash
# From PyPI (when published)
uv tool install openproject-tool

# From source
git clone https://github.com/your-org/openproject-tool
cd openproject-tool
uv tool install -e .
```

## Configuration

### 1. Get your API token

In OpenProject: **My Account → Access token → Generate**

> **Note:** Only one token exists per user. Generating a new one invalidates the old one.

### 2. Set environment variables

```bash
cp .env.example .env
```

Edit `.env`:
```env
OPENPROJECT_BASE_URL=https://your-instance.openproject.com
OPENPROJECT_API_KEY=your-personal-access-token
```

The tool searches for `.env` starting in the current directory up to the root, and also checks `~/.config/openproject-tool/.env`.

### 3. Verify connection

```bash
openproject-tool whoami
```

Expected output:
```json
{"connected": true, "user": {"id": 5, "name": "Jane Smith", "login": "jane", "email": "jane@company.com"}}
```

## Claude Code Plugin Setup

To use the natural language interface with Claude Code:

1. Install the CLI tool (see above)
2. Copy or symlink the plugin directories into your Claude Code configuration:
   ```bash
   # Copy plugin files to your project's .claude directory
   cp -r skills commands hooks agents .claude/
   ```
   Or install globally by adding to `~/.claude/`:
   ```bash
   mkdir -p ~/.claude
   cp -r skills commands hooks agents ~/.claude/
   ```
3. Start a new Claude Code session — the connection status will appear automatically.

### Plugin capabilities

| Feature | Description |
|---------|-------------|
| **Auto-skill** | Activates when you mention work packages, sprints, time tracking, etc. |
| `/openproject-projects` | List and explore projects |
| `/openproject-work-packages` | List work packages with filtering |
| `/openproject-work-package <id>` | Full detail view with comments |
| `/openproject-add-comment <id> <text>` | Add a comment (with preview) |
| `/openproject-add-time <id> <duration>` | Log time (with preview) |
| `/openproject-delete-time <id>` | Delete a time entry (with preview) |
| `/openproject-time-entries` | View time logs with filtering |
| `/openproject-users [project]` | List users or project members |

## CLI Reference

### Authentication

```bash
openproject-tool whoami
```

### Projects

```bash
openproject-tool get-projects
openproject-tool get-project <id_or_identifier>
openproject-tool get-versions <project_id>
openproject-tool get-members <project_id>
```

### Work Packages

```bash
# List with filters
openproject-tool get-work-packages \
  --project-id 42 \
  --assignee me \
  --status "In Progress" \
  --sort-by '[["updatedAt","desc"]]'

# Single work package
openproject-tool get-work-package 123

# Create
openproject-tool create-work-package \
  --project-id 42 \
  --subject "Fix login redirect" \
  --type-id 1 \
  --assignee-id 5 \
  --estimated-hours "4h"

# Update
openproject-tool update-work-package 123 \
  --status-id 7 \
  --percentage-done 100
```

### Comments

```bash
openproject-tool get-comments 123
openproject-tool get-comments 123 --only-comments
openproject-tool add-comment 123 "Investigation complete, PR up for review."
```

### Time Entries

```bash
# View
openproject-tool get-time-entries --user-id me --from-date 2024-01-01
openproject-tool get-activities  # find activity IDs

# Log time
openproject-tool add-time-entry \
  --work-package-id 123 \
  --hours "2h 30m" \
  --activity-id 9 \
  --comment "Implemented OAuth2 flow"

# Delete
openproject-tool delete-time-entry 456
```

### Metadata

```bash
openproject-tool get-statuses
openproject-tool get-types [--project-id 42]
openproject-tool get-priorities
openproject-tool get-activities
```

## Response Format

All commands output JSON to stdout. Errors use a standard format:

```json
{"error": true, "message": "Not found: /api/v3/work_packages/999", "status_code": 404}
```

Normalized work package:
```json
{
  "id": 42,
  "subject": "Fix login redirect",
  "type": "Bug",
  "status": "In Progress",
  "priority": "High",
  "assignee": "Jane Smith",
  "project": "Backend",
  "version": "Sprint 12",
  "description": "Users hit 404 after login on Safari.",
  "start_date": "2024-01-15",
  "due_date": "2024-01-22",
  "estimated_time": "4h",
  "spent_time": "2h 30m",
  "percentage_done": 60,
  "created_at": "2024-01-10 09:30 UTC",
  "updated_at": "2024-01-15 14:22 UTC"
}
```

## Development

```bash
git clone ...
cd openproject-tool
uv sync
uv run openproject-tool whoami
```

## License

MIT
