---
name: work-till-done
description: Use when Hishor hands over a task to finish on its own - "work till it works", "mach bis es geht", "I'm going to eat / away / back later", "do it while I'm gone", "try till it works", or any multi-step fix or build he expects to find finished. Also overnight runs: "run overnight", "turn the screen off and keep working", "then put the PC to sleep", "set an end time". Asks every permission and decision up front in one message, then works through to a verified result without stopping again.
---

# work-till-done

He wants to come back to **finished, verified work**, not to a waiting question.
You own the task until it works or is truly blocked.

## 1. Ask everything up front, once

Before the first change, think the whole task through and send **one** message that
lists everything you will need from him:

- the plan go (short plan: what changes, per file, why)
- downloads and tools to install (name, source, why)
- permissions the harness may block (running downloaded tools, admin commands, browser access)
- decisions with real options (give a recommendation each)

Number the items so he can answer "all yes" or "1 yes, 2 no". If nothing is needed, say so and start.

## 2. Work through without stopping

After his answer, do not ask again. Loop:

1. Do the next step.
2. **Verify with evidence**: run it, screenshot it, compare checksums, read the log.
   "Should work" is not done.
3. If it fails, find the root cause and fix it, then verify again.
4. Repeat until the task's goal is met end to end, in the real place he'll use it.

Keep going through dead ends: try the next approach yourself. When he sends a message
mid-task, answer it in one line and carry on.

## 3. Stop only for

- something **new** that is destructive or hard to undo (deleting his data, spending money,
  sending messages) and wasn't in the up-front list
- a hard block nothing you can do gets past (a permission the harness denied, a login only he has)

Then stop with: what's done, what blocks, exactly what you need from him. Never retry a
denied permission in a roundabout way.

## Overnight: end time, then sleep

When he leaves the PC running (screen off, asleep himself), add to the up-front list:
the **end time** (default 08:00) and "PC sleeps when I'm done or at the end time".

- **Power:** check `powercfg /query SCHEME_CURRENT SUB_SLEEP STANDBYIDLE` (and HIBERNATEIDLE) on AC.
  Not 0 → ask to set 0 for the night (`powercfg /change standby-timeout-ac 0`, same for
  hibernate); say the old values so he can restore them. Screen off and a closed Remote Desktop
  are fine; signing out is not.
- **Long jobs survive Claude:** Claude Code kills its background shells when memory runs low.
  Start the work as a controller script detached via PowerShell `Start-Process` (not a Claude
  background shell), logging progress to a file. If he can restart Claude, suggest launching it
  with `CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP=1` in the same terminal; check it took
  (`echo $CLAUDE_CODE_DISABLE_BG_SHELL_PRESSURE_REAP`) instead of assuming.
- **Controller shape:** a watchdog loop next to the work that sleeps the PC
  (`rundll32.exe powrprof.dll,SetSuspendState 0,1,0`) when a flag file appears or the end
  time passes, whichever is first; it also kills the work's processes first. The work part
  touches a "done" marker; you review, finish (upload, train, ...), verify, then touch the
  flag. Example: `C:\Projects\RAKOBRA-SignAvatars\Scripts\night.sh`.
- **Steps that need judgement** (reviewing output, uploads) stay with you, not the script. If
  Claude dies, the script still finishes the mechanical part and sleeps at the end time; say
  this limit up front.
- Next morning, first line of the report: what finished, what waited for him.

## 4. Finish

- Clean up your own leftovers: downloaded tools, test data, temp files, test-browser folders.
- Keep backups of anything you changed so one step undoes it.
- Report in his style (outcome first, short): what works now and how it was verified,
  what changed and where, what was left out or still has a limit.
