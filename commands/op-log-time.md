---
name: op-log-time
description: Log time spent on a work package
---

Parse arguments (or ask if missing):
- Work package ID (required)
- Hours as decimal, e.g. `1.5` = 1h 30m (required)
- `--date YYYY-MM-DD` (default: today)
- `--comment "text"` (optional)

Confirm the entry before running:

```
openproject-tool log-time <wp_id> <hours> [--date <date>] [--comment "<text>"]
```

Display the created time entry with confirmation.

**Examples:**
- `/op-log-time 42 2` — log 2h on WP 42 today
- `/op-log-time 42 1.5 --date 2024-01-15 --comment "code review"` — log 1h 30m with comment
