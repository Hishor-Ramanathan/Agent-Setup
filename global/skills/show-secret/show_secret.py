"""One-shot local page that shows secrets to the user; the values never enter the conversation.

Usage:
    <command that prints the secret> | python show_secret.py --title "WebDAV iPad" [--note "..."] [--phone] [--no-browser]

Reads the secret from stdin. KEY=VALUE lines (an env file) become one row each; any other
text is one value. Each row is hidden until the user taps Show, and has a Copy button.
Prints `PAGE <url>` (and `PHONE <https url>` with --phone), then only key names and lengths.
Exit 0 when the user taps Done, 2 when nobody did before --timeout.
"""

import argparse
import html
import re
import secrets
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

# The page frame, house theme and tailnet access are ask-secret's: one look, one way onto the phone.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "ask-secret"))
from secret_form import PAGE, THEME, PhoneAccess  # noqa: E402

ENV_LINE = re.compile(r"^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)=(.*)$")


class SecretPage:
    """The secrets to show, the page that shows them, and whether the user is done."""

    def __init__(self, title: str, note: str, values: dict[str, str]):
        self.title = title
        self.note = note
        self.values = values  # NAME -> secret
        self.token = secrets.token_urlsafe(16)  # only the opened tab knows the URL
        self.done = threading.Event()

    @staticmethod
    def parse(text: str) -> dict[str, str]:
        """An env file becomes one value per key; anything else is a single value."""
        lines = [line.strip() for line in text.splitlines()]
        lines = [line for line in lines if line and not line.startswith("#")]
        matches = [ENV_LINE.match(line) for line in lines]
        if lines and all(matches):
            return {m[1]: SecretPage._unquote(m[2]) for m in matches}
        return {"VALUE": text.strip("\r\n")}

    @staticmethod
    def _unquote(value: str) -> str:
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            return value[1:-1]
        return value

    def render(self) -> str:
        rows = "".join(
            f'<label>{html.escape(name)}<div class="row">'
            f'<input type="password" readonly value="{html.escape(value)}">'
            f'<button type="button" class="ghost" data-act="show">Show</button>'
            f'<button type="button" class="ghost" data-act="copy">Copy</button></div></label>'
            for name, value in self.values.items()
        )
        note = f"<p>{html.escape(self.note)}</p>" if self.note else ""
        return PAGE.format(title=html.escape(self.title), theme=THEME, body=f"""
            <style>{ROW_CSS}</style>
            <h1>{html.escape(self.title)}</h1>{note}{rows}
            <form method="post" action="/{self.token}/done"><button>Done, close this page</button></form>
            <script>{ROW_JS}</script>""")


class PageHandler(BaseHTTPRequestHandler):
    server: "PageServer"

    def do_GET(self):
        if self.path == f"/{self.server.page.token}":
            self._reply(200, self.server.page.render())
        else:
            self._reply(404, "Not found")

    def do_POST(self):
        if self.path != f"/{self.server.page.token}/done":
            self._reply(404, "Not found")
            return
        self.server.page.done.set()
        self._reply(200, PAGE.format(title="Closed", theme=THEME, body="<h1>Closed ✓</h1><p>The page is gone. You can close this tab.</p>"))

    def _reply(self, status: int, body: str):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass  # keep the console clean


class PageServer(HTTPServer):
    def __init__(self, page: SecretPage):
        super().__init__(("127.0.0.1", 0), PageHandler)  # loopback only, free port
        self.page = page

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.server_port}/{self.page.token}"


ROW_CSS = """
  .row { display: flex; gap: 6px; margin-top: 6px; }
  .row input { flex: 1; min-width: 0; margin: 0; padding: 10px; font: 15px var(--font-mono); color: var(--text);
               background: var(--surface-0); border: 1px solid var(--surface-1); border-radius: var(--radius); }
  .row .ghost { width: auto; padding: 0 12px; font-weight: 500; color: var(--text); background: var(--surface-0); box-shadow: none; }
  .row .ghost:hover { background: var(--surface-1); }
  .row .ghost.is-selected { background: var(--selected-bg); box-shadow: var(--selected-ring); color: var(--accent-text); }
  form { margin-top: 8px; }
"""

ROW_JS = """
  async function copy(input) {
    try { await navigator.clipboard.writeText(input.value); return; } catch {}
    const type = input.type; input.type = "text"; input.select(); document.execCommand("copy"); input.type = type;
  }
  document.querySelectorAll("[data-act]").forEach(button => button.addEventListener("click", async () => {
    const input = button.parentElement.querySelector("input");
    if (button.dataset.act === "show") {
      const shown = input.type === "password";
      input.type = shown ? "text" : "password";
      button.textContent = shown ? "Hide" : "Show";
    } else {
      await copy(input);
      button.textContent = "Copied"; button.classList.add("is-selected");
      setTimeout(() => { button.textContent = "Copy"; button.classList.remove("is-selected"); }, 1500);
    }
  }));
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--title", required=True)
    parser.add_argument("--note", default="", help="one line telling the user what the values are for")
    parser.add_argument("--timeout", type=int, default=600, help="seconds the page stays up (default 10 min)")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--phone", action="store_true", help="also reachable from the phone/iPad over Tailscale")
    args = parser.parse_args()

    if sys.stdin.isatty():
        sys.exit("pipe the secret in: <command> | python show_secret.py --title ...")
    values = SecretPage.parse(sys.stdin.buffer.read().decode("utf-8"))
    if not any(values.values()):
        sys.exit("stdin was empty: nothing to show")

    page = SecretPage(args.title, args.note, values)
    server = PageServer(page)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"PAGE {server.url}", flush=True)
    for name, value in values.items():
        print(f"  {name}: {len(value)} chars", flush=True)
    if not args.no_browser:
        webbrowser.open(server.url)

    if args.phone:
        with PhoneAccess(server.url) as phone_url:
            print(f"PHONE {phone_url}", flush=True)
            done = page.done.wait(args.timeout)
    else:
        done = page.done.wait(args.timeout)
    server.shutdown()
    print("DONE" if done else f"TIMEOUT after {args.timeout}s, page closed", flush=True)
    return 0 if done else 2


if __name__ == "__main__":
    sys.exit(main())
