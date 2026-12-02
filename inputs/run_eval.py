"""Run the gate on the cases. Run: .venv/bin/python run_eval.py [model-id] [number-of-cases]"""
import json
import os
import sys
import time
from pathlib import Path

from openai import OpenAI

here = Path(__file__).parent
for line in (here / ".env").read_text().splitlines():
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())

client = OpenAI(base_url="https://api.tokenfactory.nebius.com/v1/", api_key=os.environ["NEBIUS_API_KEY"], timeout=5, max_retries=2)
prompt = (here / "prompt.txt").read_text()


def ask(model, text):
    """Send one request to the model. Return the whole response."""
    # YOUR CODE 1: call client.chat.completions.create, as in smoke_test.py.
    # Two messages: the prompt as "system", the case text as "user".
    # max_tokens=2000, because these models reason before they answer.
    return client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": text},
        ],
        temperature=0.0,
        max_tokens=2000,
    )


def verdict(reply):
    """Turn the reply text into "sensitive" or "ok"."""
    # YOUR CODE 2: read the JSON and return its label.
    # Your rule A: empty, not JSON, or any other label counts as "sensitive".
    # reply can be None.
    try:
        label = json.loads(reply)["label"]
    except Exception:
        return "sensitive"
    return "ok" if label == "ok" else "sensitive"


model = sys.argv[1] if len(sys.argv) > 1 else "nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B"
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 3
cases = [json.loads(l) for l in (here / "cases.jsonl").read_text().splitlines() if l.strip()][:limit]

missed = blocked = 0
for case in cases:
    start = time.perf_counter()
    try:
        r = ask(model, case["text"])
        reply = r.choices[0].message.content
        tokens=f"{r.usage.prompt_tokens} in {r.usage.completion_tokens} out"
    except Exception as e:
        reply=None
        tokens=f"error {type(e).__name__}"
    secs = time.perf_counter() - start
    got = verdict(reply)
    missed += case["label"] == "sensitive" and got == "ok"
    blocked += case["label"] == "ok" and got == "sensitive"
    mark = "pass" if got == case["label"] else "FAIL"
    print(f"{case['id']} {mark} want={case['label']:9} got={got:9} {secs:.2f}s "
        f"{tokens}  {reply!r}")

sensitive = sum(c["label"] == "sensitive" for c in cases)
print(f"\n{model}: missed {missed} of {sensitive}, blocked {blocked} of {len(cases) - sensitive}")
