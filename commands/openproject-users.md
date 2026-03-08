# /openproject-users

List users or members of a project.

## Usage

```
/openproject-users [project_id]
```

## Instructions

1. If a project ID is specified, list project members:
   ```bash
   openproject-tool get-members <project_id>
   ```
2. Otherwise, list all users (requires admin permission):
   ```bash
   openproject-tool get-users [--status active] [--name NAME]
   ```
3. Present as a table: ID | Name | Login | Email | Status/Role.
4. Note: `--assignee me` in work package commands resolves to the current user automatically.
