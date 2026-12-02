"""Step 3.1: each of the 30 tasks -> OPEN and CLOSED, identical neutral system prompt.
Saves results/answers.jsonl. 6 workers for Nebius, 4 for Anthropic (separate pools)."""
from concurrent.futures import ThreadPoolExecutor
from lib import call, jsonl_read, jsonl_write
from config import OPEN, CLOSED

SYSTEM = "You are an assistant for staff at a telehealth booking company in Berlin."

def user_msg(t):
    ctx = (t.get("context") or "").strip()
    if ctx:
        return f"{t['task']}\n\nContext:\n{ctx}"
    return t["task"]

def answer(t, model):
    r = call(model, SYSTEM, user_msg(t), max_tokens=4000)
    text = r["text"] or ""
    return {"id": t["id"], "slice": t["slice"], "difficulty": t["difficulty"], "model": model,
            "text": text, "latency_s": r["latency_s"], "in_tokens": r["in_tokens"],
            "out_tokens": r["out_tokens"], "chars": len(text), "attempts": r["attempts"]}

def main():
    tasks = jsonl_read("data/quality_tasks.jsonl")
    rows = []
    # two separate pools so each provider keeps its own concurrency limit, run concurrently
    with ThreadPoolExecutor(max_workers=6) as nebius, ThreadPoolExecutor(max_workers=4) as anthropic:
        open_futs   = {nebius.submit(answer, t, OPEN): t["id"] for t in tasks}
        closed_futs = {anthropic.submit(answer, t, CLOSED): t["id"] for t in tasks}
        for fut in list(open_futs) + list(closed_futs):
            try:
                rows.append(fut.result())
            except Exception as e:
                tid = {**open_futs, **closed_futs}[fut]
                print(f"  FAIL {tid}: {e}")
    rows.sort(key=lambda r: (r["id"], r["model"]))
    jsonl_write("results/answers.jsonl", rows)
    print(f"wrote results/answers.jsonl: {len(rows)} answers ({len(tasks)} tasks x 2 models)")
    # quick sanity: any empty answers?
    empties = [(r["id"], r["model"]) for r in rows if not r["text"].strip()]
    if empties:
        print("  EMPTY ANSWERS:", empties)
    # per-model summary
    for m in (OPEN, CLOSED):
        mr = [r for r in rows if r["model"] == m]
        avg_lat = sum(r["latency_s"] for r in mr) / max(len(mr), 1)
        avg_out = sum(r["out_tokens"] for r in mr) / max(len(mr), 1)
        retries = sum(1 for r in mr if r["attempts"] > 1)
        print(f"  {m:28} n={len(mr)} avg_lat={avg_lat:.1f}s avg_out_tok={avg_out:.0f} retried={retries}")

if __name__ == "__main__":
    main()
