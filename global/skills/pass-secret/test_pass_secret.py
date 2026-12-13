"""python test_pass_secret.py: local round trip, no ssh."""

import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT = Path(__file__).with_name("pass_secret.py")


def run(source: str, dest: str) -> str:
    return subprocess.run([sys.executable, str(SCRIPT), source, dest], capture_output=True, text=True, check=True).stdout


with tempfile.TemporaryDirectory() as tmp:
    src = Path(tmp, "src.env")
    src.write_text("A=1\nTOKEN=s3cr=t\n")
    dst = Path(tmp, "sub", "dst.env")

    out = run(f"{src}#TOKEN", f"{dst}#TOKEN")
    assert "s3cr" not in out, out
    assert dst.read_text() == "TOKEN=s3cr=t\n"

    dst.write_text("X=9\nTOKEN=old\n")
    run(f"{src}#TOKEN", f"{dst}#TOKEN")
    assert dst.read_text() == "X=9\nTOKEN=s3cr=t\n", dst.read_text()

    whole = Path(tmp, "copy.json")
    run(str(src), str(whole))
    assert whole.read_text() == src.read_text()

print("ok")
