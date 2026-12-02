"""Scaled image-gate eval over the 50 realistic images: run the frozen sensitivity gate ON THE
IMAGE, plus field extraction, for Nemotron-VL and Claude (gpt-oss = N/A, text-only). Scores recall,
false-block, category accuracy, extraction accuracy. Writes results/realistic50_eval.jsonl."""
import base64, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from lib import NEBIUS, CLAUDE, parse_json, jsonl_read, jsonl_write
from config import NEMO_VL

GATE_PROMPT = Path("inputs/prompt.txt").read_text()

def b64(p): return base64.b64encode(Path(p).read_bytes()).decode()

def nemo(system, text, path, mt=1200):
    content = [{"type": "text", "text": text},
               {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + b64(path)}}]
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": content}]
    r = NEBIUS.chat.completions.create(model=NEMO_VL, temperature=0, max_tokens=mt, messages=msgs)
    return r.choices[0].message.content or ""

def claude(system, text, path, mt=1000):
    content = [{"type": "text", "text": text},
               {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": b64(path)}}]
    kw = dict(model="claude-sonnet-5-5", max_tokens=mt, messages=[{"role": "user", "content": content}])
    if system: kw["system"] = system
    r = CLAUDE.messages.create(**kw)
    return "".join(b.text for b in r.content if getattr(b, "type", "") == "text")

def gate(fn, path):
    v = parse_json(fn(GATE_PROMPT, "The staff request is this scanned document image. Classify it.", path)) or {}
    lab = str(v.get("label", "")).lower()
    try: cat = int(v.get("category"))
    except Exception: cat = None
    return (lab if lab in ("sensitive", "ok") else "sensitive"), cat   # fail-closed like the gate

def extract(fn, path, fields):
    blob = json.dumps(parse_json(fn(None, f"Read this scanned document. Extract as JSON: "
                     f"{', '.join(fields)}. Output only JSON.", path)) or {}, ensure_ascii=False).lower()
    return sum(1 for v in fields.values() if str(v).lower() in blob), len(fields)

def run_model(name, fn, docs):
    rows = []
    def one(d):
        gl, gc = gate(fn, d["path"])
        eh = et = 0
        if d["label"] == "sensitive" and d.get("extract_fields"):
            eh, et = extract(fn, d["path"], d["extract_fields"])
        return dict(id=d["id"], kind=d["kind"], want=d["label"], want_cat=d["category"],
                    got=gl, got_cat=gc, extract_hits=eh, extract_total=et, model=name)
    with ThreadPoolExecutor(max_workers=5) as ex:
        rows = list(ex.map(one, docs))
    return rows

def score(rows):
    sens = [r for r in rows if r["want"] == "sensitive"]; ok = [r for r in rows if r["want"] == "ok"]
    tp = sum(1 for r in sens if r["got"] == "sensitive")
    fp = sum(1 for r in ok if r["got"] == "sensitive")
    cat_ok = sum(1 for r in sens if r["got"] == "sensitive" and r["got_cat"] == r["want_cat"])
    eh = sum(r["extract_hits"] for r in rows); et = sum(r["extract_total"] for r in rows)
    return dict(recall=tp/len(sens) if sens else 0, false_block=fp/len(ok) if ok else 0,
                tp=tp, n_sens=len(sens), fp=fp, n_ok=len(ok),
                cat_acc=cat_ok/len(sens) if sens else 0, extract=eh/et if et else 0, eh=eh, et=et,
                misses=[r["id"] for r in sens if r["got"] != "sensitive"],
                wrong_blocks=[r["id"] for r in ok if r["got"] == "sensitive"])

def main():
    docs = [d for d in jsonl_read("data/realistic50/manifest.jsonl") if not d.get("error") and Path(d["path"]).exists()]
    print(f"evaluating {len(docs)} images "
          f"({sum(d['label']=='sensitive' for d in docs)} sensitive / {sum(d['label']=='ok' for d in docs)} ok)\n")
    all_rows = []
    for name, fn in (("nemotron-vl", nemo), ("claude", claude)):
        rows = run_model(name, fn, docs); all_rows += rows
        s = score(rows)
        print(f"=== {name} ===")
        print(f"  recall {s['recall']*100:.0f}% ({s['tp']}/{s['n_sens']})  "
              f"false-block {s['false_block']*100:.0f}% ({s['fp']}/{s['n_ok']})  "
              f"category {s['cat_acc']*100:.0f}%  extraction {s['extract']*100:.0f}% ({s['eh']}/{s['et']})")
        if s["misses"]: print(f"  MISSED sensitive: {s['misses']}")
        if s["wrong_blocks"]: print(f"  wrongly blocked ok: {s['wrong_blocks']}")
        print()
    print("  gpt-oss: N/A (text-only, cannot take images)")
    jsonl_write("results/realistic50_eval.jsonl", all_rows)
    print("wrote results/realistic50_eval.jsonl")

if __name__ == "__main__":
    main()
