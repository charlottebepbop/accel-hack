import json, os, re, time
from pathlib import Path

def load_env(start=None):
    """Walk up from cwd for .env. Do NOT use `source .env` — the key values break shell parsing."""
    start = (start or Path.cwd()).resolve()
    for folder in [start, *start.parents]:
        f = folder / ".env"
        if f.exists():
            for line in f.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            return f
    raise SystemExit(".env not found")

load_env()

from openai import OpenAI
import anthropic

NEBIUS = OpenAI(base_url="https://api.tokenfactory.nebius.com/v1/",
                api_key=os.environ["NEBIUS_API_KEY"], max_retries=0, timeout=90)
CLAUDE = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"], max_retries=0, timeout=90)

def call(model, system, user, max_tokens=4000, retries=2):
    """One logical call. Retries explicitly so each attempt is timed separately.
    Returns dict(text, in_tokens, out_tokens, latency_s, attempts)."""
    last_err = None
    for i in range(retries + 1):
        t0 = time.perf_counter()
        try:
            if model.startswith("claude"):
                # NOTE: the installed anthropic SDK (2.16.0) exposes no `temperature`
                # parameter on messages.create (thinking-first API), so it is omitted
                # here. Nebius models below keep temperature=0. This SDK-forced asymmetry
                # is recorded in report.md under Limits.
                r = CLAUDE.messages.create(model=model, max_tokens=max_tokens,
                                           system=system, messages=[{"role": "user", "content": user}])
                text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
                return dict(text=text, in_tokens=r.usage.input_tokens, out_tokens=r.usage.output_tokens,
                            latency_s=round(time.perf_counter() - t0, 2), attempts=i + 1)
            r = NEBIUS.chat.completions.create(model=model, temperature=0, max_tokens=max_tokens,
                                               messages=[{"role": "system", "content": system},
                                                         {"role": "user", "content": user}])
            return dict(text=r.choices[0].message.content, in_tokens=r.usage.prompt_tokens,
                        out_tokens=r.usage.completion_tokens,
                        latency_s=round(time.perf_counter() - t0, 2), attempts=i + 1)
        except Exception as e:
            last_err = e
            if i < retries:
                time.sleep(min(2 ** i, 8))
    raise RuntimeError(f"{model} failed after {retries + 1} attempts: {last_err}")

def parse_json(text):
    """Parse a JSON object out of a reply that may be fenced or padded with prose."""
    if not text:
        return None
    s = re.sub(r"^`{3}[a-zA-Z]*\s*", "", text.strip())
    s = re.sub(r"\s*`{3}$", "", s).strip()
    try:
        return json.loads(s)
    except Exception:
        m = re.search(r"\{.*\}", s, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:
                return None
    return None

SCRUB = re.compile(r"(as an ai\b|i'?m claude\b|i am claude\b|anthropic|openai|gpt-oss|as claude\b)", re.I)

def scrub(t):
    """Remove self-identification so the judge cannot tell who wrote an answer."""
    return SCRUB.sub("the assistant", t or "")

def jsonl_write(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))

def jsonl_read(path):
    return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
