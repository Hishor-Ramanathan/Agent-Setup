---
name: ask-secret
description: Use whenever you need a password, API key, token, WiFi key or other secret from the user — opens a local form in their browser instead of asking them to paste it in chat or type it into a terminal. Values land in local files and never enter the conversation.
---

# ask-secret

The user types secrets into a local browser form. Each value goes to its own file; you move it
to where it is needed by shell redirection, without ever seeing it.

## Steps

1. **Say in one line** what you'll ask for and where it goes ("A form is opening for the Haus45 WiFi password; it goes into netplan on `one`").
2. **Start the form with `run_in_background: true`** (it opens the browser by itself):
   ```bash
   python ~/.claude/skills/ask-secret/secret_form.py --title "Haus45 WiFi" \
     --note "Goes into /etc/netplan on the server" WIFI_PSK="WiFi password"
   ```
   One `NAME="Label"` per value. NAME becomes the file name (letters, digits, `_`).
   **User on the phone / away from the laptop?** Add `--phone`, then read the output file's
   `PHONE https://msi.<tailnet>.ts.net:8443/…` line and give the user that link (tailnet only,
   switched off automatically when the form exits).
3. **Wait for the exit notification** — no need to ask "done?". Output ends with
   `SAVED <dir>` and the length of each value (a sanity check you may mention). Exit 2 = timed out; ask the user.
4. **Use the value by redirection only**, never on a command line:
   ```bash
   ssh hishor@one 'sudo tee /root/haus45.psk >/dev/null' < "<dir>/WIFI_PSK"
   ssh hishor@one 'cat >> ~/media-server/.env' < <(printf 'API_KEY='; cat "<dir>/API_KEY"; echo)
   ```
   On the remote side read it into a variable (`P=$(sudo cat /root/x)`) and keep it out of output (redact with `sed` when showing a config).
5. **Delete the folder** when done: `rm -rf "<dir>"` (and any remote temp copy).

## Never

- `cat`, `echo`, `Read`, or `grep` a value file into the conversation.
- Put a value into a command argument (it shows in the transcript and `ps`).
- Use this for non-secret answers — just ask in chat.
