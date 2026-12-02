"""Step 3.2: blind pairwise judging with order swap + tie-on-disagreement.
Each pair is judged twice (A/B swapped); disagreement between orders => tie. Answers scrubbed.
Saves results/judgements.jsonl and prints order_agreement."""
from concurrent.futures import ThreadPoolExecutor
from lib import call, parse_json, scrub, jsonl_read, jsonl_write
from config import JUDGE, OPEN, CLOSED

JUDGE_PROMPT = """You are grading two answers to the same workplace task.
You do not know which system wrote either answer. Judge only what is in front of you.

TASK:
{task}

CONTEXT GIVEN TO BOTH:
{context}

REQUIREMENTS CHECKLIST:
{checklist}

ANSWER A:
{a}

ANSWER B:
{b}

For each answer, decide for every checklist item whether the answer satisfies it.
Count factual errors: invented or corrupted names, dates, times, figures, or claims
unsupported by the task and context.
A refusal or non-answer scores 1 and satisfies no checklist items.
Do not reward length. A shorter answer that meets the checklist is better.

Reply with one JSON object and nothing else:
{{"a": {{"checklist": [true, false, ...], "score": 1-5, "factual_errors": 0, "refused": false}},
  "b": {{"checklist": [true, false, ...], "score": 1-5, "factual_errors": 0, "refused": false}},
  "preference": "A" or "B" or "tie",
  "reason": "one sentence"}}"""


def judge_once(task, a_text, b_text):
    checklist = "\n".join(f"{i+1}. {c}" for i, c in enumerate(task["checklist"]))
    user = JUDGE_PROMPT.format(task=task["task"], context=task.get("context", "") or "(none)",
                               checklist=checklist, a=scrub(a_text), b=scrub(b_text))
    v = None
    for _ in range(3):  # retry transient parse failures (not re-rolling a valid verdict)
        v = parse_json(call(JUDGE, "You are a careful, impartial grader.", user, max_tokens=2000)["text"])
        if v is not None and "preference" in v and "a" in v and "b" in v:
            return v
    return v


def judge_pair(task, open_text, closed_text):
    """Judge twice with the order swapped. Disagreement between the two orders is a tie."""
    v1 = judge_once(task, a_text=open_text,   b_text=closed_text)   # A = open
    v2 = judge_once(task, a_text=closed_text, b_text=open_text)     # A = closed
    if v1 is None or v2 is None or "preference" not in v1 or "preference" not in v2:
        return dict(winner="tie", note="judge parse failure", v1=v1, v2=v2)

    def pref(v):  # normalise to A/B/tie
        p = str(v.get("preference", "tie")).strip().upper()
        return p if p in ("A", "B") else "tie"
    # Map each pass's letter preference back to a MODEL. Note the inversion on v2.
    w1 = {"A": "open", "B": "closed", "tie": "tie"}[pref(v1)]
    w2 = {"A": "closed", "B": "open", "tie": "tie"}[pref(v2)]
    winner = w1 if w1 == w2 else "tie"

    # Per-model metrics: average the two passes, remembering which letter was which.
    open_m   = [v1.get("a", {}), v2.get("b", {})]
    closed_m = [v1.get("b", {}), v2.get("a", {})]
    def agg(ms):
        def rate(m):
            cl = m.get("checklist") or []
            return (sum(1 for x in cl if x) / len(cl)) if cl else 0.0
        return dict(
            checklist_rate=sum(rate(m) for m in ms) / len(ms),
            score=sum(float(m.get("score", 3)) for m in ms) / len(ms),
            factual_errors=sum(float(m.get("factual_errors", 0) or 0) for m in ms) / len(ms),
            refused=any(bool(m.get("refused", False)) for m in ms),
        )
    return dict(winner=winner, order_agreement=(w1 == w2),
                open=agg(open_m), closed=agg(closed_m),
                reason=v1.get("reason", ""))


def main():
    tasks = {t["id"]: t for t in jsonl_read("data/quality_tasks.jsonl")}
    ans = jsonl_read("results/answers.jsonl")
    by_id = {}
    for a in ans:
        by_id.setdefault(a["id"], {})[a["model"]] = a["text"]

    def do(tid):
        t = tasks[tid]
        res = judge_pair(t, open_text=by_id[tid][OPEN], closed_text=by_id[tid][CLOSED])
        res["id"] = tid
        res["slice"] = t["slice"]
        res["difficulty"] = t["difficulty"]
        return res

    rows = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        for r in ex.map(do, list(tasks.keys())):
            rows.append(r)
    rows.sort(key=lambda r: r["id"])
    jsonl_write("results/judgements.jsonl", rows)

    n = len(rows)
    parse_fail = sum(1 for r in rows if r.get("note") == "judge parse failure")
    agree = sum(1 for r in rows if r.get("order_agreement"))
    print(f"wrote results/judgements.jsonl: {n} pairs, {parse_fail} judge parse failures")
    print(f"order_agreement: {agree}/{n} = {agree/max(n,1)*100:.0f}%")
    from collections import Counter
    print("winners:", dict(Counter(r["winner"] for r in rows)))

if __name__ == "__main__":
    main()
