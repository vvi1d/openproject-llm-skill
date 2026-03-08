# /openproject-add-time

Log time on a work package.

## Usage

```
/openproject-add-time <work_package_id> <duration> [activity] [comment]
```

## Instructions

1. If activity is not specified or is ambiguous, run `openproject-tool get-activities` and ask the user to choose.
2. Show a preview:
   ```
   Log time on WP #<id>:
     Duration : <hours>
     Activity : <activity_name>
     Date     : <today or specified date>
     Comment  : <comment or none>
   Proceed? (yes/no)
   ```
3. On confirmation:
   ```bash
   openproject-tool add-time-entry \
     --work-package-id <id> \
     --hours "<duration>" \
     --activity-id <activity_id> \
     [--spent-on YYYY-MM-DD] \
     [--comment "comment"]
   ```
4. Confirm success with the time entry ID.

## Duration formats
- `"2h"` — 2 hours
- `"90m"` — 90 minutes
- `"1h 30m"` — 1 hour 30 minutes
- `"1.5h"` — 1.5 hours
