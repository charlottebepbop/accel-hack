"""Image gate: Nemotron 3.5 Super VL on Nebius checks screenshots and photos with the same rules as the text gate."""
import json
import os
import re
from pathlib import Path

from openai import OpenAI

root = Path(__file__).parent.parent
for line in (root / ".env").read_text().splitlines():
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())

VL_MODEL = "nvidia/Nemotron-3.5-Super-VL"
# Vision calls take longer than the 5 s text gate, so the timeout is 20 s.
vl = OpenAI(base_url="https://api.tokenfactory.nebius.com/v1/", api_key=os.environ["NEBIUS_API_KEY"], timeout=20, max_retries=1)
prompt = (root / "prompt.txt").read_text()


def image_parts(msgs: list) -> list:
    """All image_url parts from user messages, in OpenAI format."""
    parts = []
    for m in msgs:
        if m.get("role") == "user" and isinstance(m.get("content"), list):
            parts += [p for p in m["content"] if isinstance(p, dict) and p.get("type") == "image_url"]
    return parts


def gate_image(parts: list) -> dict:
    """Same contract as gate(). Fails closed."""
    try:
        r = vl.chat.completions.create(
            model=VL_MODEL,
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": [{"type": "text", "text": "Classify the content of these images. They were attached to a staff request."}] + parts},
            ],
            temperature=0.0,
            max_tokens=2000,
        )
        # Nemotron sometimes wraps the JSON in a code fence, so take the first {...}.
        found = re.search(r"\{.*?\}", r.choices[0].message.content or "", re.S)
        label = json.loads(found.group(0))["label"]
        return {"label": "ok" if label == "ok" else "sensitive",
                "prompt_tokens": r.usage.prompt_tokens, "completion_tokens": r.usage.completion_tokens}
    except Exception:
        return {"label": "sensitive", "prompt_tokens": 0, "completion_tokens": 0}
