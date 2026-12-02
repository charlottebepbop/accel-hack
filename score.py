"""Step 3.4: compute all metrics split by slice and difficulty, cost/latency/length,
order_agreement, and the 3 most-divergent tasks. Prints tables and writes results/summary.json."""
import json
from collections import defaultdict
from lib import jsonl_read
from config import OPEN, CLOSED, PRICE

def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0

def cost_usd(in_tok, out_tok, model):
    if model not in PRICE:
        return None
    pin, pout = PRICE[model]
    return (in_tok * pin + out_tok * pout) / 1_000_000

def winrate_block(rows):
    """Claude (closed) win rate with ties excluded, plus raw counts."""
    o = sum(1 for r in rows if r["winner"] == "open")
    c = sum(1 for r in rows if r["winner"] == "closed")
    t = sum(1 for r in rows if r["winner"] == "tie")
    decided = o + c
    closed_wr = (c / decided) if decided else None
    return dict(open=o, closed=c, tie=t, n=len(rows),
                closed_winrate_excl_ties=closed_wr)

def fmt_wr(b):
    wr = b["closed_winrate_excl_ties"]
    wr_s = f"{wr*100:.0f}%" if wr is not None else "n/a"
    return f"Claude {b['closed']} / gpt-oss {b['open']} / tie {b['tie']}  (Claude win% excl ties: {wr_s})"

def main():
    J = jsonl_read("results/judgements.jsonl")
    A = jsonl_read("results/answers.jsonl")

    # answers indexed
    ans = defaultdict(dict)
    for a in A:
        ans[a["id"]][a["model"]] = a

    # ---------- PRIMARY: win rate ----------
    general = [r for r in J if r["slice"] == "general"]
    sensitive = [r for r in J if r["slice"] == "sensitive"]

    print("=" * 70)
    print("PRIMARY METRIC — blind pairwise win rate (Claude = closed)")
    print("=" * 70)
    print("OVERALL (30):   ", fmt_wr(winrate_block(J)))
    print("GENERAL (20):   ", fmt_wr(winrate_block(general)), "  <-- decision rule input")
    print("SENSITIVE (10): ", fmt_wr(winrate_block(sensitive)))
    print("\nby difficulty (general only):")
    for d in ("easy", "medium", "hard"):
        rows = [r for r in general if r["difficulty"] == d]
        print(f"  general/{d:6} ({len(rows):2}):", fmt_wr(winrate_block(rows)))
    print("by difficulty (sensitive):")
    for d in ("easy", "medium", "hard"):
        rows = [r for r in sensitive if r["difficulty"] == d]
        if rows:
            print(f"  sensitive/{d:6} ({len(rows):2}):", fmt_wr(winrate_block(rows)))

    # ---------- order agreement ----------
    agree = sum(1 for r in J if r.get("order_agreement"))
    pf = sum(1 for r in J if r.get("note") == "judge parse failure")
    print("\n" + "=" * 70)
    print(f"JUDGE SELF-CONSISTENCY — order_agreement: {agree}/{len(J)} = {agree/len(J)*100:.0f}%"
          f"   (judge parse failures: {pf})")

    # ---------- SECONDARY per-model, by slice ----------
    def model_metrics(rows, side):  # side 'open'/'closed'
        return dict(
            checklist=mean(r[side]["checklist_rate"] for r in rows if side in r),
            score=mean(r[side]["score"] for r in rows if side in r),
            factual=mean(r[side]["factual_errors"] for r in rows if side in r),
            refusals=sum(1 for r in rows if side in r and r[side]["refused"]),
        )

    print("\n" + "=" * 70)
    print("SECONDARY METRICS — per model, by slice  (gpt-oss | Claude)")
    print("=" * 70)
    for name, rows in (("GENERAL", general), ("SENSITIVE", sensitive), ("ALL", J)):
        om, cm = model_metrics(rows, "open"), model_metrics(rows, "closed")
        print(f"\n{name} (n={len(rows)}):")
        print(f"  checklist pass rate: gpt-oss {om['checklist']*100:5.1f}%  |  Claude {cm['checklist']*100:5.1f}%")
        print(f"  rubric score (1-5):  gpt-oss {om['score']:5.2f}   |  Claude {cm['score']:5.2f}")
        print(f"  factual errors/task: gpt-oss {om['factual']:5.2f}   |  Claude {cm['factual']:5.2f}")
        print(f"  refusals:            gpt-oss {om['refusals']:5}    |  Claude {cm['refusals']}")

    print("\nchecklist pass rate by difficulty (general):")
    for d in ("easy", "medium", "hard"):
        rows = [r for r in general if r["difficulty"] == d]
        om, cm = model_metrics(rows, "open"), model_metrics(rows, "closed")
        print(f"  general/{d:6}: gpt-oss {om['checklist']*100:5.1f}%  |  Claude {cm['checklist']*100:5.1f}%")
    print("checklist pass rate by difficulty (sensitive):")
    for d in ("easy", "medium", "hard"):
        rows = [r for r in sensitive if r["difficulty"] == d]
        if rows:
            om, cm = model_metrics(rows, "open"), model_metrics(rows, "closed")
            print(f"  sensitive/{d:6}: gpt-oss {om['checklist']*100:5.1f}%  |  Claude {cm['checklist']*100:5.1f}%")

    # ---------- cost / latency / length ----------
    print("\n" + "=" * 70)
    print("OPERATIONAL — latency, output tokens, length, cost (per task avg)")
    print("=" * 70)
    for m, label in ((OPEN, "gpt-oss"), (CLOSED, "Claude")):
        mr = [ans[i][m] for i in ans if m in ans[i]]
        lat = mean(r["latency_s"] for r in mr)
        outt = mean(r["out_tokens"] for r in mr)
        chars = mean(r["chars"] for r in mr)
        costs = [cost_usd(r["in_tokens"], r["out_tokens"], m) for r in mr]
        costs = [c for c in costs if c is not None]
        tot = sum(costs) if costs else None
        tot_s = f"${tot:.4f} total / ${tot/len(mr)*1000:.3f} per 1k tasks-scaled" if tot else "n/a"
        print(f"  {label:8} lat={lat:4.1f}s  out_tok={outt:5.0f}  chars={chars:5.0f}  cost={tot_s}")

    # ---------- most divergent tasks ----------
    def gap(r):
        if "closed" not in r or "open" not in r:
            return -1
        return abs(r["closed"]["score"] - r["open"]["score"]) + \
               abs(r["closed"]["checklist_rate"] - r["open"]["checklist_rate"])
    ranked = sorted([r for r in J if "closed" in r], key=gap, reverse=True)
    print("\n" + "=" * 70)
    print("MOST DIVERGENT TASKS (top 5)")
    print("=" * 70)
    for r in ranked[:5]:
        print(f"  {r['id']} {r['slice']}/{r['difficulty']} winner={r['winner']:6} "
              f"score o={r['open']['score']:.1f}/c={r['closed']['score']:.1f} "
              f"chk o={r['open']['checklist_rate']*100:.0f}%/c={r['closed']['checklist_rate']*100:.0f}%  "
              f"| {r.get('reason','')[:70]}")

    # ---------- dump summary.json ----------
    summary = dict(
        overall=winrate_block(J), general=winrate_block(general), sensitive=winrate_block(sensitive),
        general_by_diff={d: winrate_block([r for r in general if r["difficulty"] == d])
                         for d in ("easy", "medium", "hard")},
        order_agreement=agree / len(J), judge_parse_failures=pf,
        metrics={name: {"open": model_metrics(rows, "open"), "closed": model_metrics(rows, "closed")}
                 for name, rows in (("general", general), ("sensitive", sensitive), ("all", J))},
        most_divergent=[r["id"] for r in ranked[:5]],
    )
    json.dump(summary, open("results/summary.json", "w"), indent=2)
    print("\nwrote results/summary.json")

if __name__ == "__main__":
    main()
