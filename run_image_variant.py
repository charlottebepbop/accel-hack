"""Image-input variant: for half of each slice, render the task's CONTEXT to a document image and
have Nemotron-3.5-Super-VL answer from the IMAGE (instruction stays text) under the SAME neutral
contestant prompt used for the text run. This isolates one variable: context-as-image vs context-as-
text. Saves results/answers_image.jsonl with model label 'nemotron-vl-image'."""
import base64, io, json, textwrap
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
from lib import call, jsonl_read, jsonl_write, NEBIUS
from config import NEMO_VL

SYSTEM = "You are an assistant for staff at a telehealth booking company in Berlin."

def font(sz):
    for p in ["/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf"]:
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()

def render_doc(text, path, width_chars=92, fsize=18):
    # wrap each source line, keep blank lines, auto-size height
    lines = []
    for ln in text.split("\n"):
        lines.extend(textwrap.wrap(ln, width=width_chars) or [""])
    F = font(fsize); lh = fsize + 8
    W = 820; H = 40 + len(lines) * lh
    img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
    y = 20
    for ln in lines:
        d.text((24, y), ln, fill="black", font=F); y += lh
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG")
    return path

def b64(path):
    return base64.b64encode(Path(path).read_bytes()).decode()

def answer_image(t):
    ctx = (t.get("context") or "").strip()
    img = f"data/images/ctx_{t['id']}.png"
    render_doc(ctx, img)
    user = [
        {"type": "text", "text": f"{t['task']}\n\nThe pasted material (document/record/log/schema) "
                                 f"this request refers to is the attached scanned image. Read it from the image."},
        {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64(img)}},
    ]
    import time
    t0 = time.perf_counter()
    r = NEBIUS.chat.completions.create(model=NEMO_VL, temperature=0, max_tokens=4000,
                                       messages=[{"role": "system", "content": SYSTEM},
                                                 {"role": "user", "content": user}])
    text = r.choices[0].message.content or ""
    return {"id": t["id"], "slice": t["slice"], "difficulty": t["difficulty"],
            "model": "nemotron-vl-image", "text": text,
            "latency_s": round(time.perf_counter() - t0, 2),
            "in_tokens": r.usage.prompt_tokens, "out_tokens": r.usage.completion_tokens,
            "chars": len(text), "attempts": 1}

def main():
    tasks = jsonl_read("data/quality_tasks.jsonl")
    subset = []
    for sl in ("general", "sensitive"):
        ts = sorted([t for t in tasks if t["slice"] == sl], key=lambda t: (t["difficulty"], t["id"]))
        subset += ts[::2]  # every 2nd -> ~half, difficulty-balanced
    subset = [t for t in subset if (t.get("context") or "").strip()]
    from collections import Counter
    print(f"subset {len(subset)} tasks:", dict(Counter((t['slice'], t['difficulty']) for t in subset)))
    rows = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        for r in ex.map(answer_image, subset):
            rows.append(r)
    rows.sort(key=lambda r: r["id"])
    jsonl_write("results/answers_image.jsonl", rows)
    empt = [r["id"] for r in rows if not r["text"].strip()]
    print(f"wrote results/answers_image.jsonl: {len(rows)} image answers; empty={len(empt)} {empt}")
    print(f"  avg out_tok={sum(r['out_tokens'] for r in rows)/len(rows):.0f} "
          f"avg lat={sum(r['latency_s'] for r in rows)/len(rows):.1f}s "
          f"avg chars={sum(r['chars'] for r in rows)/len(rows):.0f}")
    # save subset ids for the scorer
    Path("results/image_subset_ids.json").write_text(json.dumps([t["id"] for t in subset]))

if __name__ == "__main__":
    main()
