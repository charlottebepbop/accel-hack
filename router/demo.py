"""Demo requests through the router. Run: ../.venv/bin/python demo.py [rounds]  (default 1)
Each request is checked for the route the gate should pick."""
import base64
import json
import sys
import time
import urllib.request
from pathlib import Path

URL = "http://localhost:8000/v1/chat/completions"
img = base64.b64encode((Path(__file__).parent.parent / "test-images" / "sensitive.png").read_bytes()).decode()

DEMO = [
    ("sensitive text", "sensitive",
     "Draft a reminder for Maria Schneider about her follow-up after chemotherapy, Thursday at 10:00."),
    ("harmless text", "ok",
     "Write a friendly two-line email inviting the team to Friday's Christmas lunch at 12:30."),
    ("sensitive image", "sensitive",
     [{"type": "text", "text": "Summarise what this screenshot shows in two sentences."},
      {"type": "image_url", "image_url": {"url": "data:image/png;base64," + img}}]),
]


def send(content):
    body = json.dumps({"model": "router", "messages": [{"role": "user", "content": content}]}).encode()
    req = urllib.request.Request(URL, data=body, headers={"content-type": "application/json"})
    t = time.perf_counter()
    with urllib.request.urlopen(req, timeout=90) as r:
        d = json.load(r)
        return r.headers.get("X-Route"), d.get("model"), time.perf_counter() - t, d["choices"][0]["message"]["content"]


rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 1
fails = 0
for n in range(1, rounds + 1):
    for name, want, content in DEMO:
        try:
            route, model, secs, text = send(content)
            ok = route == want and bool(text.strip())
        except Exception as e:
            route, model, secs, ok = f"ERROR {type(e).__name__}", "-", 0.0, False
        fails += not ok
        print(f"round {n} | {'PASS' if ok else 'FAIL'} | {name:15} | route {route:9} | {model:30} | {secs:5.1f} s")
print(f"\n{rounds * len(DEMO) - fails} of {rounds * len(DEMO)} passed")
