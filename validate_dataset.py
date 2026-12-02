"""Step 1 second pass: ask GEN whether each task is well-posed and its checklist objectively
checkable. Prints problems; writes data/validation.jsonl. Does NOT auto-delete — surfaces issues
for fix/regeneration before STOP 1."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from lib import call, parse_json, jsonl_read, jsonl_write
from config import GEN

CHECK_PROMPT = """Here is one evaluation task for staff at a telehealth booking company.

TASK:
{task}

CONTEXT:
{context}

CHECKLIST:
{checklist}

Is this task well-posed and self-contained (all material it refers to is present in the task or
context)? Is every checklist item objectively checkable yes/no without any matter of taste?
Reply with one JSON object and nothing else: {{"ok": true/false, "problems": ["...", "..."]}}"""

def check_one(t):
    checklist = "\n".join(f"{i+1}. {c}" for i, c in enumerate(t["checklist"]))
    user = CHECK_PROMPT.format(task=t["task"], context=t.get("context", "") or "(none)",
                               checklist=checklist)
    v = None
    for _ in range(3):  # retry transient parse/empty failures
        v = parse_json(call(GEN, "You are a careful reviewer. Output only JSON.", user, max_tokens=2000)["text"])
        if v is not None and "ok" in v:
            break
    return t["id"], v

def main():
    tasks = jsonl_read("data/quality_tasks_raw.jsonl")
    results = {}
    with ThreadPoolExecutor(max_workers=3) as ex:
        for tid, v in ex.map(lambda t: check_one(t), tasks):
            results[tid] = v
    rows = []
    bad = []
    for t in tasks:
        v = results.get(t["id"]) or {"ok": None, "problems": ["validator parse failure"]}
        rows.append({"id": t["id"], "ok": v.get("ok"), "problems": v.get("problems", [])})
        if v.get("ok") is not True:
            bad.append((t["id"], v.get("problems", [])))
    jsonl_write("data/validation.jsonl", rows)
    print(f"validated {len(tasks)} tasks; {len(bad)} flagged")
    for tid, probs in bad:
        print(f"  {tid}: {probs}")

if __name__ == "__main__":
    main()
