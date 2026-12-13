"""One-shot local form that collects secrets from the user in the browser.

Usage:
    python secret_form.py --title "Haus45 WiFi" [--note "..."] [--no-browser] [--phone] NAME="Label" [NAME="Label" ...]

Prints `FORM <url>`, opens it in the browser, and exits once the user saves, printing
`SAVED <dir>`. `--phone` also prints `PHONE <https url>`: the form proxied over Tailscale
Serve (tailnet only), removed again on exit. Each value is written to `<dir>/<NAME>` (no trailing newline) and is never
printed. Consume it by redirection, e.g. `ssh hishor@one 'sudo tee /root/x >/dev/null' < <dir>/NAME`.
Exit code 2 = nobody saved before --timeout.
"""

import argparse
import html
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import threading
import urllib.parse
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

FIELD_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


class SecretForm:
    """What the form asks for, how it looks, and where the answers go."""

    def __init__(self, title: str, note: str, fields: dict[str, str]):
        self.title = title
        self.note = note
        self.fields = fields  # NAME -> label
        self.token = secrets.token_urlsafe(16)  # only the opened tab knows the URL
        self.out_dir = Path(tempfile.mkdtemp(prefix="secret-form-"))
        self.saved = threading.Event()

    def render(self, error: str = "") -> str:
        inputs = "".join(
            f'<label>{html.escape(label)}<small>{name}</small>'
            f'<input type="password" name="{name}" autocomplete="off" required></label>'
            for name, label in self.fields.items()
        )
        note = f"<p>{html.escape(self.note)}</p>" if self.note else ""
        error = f'<p class="error">{html.escape(error)}</p>' if error else ""
        return PAGE.format(title=html.escape(self.title), theme=THEME, body=f"""
            <h1>{html.escape(self.title)}</h1>{note}{error}
            <form method="post">{inputs}
              <label class="show"><input type="checkbox" id="show"> Show what I type</label>
              <button>Save</button>
            </form>""")

    def save(self, posted: dict[str, list[str]]) -> str:
        """Write each field to its own file. Returns an error message, or '' on success."""
        values = {name: posted.get(name, [""])[0] for name in self.fields}
        missing = [self.fields[name] for name, value in values.items() if not value]
        if missing:
            return "Please fill in: " + ", ".join(missing)
        for name, value in values.items():
            (self.out_dir / name).write_text(value, encoding="utf-8", newline="")
        self.saved.set()
        return ""


class FormHandler(BaseHTTPRequestHandler):
    server: "FormServer"

    def do_GET(self):
        if self._authorised():
            self._reply(200, self.server.form.render())

    def do_POST(self):
        if not self._authorised():
            return
        length = int(self.headers.get("Content-Length", 0))
        posted = urllib.parse.parse_qs(self.rfile.read(length).decode("utf-8"), keep_blank_values=True)
        error = self.server.form.save(posted)
        if error:
            self._reply(400, self.server.form.render(error))
        else:
            self._reply(200, PAGE.format(title="Saved", theme=THEME, body="<h1>Saved ✓</h1><p>You can close this tab.</p>"))

    def _authorised(self) -> bool:
        if self.path == f"/{self.server.form.token}":
            return True
        self._reply(404, "Not found")
        return False

    def _reply(self, status: int, body: str):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass  # keep the console clean; request bodies are never logged anyway


class FormServer(HTTPServer):
    def __init__(self, form: SecretForm):
        super().__init__(("127.0.0.1", 0), FormHandler)  # loopback only, free port
        self.form = form

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server_port}/{self.form.token}"


class PhoneAccess:
    """Publishes the loopback form to the tailnet via `tailscale serve` for as long as the `with` block runs."""

    # Server `one` already serves WebDAV on 8443 and needs sudo for tailscale, so both are overridable:
    # SECRET_FORM_PORT=8444 SECRET_FORM_TAILSCALE="sudo -n tailscale"
    PORT = int(os.environ.get("SECRET_FORM_PORT", "8443"))
    TAILSCALE = os.environ.get("SECRET_FORM_TAILSCALE", "tailscale").split()

    def __init__(self, local_url: str):
        self.local_url = local_url

    def __enter__(self) -> str:
        status = json.loads(subprocess.run([*self.TAILSCALE, "status", "--json"], capture_output=True, check=True, text=True).stdout)
        host = status["Self"]["DNSName"].rstrip(".")
        origin, _, token = self.local_url.rpartition("/")
        subprocess.run([*self.TAILSCALE, "serve", "--bg", f"--https={self.PORT}", origin], capture_output=True, check=True)
        return f"https://{host}:{self.PORT}/{token}"

    def __exit__(self, *exc):
        subprocess.run([*self.TAILSCALE, "serve", f"--https={self.PORT}", "off"], capture_output=True)


# Colors come from the hishor-theme skill next door, so the form always matches the house theme.
THEME_CSS = Path(__file__).resolve().parent.parent / "hishor-theme" / "theme.css"
THEME = THEME_CSS.read_text(encoding="utf-8") if THEME_CSS.exists() else ""

PAGE = """<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>
<style>{theme}</style>
<style>
  body {{ min-height: 100vh; display: grid; place-items: center; background: var(--bg-crust); }}
  main {{ width: min(420px, calc(100% - 32px)); background: var(--bg-base); border: 1px solid var(--surface-0); border-radius: var(--radius); padding: 24px; }}
  h1 {{ font-size: 20px; margin: 0 0 8px; }}
  p {{ color: var(--text-muted); margin: 0 0 16px; }}
  .error {{ color: var(--danger); }}
  label {{ display: block; margin-bottom: 16px; font-weight: 600; }}
  small {{ float: right; font: 12px var(--font-mono); color: var(--text-muted); }}
  input[type=password], input[type=text] {{ display: block; box-sizing: border-box; width: 100%; margin-top: 6px; padding: 10px; font: 16px var(--font-mono); color: var(--text); background: var(--surface-0); border: 1px solid var(--surface-1); border-radius: var(--radius); }}
  input:focus {{ outline: 2px solid var(--accent); border-color: transparent; }}
  .show {{ font-weight: 400; color: var(--text-muted); }}
  button {{ width: 100%; padding: 12px; font: 600 16px var(--font); color: var(--accent-text); background: var(--primary-bg); box-shadow: var(--primary-ring); border: 0; border-radius: var(--radius); cursor: pointer; }}
  button:hover {{ background: var(--primary-bg-hover); }}
</style></head><body><main>{body}</main>
<script>
  document.getElementById("show")?.addEventListener("change", e =>
    document.querySelectorAll("input[name]").forEach(i => i.type = e.target.checked ? "text" : "password"));
</script></body></html>"""


def parse_fields(specs: list[str]) -> dict[str, str]:
    fields = {}
    for spec in specs:
        name, _, label = spec.partition("=")
        if not FIELD_NAME.match(name):
            sys.exit(f"bad field name {name!r}: use letters, digits, underscore")
        fields[name] = label or name
    return fields


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--title", required=True)
    parser.add_argument("--note", default="", help="one line telling the user where the values go")
    parser.add_argument("--timeout", type=int, default=900, help="seconds to wait (default 15 min)")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--phone", action="store_true", help="also reachable from the phone over Tailscale")
    parser.add_argument("fields", nargs="+", metavar='NAME="Label"')
    args = parser.parse_args()

    form = SecretForm(args.title, args.note, parse_fields(args.fields))
    server = FormServer(form)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"FORM {server.url}", flush=True)
    if not args.no_browser:
        webbrowser.open(server.url)

    if args.phone:
        with PhoneAccess(server.url) as phone_url:
            print(f"PHONE {phone_url}", flush=True)
            saved = form.saved.wait(args.timeout)
    else:
        saved = form.saved.wait(args.timeout)
    server.shutdown()
    if not saved:
        print(f"TIMEOUT after {args.timeout}s, nothing saved", flush=True)
        return 2
    print(f"SAVED {form.out_dir.as_posix()}", flush=True)
    for name in form.fields:
        print(f"  {name}: {len((form.out_dir / name).read_text(encoding='utf-8'))} chars", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
