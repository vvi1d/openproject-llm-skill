# OpenProject Toolkit — Claude Code Guide

## Overview

This toolkit integrates OpenProject with Claude Code. It provides:
- A Python CLI tool (`openproject-tool`) that communicates with the OpenProject API v3
- Claude Code skills, commands, hooks, and an analyst agent

## Setup

### 1. Install the CLI

```bash
# Using uv (recommended)
uv pip install -e .

# Or pip
pip install -e .
```

### 2. Configure credentials

```bash
cp .env.example .env
# Edit .env and set:
# OPENPROJECT_URL=https://your-instance.openproject.com
# OPENPROJECT_API_TOKEN=your_personal_token
```

Generate your token at: `<your-instance>/my/access_token`
(My account → Access tokens → API → Generate)

### 3. Verify connection

```bash
openproject-tool whoami
```

## CLI Reference

| Command | Description |
|---------|-------------|
| `whoami` | Check connection + show current user |
| `get-projects` | List all accessible projects |
| `get-project <id>` | Get project details |
| `get-work-packages` | List WPs (supports --project, --status, --type, --assignee, --limit) |
| `get-work-package <id>` | Get single WP details |
| `create-work-package <proj> <subject>` | Create new WP (+ optional flags) |
| `update-work-package <id>` | Update WP fields |
| `get-comments <wp_id>` | List WP comments |
| `add-comment <wp_id> <text>` | Post a comment |
| `get-time-entries` | List time entries (supports --project, --wp, --limit) |
| `log-time <wp_id> <hours>` | Log time (+ --date, --comment) |
| `delete-time-entry <id>` | Delete a time entry |
| `get-me` | Show current user |
| `get-users` | List active users |
| `get-assignees <project_id>` | List users assignable in a project |
| `get-statuses` | List WP statuses |
| `get-types` | List WP types |
| `get-priorities` | List WP priorities |
| `get-versions <project_id>` | List project versions/sprints |

## Slash Commands

| Command | Description |
|---------|-------------|
| `/op-whoami` | Connection check |
| `/op-projects [id]` | List projects or show one |
| `/op-wps` | List work packages with filters |
| `/op-wp <id>` | Full WP detail + comments |
| `/op-create-wp` | Guided WP creation |
| `/op-update-wp <id>` | Update WP interactively |
| `/op-log-time <wp_id> <hours>` | Log time |
| `/op-time-entries` | List time entries |

## Output format

All CLI commands output compact JSON. Key fields only, no HAL/hypermedia noise:
- Dates normalised to `YYYY-MM-DD`
- Durations normalised to `Xh Ym`
- Users simplified to `{id, login, name, email}`
- Links resolved to name + ID pairs

## Architecture

```
openproject_tool/
├── config.py       — Loads OPENPROJECT_URL + OPENPROJECT_API_TOKEN from env
├── client.py       — Typed HTTP client with retry + rate-limit handling
├── normalizer.py   — Compresses API responses to compact dicts
└── cli.py          — Click CLI exposing all commands

skills/openproject/skill.md   — Auto-trigger rules for the skill
commands/*.md                 — Slash command definitions
hooks/session-start.md        — Connection check on session start
agents/openproject-analyst.md — Deep analysis agent
```

## Authentication

Authentication uses HTTP Basic Auth with:
- Username: `apikey` (literal string)
- Password: your personal API token

This is the pattern used by all OpenProject API v3 clients.
