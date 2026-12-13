---
name: show-me
description: Show the owner a mockup, prototype or app change directly in his own Chrome, where he is already logged in, and check it with a screenshot. Use when he says "zeig mir", "show me", "wie sieht das aus", or when you finished a UI change, mockup or HTML page he should look at or use.
---

# Show me

He wants to see the result in the browser and use it right away, without logging in. His own
Chrome is already logged in (Google, Vercel, GitHub, and every app where he logged in once), so
work in it through claude-in-chrome. Don't use a separate Playwright browser: it has no logins.

1. Load the claude-in-chrome tools in one ToolSearch call (`tabs_context_mcp`, `tabs_create_mcp`,
   `navigate`, `computer`, `read_page`). Call `tabs_context_mcp` first.
2. **New tab** with `tabs_create_mcp`. Never reuse or close his tabs.
3. **Open the URL:**
   - a local app: is the dev server running? If not, start it the way the project's `CLAUDE.md` says
     (Thamarai: `npm --prefix main run dev` in `C:\Projects\Thamarai`, port 3000)
   - a preview: the Vercel or Tailscale URL
   - a mockup file: `file:///C:/...` with forward slashes
4. **Login screen?** He is usually logged in already. If not:
   - a demo or test account the project documents: fill it in with `form_input`, never write the value into the chat
   - his real account: stop and tell him "bitte einmal in diesem Tab einloggen". The cookie stays, next time it's open
   - never ask for a password in chat; never type one he didn't give you through `ask-secret`
5. **Screenshot** with `computer` (action screenshot) and look at it: does it render, does it show
   what was asked? Fix what's broken before you show it.
6. **Leave the tab open** and tell him in one line which tab and what he sees there. Several variants:
   one tab each, and say which is which.

Limits:
- A session on the server `one` reaches his laptop Chrome only if claude-in-chrome is connected there.
  If not, give him the URL that works from the laptop (Tailscale), without a screenshot.
- No browser dialogs (alerts block the extension). If the extension doesn't answer after 2 tries,
  say so and stop.
