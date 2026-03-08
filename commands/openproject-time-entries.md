# /openproject-time-entries

View time entries with filtering.

## Usage

```
/openproject-time-entries [project] [user] [date-range]
```

## Instructions

1. Parse any filters the user specifies (project, user, date range).
2. Run:
   ```bash
   openproject-tool get-time-entries \
     [--project-id ID] \
     [--work-package-id ID] \
     [--user-id me|ID] \
     [--from-date YYYY-MM-DD] \
     [--to-date YYYY-MM-DD]
   ```
3. Present results as a table: Date | WP | Hours | Activity | Comment.
4. Show totals at the bottom: total hours by activity and grand total.

## Examples
- `/openproject-time-entries` — my recent time entries
- `/openproject-time-entries this week` — entries from this week
- `/openproject-time-entries project:Alpha` — time logged on Project Alpha
