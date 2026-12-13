"""End-to-end check: run the form, reject a wrong token, save two values, read the files back.

Run: python test_secret_form.py
"""

import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SCRIPT = Path(__file__).with_name("secret_form.py")


def post(url: str, data: dict) -> int:
    try:
        return urllib.request.urlopen(url, urllib.parse.urlencode(data).encode()).status
    except urllib.error.HTTPError as e:
        return e.code


proc = subprocess.Popen(
    [sys.executable, str(SCRIPT), "--title", "Test", "--no-browser", "--timeout", "20",
     "WIFI=WiFi password", "API_KEY=API key"],
    stdout=subprocess.PIPE, text=True,
)
url = proc.stdout.readline().split()[1]

assert post(url + "x", {"WIFI": "a", "API_KEY": "b"}) == 404, "wrong token must be rejected"
assert post(url, {"WIFI": "only one"}) == 400, "missing field must be rejected"
assert post(url, {"WIFI": 'p@ss "word" &=%', "API_KEY": "sk-123"}) == 200

out = proc.stdout.read()
assert proc.wait(10) == 0, out
assert "p@ss" not in out and "sk-123" not in out, "values must never be printed"
out_dir = Path(out.split()[1])
assert (out_dir / "WIFI").read_text(encoding="utf-8") == 'p@ss "word" &=%'
assert (out_dir / "API_KEY").read_text(encoding="utf-8") == "sk-123"
for f in out_dir.iterdir():
    f.unlink()
out_dir.rmdir()
print("ok")
