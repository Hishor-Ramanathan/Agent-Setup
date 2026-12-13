---
name: show-secret
description: Use whenever the user needs to SEE a password, API key, token or .env value that lives on a machine (e.g. WebDAV login for the iPad, a key from a server .env) — pipes it into a local browser page with Show/Copy buttons, so the value never enters the conversation. The counterpart of ask-secret.
---

# show-secret

The secret goes from its file straight into a one-shot page by a pipe. You see only key names
and lengths; the user sees the values, taps Copy, taps Done.

## Steps

1. **Say in one line** what the page will show ("A page is opening with the WebDAV login for Remotely Save").
2. **Pipe the secret in, with `run_in_background: true`:**
   ```bash
   ssh hishor@one 'sudo cat /etc/vault-webdav/env' | python ~/.claude/skills/show-secret/show_secret.py \
     --title "WebDAV for the iPad" --note "Remotely Save, server https://one.<tailnet>.ts.net:8443" --phone
   ```
   An env file (`KEY=VALUE` lines) becomes one row per key; anything else is one value.
   **User on the phone / iPad / away from the laptop?** Add `--phone`, read the
   `PHONE https://msi.<tailnet>.ts.net:8443/…` line and give the user that link (tailnet only,
   switched off when the page exits). Without it the page opens in the laptop's browser.
3. **Wait for the exit notification.** `DONE` = the user tapped Done; exit 2 = 10 min timeout.

## Never

- Run the source command without the pipe, or `tee` it anywhere: its output would land in the conversation.
- Put a secret into a command argument.
- Use this for non-secret values. Just say them in chat.
