---
name: op-whoami
description: Check the OpenProject connection and show the authenticated user
---

Run `openproject-tool whoami` and display the result in a friendly format showing:
- User name and login
- Email
- Connected instance URL
- Connection status (ok / error)

If the connection fails, show the error and suggest checking the `.env` file for `OPENPROJECT_URL` and `OPENPROJECT_API_TOKEN`.
