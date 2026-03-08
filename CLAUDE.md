# OpenProject Tool — Claude Integration Guide

## Overview

This repo provides two things:
1. **`openproject-tool`** — A Python CLI that wraps the OpenProject REST API v3, compressing verbose HATEOAS responses (~30–100 KB) into compact normalized JSON (~1–3 KB) optimized for LLM consumption.
2. **Claude Code plugin** — Skills, commands, hooks, and agents that make Claude automatically useful for OpenProject workflows.

## Plugin Structure

```
skills/openproject-tool/skill.md   ← auto-triggers on OpenProject mentions
commands/openproject-*.md          ← explicit /slash commands
hooks/session-start.md             ← connection check on session start
agents/openproject-analyst.md      ← complex multi-step analysis agent
```

## CLI Quick Reference

```bash
# Authentication check
openproject-tool whoami

# Projects
openproject-tool get-projects
openproject-tool get-project <id>

# Work packages
openproject-tool get-work-packages --project-id <id> --assignee me --status open
openproject-tool get-work-package <id>
openproject-tool create-work-package --project-id <id> --subject "Fix login bug" --type-id 1
openproject-tool update-work-package <id> --status-id 7 --percentage-done 100

# Comments
openproject-tool get-comments <wp_id> --only-comments
openproject-tool add-comment <wp_id> "Investigation complete"

# Time entries
openproject-tool get-time-entries --user-id me --from-date 2024-01-01
openproject-tool add-time-entry --work-package-id <id> --hours "2h 30m" --activity-id 9
openproject-tool delete-time-entry <id>

# Metadata
openproject-tool get-statuses
openproject-tool get-types --project-id <id>
openproject-tool get-priorities
openproject-tool get-versions <project_id>
openproject-tool get-activities
openproject-tool get-users
openproject-tool get-members <project_id>
```

## Response Format

All commands output compact JSON to stdout. Errors follow a standard format:
```json
{"error": true, "message": "...", "status_code": 403}
```

Normalized work package example:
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
  "description": "Users are redirected to 404 after login on Safari.",
  "start_date": "2024-01-15",
  "due_date": "2024-01-22",
  "estimated_time": "4h",
  "spent_time": "2h 30m",
  "percentage_done": 60,
  "created_at": "2024-01-10 09:30 UTC",
  "updated_at": "2024-01-15 14:22 UTC"
}
```

## Duration Format

Input: `"2h"`, `"90m"`, `"1h 30m"`, `"1.5h"` → stored as ISO 8601 (`PT2H`, `PT1H30M`)
Output: always displayed as human-readable `"Xh Ym"`

## Authentication

Uses HTTP Basic Auth with username `apikey` and the personal access token as password. This is OpenProject's recommended method for API access. Set:
```
OPENPROJECT_BASE_URL=https://your-instance.openproject.com
OPENPROJECT_API_KEY=<your-personal-access-token>
```

## Allowed Bash Patterns for Claude

When running as a plugin, restrict tool use to:
```
Bash(openproject-tool *)
```

## Development Notes

- Install with `uv tool install -e .` from the repo root
- Python 3.11+ required
- All API responses are paginated automatically (100 items per page)
- Rate limiting: the client does not retry on 429 — add `--page-size` reduction if needed
- The `lockVersion` field is fetched automatically before PATCH operations (optimistic locking)
