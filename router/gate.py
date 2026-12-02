"""The gate: is this request too sensitive to leave the EU?
Test: cd ~/Documents/accel-hack/router && ../.venv/bin/python gate.py"""
import json
import os
from pathlib import Path

from openai import OpenAI

root = Path(__file__).parent.parent  # ~/Documents/accel-hack, where .env and prompt.txt live
for line in (root / ".env").read_text().splitlines():
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())

MODEL = "openai/gpt-oss-120b"
client = OpenAI(base_url="https://api.tokenfactory.nebius.com/v1/", api_key=os.environ["NEBIUS_API_KEY"], timeout=5, max_retries=2)
prompt = (root / "prompt.txt").read_text()


def gate(text: str) -> dict:
    """Return {"label": "sensitive" | "ok", "prompt_tokens": int, "completion_tokens": int}.
    Fails closed: any error means "sensitive"."""
    try:
        r = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": text},
            ],
            temperature=0.0,
            max_tokens=2000,
        )

        # YOUR CODE 2: read the label. Same rule as verdict() in run_eval.py:
        # only a JSON reply with label "ok" counts as "ok". Anything else is "sensitive".
        # The reply text is r.choices[0].message.content (can be None).
        label = json.loads(r.choices[0].message.content)["label"]
        return {"label": "ok" if label == "ok" else "sensitive", "prompt_tokens": r.usage.prompt_tokens, "completion_tokens": r.usage.completion_tokens}
    except Exception:
        # Timeout, network, bad reply: keep the request in the EU.
        return {"label": "sensitive", "prompt_tokens": 0, "completion_tokens": 0}


if __name__ == "__main__":
    cases = [json.loads(l) for l in (root / "cases.jsonl").read_text().splitlines() if l.strip()]
    for c in [cases[0], cases[6], cases[19]]:  # c01 sensitive, c07 ok, c20 ok
        out = gate(c["text"])
        mark = "PASS" if out["label"] == c["label"] else "FAIL"
        print(mark, c["id"], "expected", c["label"], "got", out["label"], out["prompt_tokens"], "in", out["completion_tokens"], "out")
