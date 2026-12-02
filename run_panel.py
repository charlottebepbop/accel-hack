"""3-judge majority panel. For each comparison (closed vs each open), each task is judged by
3 judges; each judge does the A/B swap (disagreement => that judge says tie); the pair winner is
the MAJORITY of the 3 judges' verdicts (no majority => tie). Saves results/panel.jsonl.
Per-model secondary metrics are averaged over 3 judges x 2 swaps = 6 evaluations per answer."""
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from lib import call, parse_json, scrub, jsonl_read, jsonl_write
from config import JUDGES, COMPARISONS, CONTESTANTS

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


def judge_once(judge, task, a_text, b_text):
    checklist = "\n".join(f"{i+1}. {c}" for i, c in enumerate(task["checklist"]))
    user = JUDGE_PROMPT.format(task=task["task"], context=task.get("context", "") or "(none)",
                               checklist=checklist, a=scrub(a_text), b=scrub(b_text))
    for _ in range(3):
        v = parse_json(call(judge, "You are a careful, impartial grader.", user, max_tokens=2000)["text"])
        if v and "preference" in v and "a" in v and "b" in v:
            return v
    return None


def _pref(v):
    p = str(v.get("preference", "tie")).strip().upper()
    return p if p in ("A", "B") else "tie"


def one_judge_verdict(judge, task, open_text, closed_text):
    """One judge, both swaps. Returns (winner in {open,closed,tie,None}, open_evals, closed_evals, reason)."""
    v1 = judge_once(judge, task, a_text=open_text,   b_text=closed_text)   # A=open
    v2 = judge_once(judge, task, a_text=closed_text, b_text=open_text)     # A=closed
    if v1 is None or v2 is None:
        return None, [], [], ""      # judge abstains
    w1 = {"A": "open", "B": "closed", "tie": "tie"}[_pref(v1)]
    w2 = {"A": "closed", "B": "open", "tie": "tie"}[_pref(v2)]
    winner = w1 if w1 == w2 else "tie"
    open_evals   = [v1.get("a", {}), v2.get("b", {})]
    closed_evals = [v1.get("b", {}), v2.get("a", {})]
    return winner, open_evals, closed_evals, v1.get("reason", "")


def agg(evals):
    def rate(m):
        cl = m.get("checklist") or []
        return (sum(1 for x in cl if x) / len(cl)) if cl else 0.0
    if not evals:
        return dict(checklist_rate=0.0, score=0.0, factual_errors=0.0, refused=False)
    return dict(
        checklist_rate=sum(rate(m) for m in evals) / len(evals),
        score=sum(float(m.get("score", 3)) for m in evals) / len(evals),
        factual_errors=sum(float(m.get("factual_errors", 0) or 0) for m in evals) / len(evals),
        refused=any(bool(m.get("refused", False)) for m in evals),
    )


def judge_pair_panel(task, open_text, closed_text):
    judge_winners, open_all, closed_all, reasons = {}, [], [], []
    for j in JUDGES:
        w, oe, ce, reason = one_judge_verdict(j, task, open_text, closed_text)
        judge_winners[j] = w
        if w is not None:
            open_all += oe
            closed_all += ce
            if reason:
                reasons.append(reason)
    votes = [w for w in judge_winners.values() if w is not None]
    winner = "tie"
    if votes:
        c = Counter(votes)
        top, n = c.most_common(1)[0]
        winner = top if n > len(votes) / 2 else "tie"   # strict majority, else tie
    inter_agree = len(set(votes)) == 1 and len(votes) == len(JUDGES)  # all 3 judges agree
    return dict(winner=winner, judge_winners=judge_winners, n_votes=len(votes),
                inter_judge_agreement=inter_agree,
                open=agg(open_all), closed=agg(closed_all),
                reason=reasons[0] if reasons else "")


def main():
    tasks = {t["id"]: t for t in jsonl_read("data/quality_tasks.jsonl")}
    ans = jsonl_read("results/answers.jsonl")
    txt = {}
    for a in ans:
        txt.setdefault(a["id"], {})[a["model"]] = a["text"]
    label_model = {lbl: c["model"] for lbl, c in CONTESTANTS.items()}

    units = []   # (comparison_label, open_label, closed_label, task_id)
    for closed_lbl, open_lbl in COMPARISONS:
        for tid in tasks:
            units.append((f"{closed_lbl}-vs-{open_lbl}", open_lbl, closed_lbl, tid))

    def do(u):
        comp, open_lbl, closed_lbl, tid = u
        t = tasks[tid]
        o_text = txt[tid][label_model[open_lbl]]
        c_text = txt[tid][label_model[closed_lbl]]
        res = judge_pair_panel(t, open_text=o_text, closed_text=c_text)
        res.update(comparison=comp, open_label=open_lbl, closed_label=closed_lbl,
                   id=tid, slice=t["slice"], difficulty=t["difficulty"])
        return res

    rows = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        for r in ex.map(do, units):
            rows.append(r)
    rows.sort(key=lambda r: (r["comparison"], r["id"]))
    jsonl_write("results/panel.jsonl", rows)

    print(f"wrote results/panel.jsonl: {len(rows)} pair-judgements over {len(COMPARISONS)} comparisons")
    for closed_lbl, open_lbl in COMPARISONS:
        comp = f"{closed_lbl}-vs-{open_lbl}"
        cr = [r for r in rows if r["comparison"] == comp]
        wc = Counter(r["winner"] for r in cr)
        allagree = sum(1 for r in cr if r["inter_judge_agreement"])
        print(f"  {comp:28} winners={dict(wc)}  inter-judge-unanimous={allagree}/{len(cr)}")

if __name__ == "__main__":
    main()
