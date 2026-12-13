---
name: pass-secret
description: Use whenever a secret that already exists somewhere (a .env value, a key file, a token) has to get to another machine, checkout or agent — laptop to server, server to laptop, one .env into another. Copies it machine to machine by pipe, so neither the user nor you ever see or paste it. Only when the secret exists nowhere yet, use ask-secret.
---

# pass-secret

The user should never copy-paste a secret that already sits in a file. Move it yourself:

```bash
python ~/.claude/skills/pass-secret/pass_secret.py SOURCE DEST
```

A place is `[host:]path[#KEY]`. With `#KEY` one env value is read, and written by replacing
or appending that key's line; without, the whole file is copied. New files get mode 600.

```bash
# one .env value, laptop to server
python ~/.claude/skills/pass-secret/pass_secret.py \
  "C:/Projects/Thamarai/main/.env.local#SMTP_PASSWORD" "hishor@one:~/projects/Thamarai/.env.local#SMTP_PASSWORD"
# a key file, laptop to server
python ~/.claude/skills/pass-secret/pass_secret.py \
  "~/Downloads/key.json" "hishor@one:~/.config/thamarai/google-service-account.json"
```

Output is one line, `PASSED <n> bytes -> DEST`. That is all you report.

## Finding the source

You may list where a secret lives by **names only**: `grep -l`, `grep -o '^[A-Z_]*='`, `ls`.
Never print a value. If it exists nowhere, use `ask-secret` (the user types it once), then
`pass-secret` from the saved file to every place that needs it.

## Setting a non-secret path next to it

A path such as `GOOGLE_SERVICE_ACCOUNT_FILE=~/.config/...` is not secret: write it with a
normal command.

## Never

- `cat`, `echo`, `Read` or `grep` without `-l`/`-o` a secret file into the conversation.
- Put a value into a command argument (transcript and `ps` show it).
- Ask the user to paste a secret that already exists in a file you can reach.
