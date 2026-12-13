"""Keep ~/.claude in step with this repo's global/ folder, on every machine.

    python sync.py --install   # once per machine: link everything + add the SessionStart hook
    python sync.py             # what the hook runs: git pull, link anything new

~/.claude/CLAUDE.md, reference/, output-styles/ and each skills/<name> become symlinks
into this clone, so an edit on any machine is a normal git change here: commit, push,
and the next session elsewhere pulls it.

Nothing local is ever overwritten. A real file or folder that differs from the repo stays
and is reported ("kept local"); an identical one is moved to ~/.claude/backups/agent-setup/
before the link replaces it.
"""

import filecmp
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
GLOBAL = REPO / "global"
CLAUDE_HOME = Path.home() / ".claude"
BACKUPS = CLAUDE_HOME / "backups" / "agent-setup"
SETTINGS = CLAUDE_HOME / "settings.json"
PULL_TIMEOUT_SECONDS = 10


class GlobalConfigLinker:
    """Links each synced item in global/ to its place in ~/.claude."""

    def __init__(self) -> None:
        self.kept_local: list[str] = []

    def link_all(self) -> None:
        for source in self._synced_items():
            self._link(source, CLAUDE_HOME / source.relative_to(GLOBAL))

    @staticmethod
    def _synced_items() -> list[Path]:
        skills = [d for d in (GLOBAL / "skills").iterdir() if d.is_dir()]
        return [GLOBAL / "CLAUDE.md", GLOBAL / "reference", GLOBAL / "output-styles", *skills]

    def _link(self, source: Path, target: Path) -> None:
        if target.is_symlink():
            if target.resolve() == source.resolve():
                return
            target.unlink()  # a link to somewhere else: repoint it, no content is lost
        elif target.exists():
            if not _same_content(source, target):
                self.kept_local.append(str(target.relative_to(CLAUDE_HOME)))
                return
            self._move_to_backups(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            target.symlink_to(source, target_is_directory=source.is_dir())
        except OSError as error:
            sys.exit(f"Cannot create symlinks ({error}). On Windows: turn on Developer Mode.")

    @staticmethod
    def _move_to_backups(target: Path) -> None:
        backup = BACKUPS / target.relative_to(CLAUDE_HOME)
        if backup.exists():
            shutil.rmtree(backup) if backup.is_dir() else backup.unlink()
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(target), str(backup))


def _same_content(source: Path, target: Path) -> bool:
    if source.is_file():
        return target.is_file() and _normalised(source) == _normalised(target)
    comparison = filecmp.dircmp(source, target, ignore=["__pycache__", ".pytest_cache"])
    return _same_tree(comparison)


def _same_tree(comparison: filecmp.dircmp) -> bool:
    if comparison.left_only or comparison.right_only or comparison.funny_files:
        return False
    files_match = all(
        _normalised(Path(comparison.left, name)) == _normalised(Path(comparison.right, name))
        for name in comparison.common_files
    )
    return files_match and all(_same_tree(sub) for sub in comparison.subdirs.values())


def _normalised(file: Path) -> bytes:
    """File bytes with Windows line endings folded, so CRLF vs LF is not a difference."""
    return file.read_bytes().replace(b"\r\n", b"\n")


def pull() -> None:
    """Fast-forward only, silent when offline: a session must start without network."""
    try:
        subprocess.run(
            ["git", "-C", str(REPO), "pull", "--ff-only", "--quiet"],
            timeout=PULL_TIMEOUT_SECONDS, capture_output=True, check=False,
        )
    except subprocess.TimeoutExpired:
        pass


def install_hook() -> None:
    """Add this script as a SessionStart hook in ~/.claude/settings.json, once."""
    settings = json.loads(SETTINGS.read_text(encoding="utf-8")) if SETTINGS.exists() else {}
    command = f'"{Path(sys.executable).as_posix()}" "{Path(__file__).resolve().as_posix()}"'
    session_start = settings.setdefault("hooks", {}).setdefault("SessionStart", [])
    if any("sync.py" in hook.get("command", "") for entry in session_start for hook in entry["hooks"]):
        return
    if SETTINGS.exists():
        BACKUPS.mkdir(parents=True, exist_ok=True)
        shutil.copy2(SETTINGS, BACKUPS / "settings.json")
    session_start.append({
        "matcher": "startup",
        "hooks": [{"type": "command", "command": command, "timeout": 20}],
    })
    SETTINGS.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    installing = "--install" in sys.argv
    if installing:
        install_hook()
    else:
        pull()
    linker = GlobalConfigLinker()
    linker.link_all()
    if linker.kept_local and installing:
        print("kept local (differs from agent-setup, not linked): " + ", ".join(linker.kept_local))


if __name__ == "__main__":
    main()
