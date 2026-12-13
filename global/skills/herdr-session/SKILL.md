---
name: herdr-session
description: Open a new herdr tab with a Claude session in it, or look at and talk to the sessions already running. Use when the user says "open a session", "new tab", "start an agent for X", "neue Session", "mach ein Tab auf", "run this in herdr", or names herdr. Everything needed is here - never search the web for what herdr is.
---

# herdr-session

herdr is the terminal workspace manager the user runs his Claude sessions in: workspaces
hold tabs, tabs hold panes, a pane can host an agent. The `herdr` CLI controls the running
server and answers in JSON. It is installed on every machine he uses.

The user wants **a new tab**, not a split pane, and he wants it whether or not this session
itself runs inside herdr. Where this differs from herdr's own skill, this skill wins.

## Open a new session

```bash
# 1. Workspace: the one named like the project, else the current one, else the focused one
herdr workspace list
# 2. New tab. Read .result.root_pane.pane_id from the answer, never guess an ID
herdr tab create --workspace <workspace_id> --cwd "<project dir>" --label "<short name>" --no-focus
# 3. Claude in that pane. <name>: lowercase, [a-z][a-z0-9_-]*, unique among live agents
herdr agent start <name> --kind claude --pane <pane_id>
# 4. Only if he gave a task: his words, not a rewrite
herdr agent prompt <name> "<task>"
```

Then tell him in one line: tab label, workspace, agent name.

`agent start` answers `agent_not_ready` ... `blocked during startup` when Claude shows its
"trust this folder?" dialog (first session in a folder). The tab and agent exist; tell him
to confirm the dialog in that tab, then send the task. Do not answer it for him.

- Use `--focus` instead of `--no-focus` when he wants to work in the tab himself right away.
- No workspace for the project yet: ask before `herdr workspace create --cwd <dir> --label <name>`.
- On another machine: put `--machine <label>` after `herdr` on **every** command
  (`herdr machine list` shows the labels). IDs belong to one machine.

## Look and talk

```bash
herdr agent list                                   # idle | working | blocked | done | unknown
herdr pane read <pane_id> --source recent-unwrapped --lines 80
herdr agent prompt <name-or-pane> "<text>" --wait --timeout 120000
herdr tab focus <tab_id>                           # put a session in front of him
```

`blocked` means the agent waits on a question or approval: read it and ask the user, never
answer for him. `unknown` is not "done": read the pane.

## Never

- Close, kill or restart a pane, tab, workspace or the herdr server unless he says so.
- Run bare `herdr` (it attaches the TUI) or probe a command by leaving its arguments out
  (`herdr workspace create` with no arguments creates one).

## More

Anything not covered here: `herdr <group>` prints that group's commands (`herdr pane`,
`herdr worktree`, ...), `herdr <group> <command> --help` its options, and `herdr --skill`
the full official skill. Its `HERDR_ENV` check does not apply here.
