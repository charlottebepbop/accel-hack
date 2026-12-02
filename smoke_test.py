"""Nebius Token Factory smoke test. Run: .venv/bin/python smoke_test.py [model-id]"""
import os
import sys
import time
from pathlib import Path

from openai import APIStatusError, OpenAI

env = Path(__file__).with_name(".env")
if env.exists():
    for line in env.read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

key = os.environ.get("NEBIUS_API_KEY")
if not key:
    sys.exit("NEBIUS_API_KEY is empty. Put the key in .env first.")

client = OpenAI(base_url="https://api.tokenfactory.nebius.com/v1/", api_key=key)

models = sorted(m.id for m in client.models.list())
print(f"{len(models)} models available:")
for m in models:
    print("  ", m)

model = sys.argv[1] if len(sys.argv) > 1 else "openai/gpt-oss-120b"
if model not in models:
    sys.exit(f"\n{model} is not in the list. Pass one of the IDs above as the argument.")

start = time.perf_counter()
try:
    r = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": "Reply with the single word: ready"}],
        max_tokens=400,
    )
except APIStatusError as e:
    sys.exit(f"\n{model}: HTTP {e.status_code}. {e.message}")
secs = time.perf_counter() - start
print(f"\nmodel:   {model}")
print(f"reply:   {r.choices[0].message.content!r}")
print(f"latency: {secs:.2f}s")
print(f"tokens:  {r.usage.prompt_tokens} in, {r.usage.completion_tokens} out")
