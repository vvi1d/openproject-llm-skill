# SessionStart Hook — OpenProject

**Hook type:** SessionStart

At the start of every session, silently verify the OpenProject connection by running:

```bash
openproject-tool whoami
```

- If the command **succeeds**, display a brief one-line status:
  `OpenProject connected — logged in as <name> (<login>)`

- If the command **fails** (non-zero exit or `{"error": ...}` in output), show a warning:
  ```
  ⚠ OpenProject: could not connect.
  Check your .env file — OPENPROJECT_URL and OPENPROJECT_API_TOKEN must be set.
  Generate a token at: <your-instance>/my/access_token
  ```
  Do not block the session; the user can still work.

Do not output anything else during the check.
