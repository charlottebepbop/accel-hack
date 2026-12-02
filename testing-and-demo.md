# Testing and demo: two routers, one page

Written 2 Dec, 12:45. Freeze is 13:30.

Test on the test router. Leave the demo router for judges. The page (Lovable, "SafeRoute AI") talks to whichever router address is set under its gear icon. That setting is saved per browser.

| | Demo router | Test router |
|---|---|---|
| Port | 8000 | 8001 |
| Log file | `router/log.db` | `router/log-test.db` |
| Tunnel | opened 13:14 in Charlotte's terminal | none, see state below |
| Who uses it | judges, and you on stage | Charlotte and Alex while testing |
| How a browser gets there | default, nothing to set | gear, then Test |

**State at 13:16, 2 Dec.** The morning tunnel and the first test tunnel are both gone. Their addresses are dead.

- Demo router address: `https://catalogs-proposal-mechanism-tires.trycloudflare.com` (new tunnel, opened 13:14, checked: answers with the demo log). It is the page's default (`src/config.ts`, read at Lovable commit `b362016`).
- Test router: no tunnel. The page's Test button points at `http://localhost:8001`, so it works on Charlotte's laptop only. The browser may ask to allow local network access.
- For Alex: open a second tunnel for port 8001 in its own terminal tab and paste its address into the gear's Router URL field. The Router URL field shows only after the password is entered.
- Each tunnel needs its own terminal tab. Starting one in a tab that already runs a tunnel stops the first one.
- Both routers run from Claude session obsidian-60 since 13:09. They may stop if that session closes.
- Image requests have a cost since 13:09 (Nemotron VL: in $0.30, out $0.90 per million tokens).

## Setup, once (about 10 min)

All commands run from `~/Documents/accel-hack/router`.

1. In `app.py`, change the line `DB = HERE / "log.db"` to:
   `DB = Path(os.environ.get("LOG_DB", HERE / "log.db"))`
   The demo router keeps running on the old code. It needs no restart for this.
2. Start the test router:
   `LOG_DB=log-test.db ../.venv/bin/uvicorn app:app --port 8001`
3. Start its tunnel and copy the `https://....trycloudflare.com` address it prints:
   `cloudflared tunnel --no-autoupdate --url http://localhost:8001`
4. Check it is separate. `curl -s <test address>/log.json` must show `"requests": 0`. Send one request to it. The count on `http://localhost:8000/log.json` must not change.
5. Write the test address at the top of this file and send it to Alex.

## Testing (Charlotte and Alex)

1. Open the page. Click the gear. Click **Test**. Type the test password and click **Unlock**. The password is in `~/.saferoute-test-password` on Charlotte's laptop, not in this repo. It unlocks the gear for that browser tab. A new tab starts on Demo and asks again.
2. A yellow "Test log" badge shows beside the name. Rows land in `log-test.db` only.
3. Test as much as you like.
4. Before you demo from this browser: gear, then **Demo**. The badge goes away and the log shows the demo rows.

The choice is saved per browser. No badge means the demo router.

The switch is in Lovable commit `c86ade0`. The published page gets it only after a new publish. If the test tunnel restarts, its address changes: update `TEST_ROUTER_URL` in `src/config.ts`, or paste the new address in the gear.

The test router uses the same API keys as the demo router. Every test request costs real credit.

## Fresh demo log for judges (about 3 min)

Do this at the freeze, and again after the rehearsal and the backup video. Both write rows.

1. Nobody sends requests to the demo router while you do this.
2. Keep the old log: `cp log.db log-before-demo.db`
3. Empty it: `sqlite3 log.db "delete from requests"`
4. Fill it with demo data: `../.venv/bin/python demo.py 3`
   That sends 9 requests through port 8000: 3 sensitive texts, 3 harmless texts, 3 sensitive images. It prints a fail count. It must be 0.
5. Keep the result: `cp log.db log-seed.db`
6. Check: `curl -s http://localhost:8000/log.json` shows `"requests": 9`. Reload the page with the default address. It shows 9 rows.

Later resets: `cp log-seed.db log.db`, with nobody sending. Then reload the page.

Judges see the 9 rows and add their own on top.

## Do not

- Do not stop or restart the tunnel on port 8000, and do not close its terminal tab. A quick tunnel gets a new address on restart, and the page's default address then points nowhere. This happened once at 13:09.
- Do not move or delete `log.db` while the demo router runs. The table is created only at start.
- Do not test on the demo router after the reset.

## Limits

- Judges share one log. Two judges at once see each other's rows: time, route, model, cost. Never the text.
- No log per visitor. That is a new feature, not for today.
- Judges on their own devices need the page published on Lovable. That is Charlotte's click. Anyone with the link can then spend the API credit. There is no cap.
- The laptop must stay awake and online. Both routers and both tunnels run on it.
