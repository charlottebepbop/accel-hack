"""OpenAI-compatible router. Sensitive requests go to gpt-oss on Nebius (EU), the rest to Claude."""
import html
import json
import os
import sqlite3
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import anthropic
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from openai import OpenAI

# USD per million tokens.
NEBIUS_IN, NEBIUS_OUT = 0.15, 0.60
CLAUDE_IN = 2.00
CLAUDE_OUT = 10.00
# shortcut: Nemotron VL price not looked up, image rows log cost as null. Fill from the Nebius price page.
VL_IN = VL_OUT = None

NEBIUS_MODEL = "openai/gpt-oss-120b"
CLAUDE_MODEL = "claude-sonnet-5-5"
HERE = Path(__file__).parent
DB = HERE / "log.db"
BERLIN = ZoneInfo("Europe/Berlin")

env_file = HERE.parent / ".env"
if env_file.exists():
    for line in env_file.read_text().splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

if os.environ.get("GATE") == "fake":
    from fake_gate import gate
else:
    from gate import gate
from gate_image import VL_MODEL, gate_image, image_parts

nebius = OpenAI(base_url="https://api.tokenfactory.nebius.com/v1/",
                api_key=os.environ["NEBIUS_API_KEY"], timeout=60)
# A missing key must not stop the sensitive path, so Claude calls fail per request instead.
claude = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY") or "missing", timeout=60)

COLUMNS = ["id", "ts", "category", "answer_model", "gate_ms", "total_ms",
           "gate_prompt_tokens", "gate_completion_tokens", "answer_prompt_tokens",
           "answer_completion_tokens", "cost_usd", "error", "image_checked"]


def db():
    return sqlite3.connect(DB)


with db() as c:
    c.execute("""create table if not exists requests (
        id text primary key, ts text, category text, answer_model text,
        gate_ms integer, total_ms integer, gate_prompt_tokens integer,
        gate_completion_tokens integer, answer_prompt_tokens integer,
        answer_completion_tokens integer, cost_usd real, error text)""")
    if "image_checked" not in [r[1] for r in c.execute("pragma table_info(requests)")]:
        c.execute("alter table requests add column image_checked integer default 0")


def write_log(row: dict):
    with db() as c:
        c.execute(f"insert into requests ({','.join(COLUMNS)}) values ({','.join('?' * len(COLUMNS))})",
                  [row.get(k) for k in COLUMNS])


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(p.get("text", "") for p in content if isinstance(p, dict) and p.get("type") == "text")
    return ""


def ms(t0: float) -> int:
    return int((time.perf_counter() - t0) * 1000)


def ask_nebius(msgs: list, body: dict, model: str = NEBIUS_MODEL):
    r = nebius.chat.completions.create(model=model, messages=msgs)
    return r.choices[0].message.content or "", r.usage.prompt_tokens, r.usage.completion_tokens


def claude_images(content) -> list:
    """OpenAI image_url parts to Anthropic image blocks."""
    out = []
    for p in content if isinstance(content, list) else []:
        if not (isinstance(p, dict) and p.get("type") == "image_url"):
            continue
        url = (p.get("image_url") or {}).get("url", "")
        if url.startswith("data:"):
            head, data = url.split(",", 1)
            out.append({"type": "image", "source": {"type": "base64", "media_type": head[5:].split(";")[0], "data": data}})
        else:
            out.append({"type": "image", "source": {"type": "url", "url": url}})
    return out


def ask_claude(msgs: list, body: dict):
    system = "\n\n".join(text_of(m.get("content")) for m in msgs if m.get("role") in ("system", "developer"))
    turns = []
    for m in msgs:
        role = m.get("role")
        if role not in ("user", "assistant"):
            continue
        blocks = [{"type": "text", "text": text_of(m.get("content")) or "."}] + claude_images(m.get("content"))
        # Anthropic needs alternating roles, so merge back-to-back turns of one role.
        if turns and turns[-1]["role"] == role:
            turns[-1]["content"] += blocks
        else:
            turns.append({"role": role, "content": blocks})
    kwargs = {"system": system} if system else {}
    max_tokens = body.get("max_tokens") or body.get("max_completion_tokens") or 4096
    r = claude.messages.create(model=CLAUDE_MODEL, max_tokens=max_tokens, messages=turns, **kwargs)
    text = "".join(b.text for b in r.content if b.type == "text")
    return text, r.usage.input_tokens, r.usage.output_tokens


def cost(category: str, gate_in: int, gate_out: int, ans_in: int, ans_out: int):
    if category == "ok" and (CLAUDE_IN is None or CLAUDE_OUT is None):
        return None
    # shortcut: gate tokens priced at Nebius rates, assumes gate.py calls gpt-oss on Nebius.
    total = (gate_in * NEBIUS_IN + gate_out * NEBIUS_OUT) / 1e6
    if category == "sensitive":
        return total + (ans_in * NEBIUS_IN + ans_out * NEBIUS_OUT) / 1e6
    return total + (ans_in * CLAUDE_IN + ans_out * CLAUDE_OUT) / 1e6


def short_error(e: Exception) -> str:
    # Type and status only: provider messages can echo the prompt.
    status = getattr(e, "status_code", None)
    return type(e).__name__ + (f" {status}" if status else "")


app = FastAPI()
# The Lovable demo screen calls this from another domain. Browsers hide X-Route unless it is exposed.
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"],
                   expose_headers=["X-Route"])


@app.get("/v1/models")
def models():
    return {"object": "list", "data": [{"id": "router", "object": "model", "created": 0, "owned_by": "router"}]}


@app.post("/v1/chat/completions")
def chat(body: dict):
    t0 = time.perf_counter()
    msgs = body.get("messages") or []
    gate_text = "\n".join(text_of(m.get("content")) for m in msgs if m.get("role") == "user")
    try:
        g = gate(gate_text)
    except Exception:
        g = {"label": "sensitive", "prompt_tokens": 0, "completion_tokens": 0}
    label = "ok" if g.get("label") == "ok" else "sensitive"
    imgs = image_parts(msgs)
    if imgs:
        gi = gate_image(imgs)
        if gi["label"] != "ok":
            label = "sensitive"
        g = {"prompt_tokens": g.get("prompt_tokens", 0) + gi["prompt_tokens"],
             "completion_tokens": g.get("completion_tokens", 0) + gi["completion_tokens"]}
    # gpt-oss reads text only, so a sensitive request with an image is answered by Nemotron VL, also on Nebius.
    model = CLAUDE_MODEL if label == "ok" else (VL_MODEL if imgs else NEBIUS_MODEL)
    row = {"id": str(uuid.uuid4()), "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "category": label, "answer_model": model, "gate_ms": ms(t0),
           "gate_prompt_tokens": g.get("prompt_tokens", 0), "gate_completion_tokens": g.get("completion_tokens", 0), "image_checked": int(bool(imgs))}
    headers = {"X-Route": label}
    try:
        if label == "ok":
            text, ans_in, ans_out = ask_claude(msgs, body)
        else:
            text, ans_in, ans_out = ask_nebius(msgs, body, model)
    except Exception as e:
        row.update(total_ms=ms(t0), error=short_error(e))
        write_log(row)
        err = {"error": {"message": f"{model} failed: {row['error']}", "type": "upstream_error", "code": 502}}
        return JSONResponse(err, status_code=502, headers=headers)
    row.update(total_ms=ms(t0), answer_prompt_tokens=ans_in, answer_completion_tokens=ans_out,
               cost_usd=None if imgs else cost(label, row["gate_prompt_tokens"], row["gate_completion_tokens"], ans_in, ans_out))
    write_log(row)

    cid, created = "chatcmpl-" + row["id"], int(time.time())
    if body.get("stream"):
        chunk = {"id": cid, "object": "chat.completion.chunk", "created": created, "model": model,
                 "choices": [{"index": 0, "delta": {"role": "assistant", "content": text}, "finish_reason": "stop"}]}

        def sse():
            yield f"data: {json.dumps(chunk)}\n\n"
            yield "data: [DONE]\n\n"
        return StreamingResponse(sse(), media_type="text/event-stream", headers=headers)
    return JSONResponse({
        "id": cid, "object": "chat.completion", "created": created, "model": model,
        "choices": [{"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": ans_in, "completion_tokens": ans_out, "total_tokens": ans_in + ans_out},
    }, headers=headers)


@app.get("/log.json")
def log_json():
    with db() as c:
        n, n_sens, total = c.execute(
            "select count(*), coalesce(sum(category = 'sensitive'), 0), coalesce(sum(cost_usd), 0) from requests").fetchone()
        cur = c.execute("select ts, category, answer_model, gate_ms, total_ms, cost_usd, image_checked, error "
                        "from requests order by ts desc, rowid desc limit 50")
        cols = [d[0] for d in cur.description]
        rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    return {"requests": n, "sensitive": n_sens, "total_cost_usd": total, "rows": rows}


@app.get("/log", response_class=HTMLResponse)
def log_page():
    with db() as c:
        n, n_sens, total = c.execute(
            "select count(*), coalesce(sum(category = 'sensitive'), 0), coalesce(sum(cost_usd), 0) from requests").fetchone()
        rows = c.execute("select ts, category, answer_model, total_ms, cost_usd, image_checked from requests "
                         "order by ts desc, rowid desc limit 50").fetchall()
    trs = []
    for ts, cat, mdl, tot, cst, img in rows:
        t = datetime.fromisoformat(ts).astimezone(BERLIN).strftime("%H:%M:%S")
        bg = ' style="background:#fff3cd"' if cat == "sensitive" else ""
        c_txt = f"${cst:.6f}" if cst is not None else "–"
        trs.append(f"<tr{bg}><td>{t}</td><td>{html.escape(cat)}{" · image" if img else ""}</td><td>{html.escape(mdl)}</td>"
                   f"<td>{tot}</td><td>{c_txt}</td></tr>")
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><meta http-equiv="refresh" content="2">
<title>Router log</title><style>body{{font-family:system-ui,sans-serif;margin:2rem}}
table{{border-collapse:collapse}}td,th{{padding:.35rem .8rem;border-bottom:1px solid #ddd;text-align:left}}</style></head>
<body><h1>Router log</h1><p>Requests: {n} · Sensitive: {n_sens} · Total cost: ${total:.6f}</p>
<table><tr><th>Time</th><th>Category</th><th>Answer model</th><th>Total ms</th><th>Cost</th></tr>
{''.join(trs)}</table></body></html>"""
