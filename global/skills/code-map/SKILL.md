---
name: code-map
description: Show the user a codebase as modules, interfaces and classes in one interactive page he can expand and read - instead of explaining code as text. Use when he says "zeig mir die Struktur", "show me the interfaces", "welche Klassen gibt es", "wie hängt das zusammen", "code map", or wants to understand a Python or TypeScript project or folder. Deterministic parser, no model drawing. For a mermaid diagram to paste into a merge request, use class-diagram instead.
---

# code-map

He understands structure by seeing it. Walls of text and source files exhaust him. So do
not describe the code: build the page and let him look.

```bash
uvx --from git+https://github.com/Hishor-Ramanathan/code-map code-map <path> --open
```

`<path>` is a repo or a subfolder; the narrower the folder, the cleaner the page. The tool
prints the path of one self-contained HTML file (OS temp folder; `-o <file>` to choose) and
`--open` puts it in his browser. The repo is private: it needs his GitHub login on the
machine. If that is missing, say so and stop.

## Rules

- **Do not read the source files to "prepare" and do not draw a diagram yourself.** Run it.
- After it opens, say in two lines at most: where the page is and what the counts are
  (modules, types, cycles from the tool's summary line). No tour of the code.
- The page embeds source code. It stays a local file: never upload it or publish it as an artifact.
- Python and TypeScript (`.ts`, `.tsx`) only. Anything else: say it is not supported.

## What he sees

| View | Shows |
|---|---|
| Interfaces | every interface, Protocol and abstract class: signatures only, and who implements it |
| Classes | cards per module, collapsed; open one for fields and methods, click a method for its code |
| Diagram | the selected type with its bases, subclasses and used types; and the module import graph, cycles in red |

A Python "interface" is a `typing.Protocol` or an `ABC` whose methods are all abstract. A
project without any opens on Classes; that is correct, not a bug.

## When something is off

The tool is his own: `C:\Projects\code-map` (README lists the limits). A wrong or missing
type is a parser bug to fix there with a test, not something to patch by hand in the page.
