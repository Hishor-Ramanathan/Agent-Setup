"""Move a secret from one place to another without anyone seeing it.

    python pass_secret.py SOURCE DEST

A place is `[host:]path[#KEY]`:
    C:/Projects/Thamarai/main/.env.local#SMTP_PASSWORD   one key of a local env file
    hishor@one:~/projects/Thamarai/.env.local#MAIL_FROM  one key of a remote env file
    hishor@one:~/.config/thamarai/key.json               a whole remote file

With #KEY the value is that key's; without, the whole file. On the way out
#KEY replaces the key's line or appends one, and a whole file is written with
mode 600. The value only ever travels through memory and ssh stdin; the one
line printed is the byte count.
"""

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

# Runs on the destination host. The script travels as an argument (it is not
# secret); the value arrives on stdin.
WRITE_REMOTE = r"""
import os, sys
path, key = os.path.expanduser(sys.argv[1]), sys.argv[2]
value = sys.stdin.buffer.read()
os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
if key:
    old = open(path, "rb").read().decode() if os.path.exists(path) else ""
    line = f"{key}={value.decode()}"
    lines = [l for l in old.splitlines()]
    hit = [i for i, l in enumerate(lines) if l.startswith(key + "=")]
    if hit:
        lines[hit[0]] = line
    else:
        lines.append(line)
    value = ("\n".join(lines) + "\n").encode()
fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_BINARY", 0), 0o600)
os.write(fd, value)
os.close(fd)
"""


@dataclass(frozen=True)
class Place:
    host: str | None
    path: str
    key: str

    @classmethod
    def parse(cls, text: str) -> "Place":
        where, _, key = text.partition("#")
        host, sep, path = where.partition(":")
        # "C:/..." is a Windows drive, not a host called C.
        if not sep or len(host) == 1:
            return cls(None, where, key)
        return cls(host, path, key)

    def read(self) -> bytes:
        if self.host:
            data = subprocess.run(["ssh", self.host, f"cat {self.path}"], capture_output=True, check=True).stdout
        else:
            data = Path(os.path.expanduser(self.path)).read_bytes()
        return env_value(data, self.key) if self.key else data

    def write(self, value: bytes) -> None:
        command = ["python3", "-c", WRITE_REMOTE, self.path, self.key]
        if self.host:
            # ssh joins its arguments into one remote shell line, so quote them.
            remote = " ".join(shell_quote(part) for part in command)
            subprocess.run(["ssh", self.host, remote], input=value, capture_output=True, check=True)
        else:
            subprocess.run([sys.executable, *command[1:]], input=value, capture_output=True, check=True)


def env_value(data: bytes, key: str) -> bytes:
    for line in data.decode().splitlines():
        if line.startswith(key + "="):
            return line[len(key) + 1 :].encode()
    raise SystemExit(f"{key} not found in the source file")


def shell_quote(part: str) -> str:
    return "'" + part.replace("'", "'\\''") + "'"


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    source, dest = Place.parse(sys.argv[1]), Place.parse(sys.argv[2])
    value = source.read()
    if not value.strip():
        raise SystemExit("source is empty, nothing passed")
    dest.write(value)
    print(f"PASSED {len(value)} bytes -> {sys.argv[2]}")


if __name__ == "__main__":
    main()
