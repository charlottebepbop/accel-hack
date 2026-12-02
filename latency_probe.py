"""Watch request delay on two models, turn by turn. Written by Claude for the 30 Nov delay check.
Run: .venv/bin/python latency_probe.py [rounds] [seconds-between-rounds]
One line per call goes to latency_log.jsonl.
"""
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

from openai import OpenAI

here = Path(__file__).parent
for line in (here / ".env").read_text().splitlines():
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())

# max_retries=0: the SDK retries twice by default and hides the wait. Here a failed call must show.
client = OpenAI(base_url="https://api.tokenfactory.nebius.com/v1/", api_key=os.environ["NEBIUS_API_KEY"],
                max_retries=0, timeout=120)
prompt = (here / "prompt.txt").read_text()
MODELS = ["openai/gpt-oss-120b", "Qwen/Qwen3.8-27B"]
TEXT = "Summarise the agenda for Monday's support team meeting in three bullets."
KEEP = ("retry-after", "x-ratelimit-remaining", "x-ratelimit-dynamic-scale", "x-ratelimit-over", "x-request-id", "x-served-by")


def one_call(model):
    row = {"at": datetime.now().strftime("%H:%M:%S"), "model": model.split("/")[-1]}
    start = time.perf_counter()
    try:
        raw = client.chat.completions.with_raw_response.create(
            model=model,
            messages=[{"role": "system", "content": prompt}, {"role": "user", "content": TEXT}],
            temperature=0.0, max_tokens=2000, stream=True, stream_options={"include_usage": True},
        )
        row["headers_s"] = round(time.perf_counter() - start, 2)
        row["status"] = raw.status_code
        row["headers"] = {k: v for k, v in raw.headers.items() if k.lower().startswith(KEEP)}
        first = None
        for chunk in raw.parse():
            if first is None and chunk.choices:
                first = round(time.perf_counter() - start, 2)
            if chunk.usage:
                row["out_tokens"] = chunk.usage.completion_tokens
        row["first_token_s"] = first
    except Exception as e:
        row["error"] = f"{type(e).__name__}: {str(e)[:200]}"
        resp = getattr(e, "response", None)
        if resp is not None:
            row["status"] = resp.status_code
            row["headers"] = {k: v for k, v in resp.headers.items() if k.lower().startswith(KEEP)}
    row["total_s"] = round(time.perf_counter() - start, 2)
    return row


rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 1
pause = float(sys.argv[2]) if len(sys.argv) > 2 else 30
with open(here / "latency_log.jsonl", "a") as log:
    for i in range(rounds):
        for model in MODELS:
            row = one_call(model)
            log.write(json.dumps(row) + "\n")
            log.flush()
            print(row, flush=True)
        if i < rounds - 1:
            time.sleep(pause)
