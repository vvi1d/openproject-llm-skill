# /openproject-delete-time

Delete a time entry.

## Usage

```
/openproject-delete-time <time_entry_id>
```

## Instructions

1. Fetch the time entry details to show the user what will be deleted:
   ```bash
   openproject-tool get-time-entries --work-package-id <wp_id>
   ```
   Or display known details from context.
2. Show a preview:
   ```
   Delete time entry #<id>:
     Hours    : <duration>
     Date     : <spent_on>
     Activity : <activity>
     Comment  : <comment>
   This action cannot be undone. Proceed? (yes/no)
   ```
3. On confirmation:
   ```bash
   openproject-tool delete-time-entry <id>
   ```
4. Confirm deletion.
