"""Merge approved 30 + new 70 -> clean 100-task data/quality_tasks.jsonl.
Dedupe by normalised task text; validate the NEW tasks with GEN; for any new task whose
checklist is flagged subjective/unverifiable, have GEN rewrite ONLY the checklist (task+context
untouched). Backs up the approved 30 to data/quality_tasks_30approved.jsonl."""
import json, re, sys
from concurrent.futures import ThreadPoolExecutor
from lib import call, parse_json, jsonl_read, jsonl_write
from config import GEN

def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())[:120]

CHECK_PROMPT = """Here is one evaluation task for staff at a telehealth booking company.

TASK:
{task}

CONTEXT:
{context}

CHECKLIST:
{checklist}

Is every checklist item objectively checkable yes/no without any matter of taste, and is the task
self-contained? Reply with one JSON object only: {{"ok": true/false, "problems": ["..."]}}"""

FIX_PROMPT = """Here is one evaluation task and its checklist. Some checklist items may be subjective
(taste-based) or not objectively verifiable. Rewrite the checklist as 4 to 6 items that are each
strictly yes/no checkable against the answer, task and context. Keep the objective items as-is.
Do NOT change the task or context. Reply with one JSON object only: {{"checklist": ["...", "..."]}}

TASK:
{task}

CONTEXT:
{context}

CURRENT CHECKLIST:
{checklist}"""

def validate(t):
    cl = "\n".join(f"{i+1}. {c}" for i, c in enumerate(t["checklist"]))
    for _ in range(3):
        v = parse_json(call(GEN, "You are a careful reviewer. Output only JSON.",
                            CHECK_PROMPT.format(task=t["task"], context=t.get("context") or "(none)",
                                                checklist=cl), max_tokens=1500)["text"])
        if v is not None and "ok" in v:
            return v
    return {"ok": None, "problems": ["validator parse failure"]}

def fix_checklist(t):
    cl = "\n".join(f"{i+1}. {c}" for i, c in enumerate(t["checklist"]))
    for _ in range(3):
        v = parse_json(call(GEN, "You output only JSON.",
                           FIX_PROMPT.format(task=t["task"], context=t.get("context") or "(none)",
                                             checklist=cl), max_tokens=1500)["text"])
        if v and isinstance(v.get("checklist"), list) and 4 <= len(v["checklist"]) <= 6:
            return [str(x) for x in v["checklist"]]
    return None

def main():
    approved = jsonl_read("data/quality_tasks.jsonl")        # the 30
    new_raw = jsonl_read("data/quality_tasks_new_raw.jsonl")  # the ~70
    jsonl_write("data/quality_tasks_30approved.jsonl", approved)

    # dedupe new against approved and among themselves
    seen = {norm(t["task"]) for t in approved}
    new = []
    for t in new_raw:
        k = norm(t["task"])
        if k in seen:
            continue
        seen.add(k)
        # normalise fields
        if not (4 <= len(t.get("checklist", [])) <= 6):
            continue  # malformed, drop
        t["context"] = t.get("context", "") or ""
        new.append(t)
    print(f"approved={len(approved)} new_raw={len(new_raw)} new_after_dedupe={len(new)}", file=sys.stderr)

    # validate + fix new
    with ThreadPoolExecutor(max_workers=4) as ex:
        verdicts = list(ex.map(validate, new))
    to_fix = [t for t, v in zip(new, verdicts) if v.get("ok") is not True]
    print(f"flagged for checklist fix: {len(to_fix)}", file=sys.stderr)
    with ThreadPoolExecutor(max_workers=4) as ex:
        fixed = list(ex.map(fix_checklist, to_fix))
    for t, fc in zip(to_fix, fixed):
        if fc:
            t["checklist"] = fc

    # combine, mark provenance, renumber q001..q100 (sensitive first, then general easy/med/hard)
    for t in approved:
        t["approved_stop1"] = True
    for t in new:
        t["approved_stop1"] = False
    allrows = approved + new
    def sk(r):
        s = 0 if r["slice"] == "sensitive" else 1
        d = {"easy": 0, "medium": 1, "hard": 2}.get(r["difficulty"], 1)
        return (s, d)
    allrows.sort(key=sk)
    canon = []
    for i, r in enumerate(allrows, 1):
        canon.append({"id": f"q{i:03d}", "slice": r["slice"], "difficulty": r["difficulty"],
                      "task": r["task"], "context": r.get("context", "") or "",
                      "checklist": r["checklist"], "source": "synthetic",
                      "approved_stop1": r.get("approved_stop1", False)})
    jsonl_write("data/quality_tasks.jsonl", canon)

    from collections import Counter
    print("=== final dataset:", len(canon), "tasks ===")
    print("slice:", dict(Counter(r["slice"] for r in canon)))
    print("by (slice,diff):", dict(Counter((r["slice"], r["difficulty"]) for r in canon)))
    print("approved_stop1 count:", sum(1 for r in canon if r["approved_stop1"]))
    bad = [r["id"] for r in canon if not (4 <= len(r["checklist"]) <= 6)]
    print("checklist-length violations:", bad)

if __name__ == "__main__":
    main()
