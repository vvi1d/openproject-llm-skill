# /openproject-work-package

Get full details for a single work package.

## Usage

```
/openproject-work-package <id>
```

## Instructions

1. Run `openproject-tool get-work-package <id>` to fetch the work package.
2. Then run `openproject-tool get-comments <id> --only-comments` to fetch comments.
3. Present all details in a structured, readable format:
   - Header: `[#ID] Subject (Status — Type)`
   - Meta: project, assignee, priority, version, dates, estimated/spent time
   - Description (if any)
   - Recent comments (up to 5, newest first)
4. Offer follow-up actions: update, add comment, log time.
