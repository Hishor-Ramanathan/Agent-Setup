"""End-to-end check: pipe an env file in, reject a wrong token, find the values on the page
(and only there, never on stdout), close it with Done.

Run: python test_show_secret.py
"""

import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

SCRIPT = Path(__file__).with_name("show_secret.py")
ENV = '# webdav\nexport RCLONE_USER=hishor\nRCLONE_PASS="p@ss <word> &"\n\n'


def fetch(url: str, post: bool = False) -> tuple[int, str]:
    try:
        with urllib.request.urlopen(url, b"" if post else None) as response:
            return response.status, response.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, ""


proc = subprocess.Popen(
    [sys.executable, str(SCRIPT), "--title", "Test", "--no-browser", "--timeout", "20"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True,
)
proc.stdin.write(ENV)
proc.stdin.close()
url = proc.stdout.readline().split()[1]

assert fetch(url + "x")[0] == 404, "wrong token must be rejected"
status, body = fetch(url)
assert status == 200
assert 'value="hishor"' in body, "env key becomes its own row"
assert 'value="p@ss &lt;word&gt; &amp;"' in body, "quotes stripped, value HTML-escaped"
assert "webdav" not in body, "comments are not values"
assert fetch(url + "/done", post=True)[0] == 200

out = proc.stdout.read()
assert proc.wait(10) == 0, out
assert "p@ss" not in out and "hishor" not in out, "values must never be printed"
assert "RCLONE_PASS: 13 chars" in out and "DONE" in out, out
print("ok")
