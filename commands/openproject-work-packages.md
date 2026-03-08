# /openproject-work-packages

List work packages with filtering support.

## Usage

```
/openproject-work-packages [project] [filters...]
```

## Instructions

1. If a project is specified by name (not ID), run `openproject-tool get-projects` to resolve it.
2. Run the appropriate `openproject-tool get-work-packages` command with any filters the user specified.
3. Present results in a readable table or list format — don't dump raw JSON.
4. Group by status or type if there are many results.

## Examples

- `/openproject-work-packages` — all accessible work packages
- `/openproject-work-packages Project Alpha` — work packages in a specific project
- `/openproject-work-packages assignee:me status:open` — my open tasks
- `/openproject-work-packages project:42 type:Bug` — bugs in project 42

## Command Reference

```bash
openproject-tool get-work-packages \
  [--project-id ID] \
  [--status STATUS_NAME_OR_ID] \
  [--assignee me|USER_ID] \
  [--type TYPE_NAME] \
  [--version VERSION_ID] \
  [--filter JSON_ARRAY] \
  [--sort-by '[[\"updatedAt\",\"desc\"]]']
```
