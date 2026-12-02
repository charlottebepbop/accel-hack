"""Generate answers for ALL contestants on every task in data/quality_tasks.jsonl.
Reuses any (id, model) already in results/answers.jsonl. Identical neutral system prompt.
Nebius models at temperature=0 (6 workers); Claude at default temp (4 workers)."""
from concurrent.futures import ThreadPoolExecutor
from lib import call, jsonl_read, jsonl_write
from config import CONTESTANTS

SYSTEM = "You are an assistant for staff at a telehealth booking company in Berlin."

def user_msg(t):
    ctx = (t.get("context") or "").strip()
    return f"{t['task']}\n\nContext:\n{ctx}" if ctx else t["task"]

def answer(t, model):
    r = call(model, SYSTEM, user_msg(t), max_tokens=4000)
    text = r["text"] or ""
    return {"id": t["id"], "slice": t["slice"], "difficulty": t["difficulty"], "model": model,
            "text": text, "latency_s": r["latency_s"], "in_tokens": r["in_tokens"],
            "out_tokens": r["out_tokens"], "chars": len(text), "attempts": r["attempts"]}

def main():
    tasks = jsonl_read("data/quality_tasks.jsonl")
    try:
        existing = jsonl_read("results/answers.jsonl")
    except FileNotFoundError:
        existing = []
    have = {(r["id"], r["model"]) for r in existing}
    rows = list(existing)

    claude_models = {lbl: c["model"] for lbl, c in CONTESTANTS.items() if c["model"].startswith("claude")}
    nebius_models = {lbl: c["model"] for lbl, c in CONTESTANTS.items() if not c["model"].startswith("claude")}

    jobs_nebius = [(t, m) for t in tasks for m in nebius_models.values() if (t["id"], m) not in have]
    jobs_claude = [(t, m) for t in tasks for m in claude_models.values() if (t["id"], m) not in have]
    print(f"{len(tasks)} tasks; to generate: {len(jobs_nebius)} nebius + {len(jobs_claude)} claude "
          f"({len(have)} reused)")

    def run(jobs, workers):
        out = []
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(answer, t, m): (t["id"], m) for t, m in jobs}
            for f in futs:
                try:
                    out.append(f.result())
                except Exception as e:
                    print(f"  FAIL {futs[f]}: {e}")
        return out

    # run both provider pools; nebius first-submitted but they can run back to back
    new = run(jobs_nebius, 6) + run(jobs_claude, 4)
    rows.extend(new)
    rows.sort(key=lambda r: (r["id"], r["model"]))
    jsonl_write("results/answers.jsonl", rows)

    empties = [(r["id"], r["model"]) for r in rows if not r["text"].strip()]
    print(f"wrote results/answers.jsonl: {len(rows)} total answers; {len(empties)} empty")
    if empties:
        print("  EMPTY:", empties[:20])
    for lbl, c in CONTESTANTS.items():
        m = c["model"]
        mr = [r for r in rows if r["model"] == m]
        if mr:
            print(f"  {lbl:15} n={len(mr):3} avg_lat={sum(r['latency_s'] for r in mr)/len(mr):4.1f}s "
                  f"avg_out_tok={sum(r['out_tokens'] for r in mr)/len(mr):5.0f} "
                  f"avg_chars={sum(r['chars'] for r in mr)/len(mr):5.0f}")

if __name__ == "__main__":
    main()
