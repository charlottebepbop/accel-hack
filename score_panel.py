"""Score the 3-judge panel run. Prints the full metric set split by slice/difficulty for each
Claude-vs-open comparison, with sign-test p-values, inter-judge agreement, and operational
numbers. Writes results/summary.json."""
import json
from math import comb
from collections import defaultdict, Counter
from lib import jsonl_read
from config import CONTESTANTS, COMPARISONS, PRICE

def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0

def sign_p(closed_wins, open_wins):
    """one-sided binomial p that closed>=observed under p=0.5 among decided pairs."""
    n = closed_wins + open_wins
    if n == 0:
        return None
    k = max(closed_wins, open_wins)
    p = sum(comb(n, i) for i in range(k, n + 1)) / (2 ** n)
    return p

def wr(rows):
    o = sum(1 for r in rows if r["winner"] == "open")
    c = sum(1 for r in rows if r["winner"] == "closed")
    t = sum(1 for r in rows if r["winner"] == "tie")
    dec = o + c
    return dict(closed=c, open=o, tie=t, n=len(rows),
                closed_wr=(c / dec if dec else None), p=sign_p(c, o))

def fmt(b):
    w = f"{b['closed_wr']*100:.0f}%" if b["closed_wr"] is not None else "n/a"
    p = f"p={b['p']:.3f}" if b["p"] is not None else ""
    return f"Claude {b['closed']:2} / open {b['open']:2} / tie {b['tie']:2}  Claude-wr(excl ties)={w:>4} {p}"

def main():
    panel = jsonl_read("results/panel.jsonl")
    ans = jsonl_read("results/answers.jsonl")
    label_model = {lbl: c["model"] for lbl, c in CONTESTANTS.items()}
    a_by = defaultdict(dict)
    for a in ans:
        a_by[a["id"]][a["model"]] = a

    summary = {"comparisons": {}, "operational": {}}

    for closed_lbl, open_lbl in COMPARISONS:
        comp = f"{closed_lbl}-vs-{open_lbl}"
        cr = [r for r in panel if r["comparison"] == comp]
        gen = [r for r in cr if r["slice"] == "general"]
        sen = [r for r in cr if r["slice"] == "sensitive"]
        print("=" * 78)
        print(f"COMPARISON: Claude ({closed_lbl}) vs {open_lbl}   (n={len(cr)})")
        print("=" * 78)
        print("  OVERALL   :", fmt(wr(cr)))
        print("  GENERAL   :", fmt(wr(gen)), "  <-- decision rule")
        print("  SENSITIVE :", fmt(wr(sen)))
        for d in ("easy", "medium", "hard"):
            g = [r for r in gen if r["difficulty"] == d]
            print(f"    general/{d:6} (n={len(g):2}):", fmt(wr(g)))

        # inter-judge agreement
        unanim = sum(1 for r in cr if r["inter_judge_agreement"])
        print(f"  inter-judge unanimous: {unanim}/{len(cr)} = {unanim/len(cr)*100:.0f}%")

        # checklist pass rate per model
        def chk(rows, side):
            return mean(r[side]["checklist_rate"] for r in rows)
        def sc(rows, side):
            return mean(r[side]["score"] for r in rows)
        def fe(rows, side):
            return mean(r[side]["factual_errors"] for r in rows)
        def refus(rows, side):
            return sum(1 for r in rows if r[side]["refused"])
        print(f"  checklist pass rate (open | Claude):  "
              f"general {chk(gen,'open')*100:.1f}% | {chk(gen,'closed')*100:.1f}%   "
              f"sensitive {chk(sen,'open')*100:.1f}% | {chk(sen,'closed')*100:.1f}%")
        print(f"  rubric score 1-5  (open | Claude):    "
              f"general {sc(gen,'open'):.2f} | {sc(gen,'closed'):.2f}   "
              f"sensitive {sc(sen,'open'):.2f} | {sc(sen,'closed'):.2f}")
        print(f"  factual errors/task (open|Claude): all {fe(cr,'open'):.2f} | {fe(cr,'closed'):.2f}   "
              f"refusals open={refus(cr,'open')} Claude={refus(cr,'closed')}")
        sens_gap = chk(sen, "closed") - chk(sen, "open")
        print(f"  >> sensitive checklist gap (Claude - open): {sens_gap*100:+.1f} pts "
              f"({'within 10pt' if abs(sens_gap)<=0.10 else 'exceeds 10pt'})")

        # most divergent
        def gap(r):
            return abs(r["closed"]["score"] - r["open"]["score"]) + \
                   abs(r["closed"]["checklist_rate"] - r["open"]["checklist_rate"])
        div = sorted(cr, key=gap, reverse=True)[:3]
        print("  most divergent:")
        for r in div:
            print(f"    {r['id']} {r['slice']}/{r['difficulty']} winner={r['winner']:6} "
                  f"chk o={r['open']['checklist_rate']*100:.0f}%/c={r['closed']['checklist_rate']*100:.0f}% "
                  f"| {r.get('reason','')[:60]}")

        summary["comparisons"][comp] = {
            "overall": wr(cr), "general": wr(gen), "sensitive": wr(sen),
            "general_by_diff": {d: wr([r for r in gen if r["difficulty"] == d]) for d in ("easy","medium","hard")},
            "inter_judge_unanimous_rate": unanim / len(cr),
            "checklist": {"general": {"open": chk(gen,'open'), "closed": chk(gen,'closed')},
                           "sensitive": {"open": chk(sen,'open'), "closed": chk(sen,'closed')}},
            "sensitive_checklist_gap_closed_minus_open": sens_gap,
            "most_divergent": [r["id"] for r in div],
        }
        print()

    # operational per model
    print("=" * 78)
    print("OPERATIONAL (per-task average over all 100 tasks)")
    print("=" * 78)
    for lbl, c in CONTESTANTS.items():
        m = c["model"]
        mr = [a_by[i][m] for i in a_by if m in a_by[i]]
        if not mr:
            continue
        lat = mean(r["latency_s"] for r in mr)
        outt = mean(r["out_tokens"] for r in mr)
        chars = mean(r["chars"] for r in mr)
        if m in PRICE:
            pin, pout = PRICE[m]
            tot = sum(r["in_tokens"]*pin + r["out_tokens"]*pout for r in mr) / 1e6
            cost = f"${tot:.4f} over {len(mr)} tasks (${tot/len(mr)*1000:.2f}/1k tasks)"
        else:
            cost = "price n/a (token counts recorded)"
        print(f"  {lbl:15} lat={lat:4.1f}s out_tok={outt:5.0f} chars={chars:5.0f}  cost: {cost}")
        summary["operational"][lbl] = dict(latency_s=lat, out_tokens=outt, chars=chars)

    json.dump(summary, open("results/summary.json", "w"), indent=2)
    print("\nwrote results/summary.json")

if __name__ == "__main__":
    main()
