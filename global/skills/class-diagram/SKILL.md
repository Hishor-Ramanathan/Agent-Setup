---
name: class-diagram
description: Use when the user asks for a class diagram, UML or module/package overview of Python code ("/class-diagram src/parsers", "class diagram of the parsers", "show me the modules", "how do the packages depend on each other"). Runs pyreverse to write mermaid files - deterministic, no hand-drawing, no source reading, minimal tokens. Python only.
---

# class-diagram

pyreverse (part of pylint) reads Python source and writes the diagrams. You only run it.

## Rules

- **Do not read the source files. Do not hand-draw a diagram.** Run the command.
- Run from the root of the repo that owns the code.
- Not Python: say this skill cannot do it and name what can (IntelliJ/PyCharm "Diagrams",
  CodeGraph for call paths). Do not improvise a diagram from reading files.

## Run

`TARGET` is a folder, a file or a dotted package from the request. `NAME` is the target
with `/` and `.` replaced by `_`.

```bash
OUT="docs/diagrams/generated"; mkdir -p "$OUT"
uvx --from pylint pyreverse -o mmd -p NAME -d "$OUT" TARGET
```

This writes into `docs/diagrams/generated/` (machine-owned, overwritten every run):

| File | Shows |
|---|---|
| `classes_NAME.mmd` | classes, attributes, methods, inheritance, typed associations |
| `packages_NAME.mmd` | modules and which imports which. Only when TARGET is a package (has `__init__.py`) |

Report the paths in one line. `.mmd` opens in Obsidian (mermaid-view), VS Code preview and
IntelliJ. For a GitLab/GitHub description, wrap the file's content in a ` ```mermaid ` fence.
A hand-tuned copy belongs one folder up (`docs/diagrams/`), which this skill never writes.

## Flags (only when asked)

- `-k` class names only (compact) · `-A` include ancestors (`ABC`, `Exception`)
- `-c <Class>` centre on one class and everything related to it
- `-o dot` instead of `-o mmd`, then `uvx graphviz2drawio classes_NAME.dot -o NAME.drawio`
  for a draw.io file he can rearrange by hand

## Limit

Structure only. A method that builds another class inside its body is not drawn. For
"who calls whom", use CodeGraph.
