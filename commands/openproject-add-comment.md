# /openproject-add-comment

Add a comment to a work package.

## Usage

```
/openproject-add-comment <work_package_id> <comment>
```

## Instructions

1. Show the user a preview:
   ```
   Add comment to WP #<id>:
   "<comment>"
   Proceed? (yes/no)
   ```
2. On confirmation, run:
   ```bash
   openproject-tool add-comment <work_package_id> "<comment>"
   ```
3. Confirm success with the comment ID and timestamp.

## Notes
- Comments support Markdown formatting.
- The work package ID can be found via `/openproject-work-packages`.
