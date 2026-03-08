# SessionStart Hook — OpenProject Tool

When a Claude Code session starts in this project, run the following to check if openproject-tool is configured and accessible:

```bash
openproject-tool whoami 2>/dev/null
```

## Behavior

- If the command succeeds and returns `{"connected": true, ...}`, display:
  ```
  ✓ OpenProject connected as <user_name> (<email>)
    Instance: $OPENPROJECT_BASE_URL
  ```
- If the command fails due to missing credentials, display:
  ```
  ⚠ OpenProject: not configured
    Set OPENPROJECT_BASE_URL and OPENPROJECT_API_KEY in your .env file.
    See README.md for setup instructions.
  ```
- If the command fails due to network/auth error, display:
  ```
  ✗ OpenProject: connection failed — <error message>
  ```

Do not block the session from starting. This is informational only.
