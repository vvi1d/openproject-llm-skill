# /openproject-projects

List and explore OpenProject projects.

## Usage

```
/openproject-projects [filter]
```

## Instructions

1. Run `openproject-tool get-projects` to fetch all accessible projects.
2. Present results as a compact list: `ID | Name | Status | Identifier`.
3. If the user specifies a filter (e.g., "active only"), apply appropriate filters.
4. Offer to drill into a specific project (versions, members, work packages).

## Command Reference

```bash
openproject-tool get-projects [--filter JSON] [--sort-by JSON]
openproject-tool get-project <id_or_identifier>
openproject-tool get-versions <project_id>
openproject-tool get-members <project_id>
```
