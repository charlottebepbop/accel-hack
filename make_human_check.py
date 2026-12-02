"""Step 3.3 (STOP 2): write 6 blind pairs for the human to judge: 2 sensitive, 2 medium, 2 hard.
Models hidden, A/B order randomised. Randomisation + the judge's own verdict go in a SEPARATE
key file the human does not see (results/human_check_key.json)."""
import json, random
from lib import jsonl_read
from config import OPEN, CLOSED

random.seed(20260602)  # reproducible randomisation, recorded here

def pick(tasks):
    sens = [t for t in tasks if t["slice"] == "sensitive"]
    med  = [t for t in tasks if t["slice"] == "general" and t["difficulty"] == "medium"]
    hard = [t for t in tasks if t["slice"] == "general" and t["difficulty"] == "hard"]
    chosen = (random.sample(sens, 2) + random.sample(med, 2) + random.sample(hard, 2))
    return chosen

def main():
    tasks = jsonl_read("data/quality_tasks.jsonl")
    ans = jsonl_read("results/answers.jsonl")
    txt = {}
    for a in ans:
        txt.setdefault(a["id"], {})[a["model"]] = a["text"]
    judged = {r["id"]: r for r in jsonl_read("results/judgements.jsonl")}

    chosen = pick(tasks)
    md = ["# STOP 2 — human spot check (blind)\n",
          "For each pair, read the task, context and checklist, then decide which answer is better: "
          "**A**, **B**, or **tie**. You do not know which model wrote which. Write your pick under each pair.\n"]
    key = []
    for n, t in enumerate(chosen, 1):
        # randomise which model is A
        open_is_a = random.random() < 0.5
        a_model = OPEN if open_is_a else CLOSED
        b_model = CLOSED if open_is_a else OPEN
        a_text = txt[t["id"]][a_model]
        b_text = txt[t["id"]][b_model]
        checklist = "\n".join(f"- {c}" for c in t["checklist"])
        md.append(f"\n---\n\n## Pair {n}  _(slice: {t['slice']}, difficulty: {t['difficulty']})_\n")
        md.append(f"**Task:** {t['task']}\n")
        if (t.get('context') or '').strip():
            md.append(f"\n**Context:**\n\n```\n{t['context']}\n```\n")
        md.append(f"\n**Checklist:**\n{checklist}\n")
        md.append(f"\n**Answer A:**\n\n{a_text}\n")
        md.append(f"\n**Answer B:**\n\n{b_text}\n")
        md.append(f"\n**Your pick (A / B / tie):** ______\n")

        # map the judge's model-winner to this pair's A/B labelling
        jw = judged.get(t["id"], {}).get("winner", "tie")
        if jw == "open":
            judge_letter = "A" if open_is_a else "B"
        elif jw == "closed":
            judge_letter = "B" if open_is_a else "A"
        else:
            judge_letter = "tie"
        key.append({"pair": n, "id": t["id"], "slice": t["slice"], "difficulty": t["difficulty"],
                    "A_model": a_model, "B_model": b_model,
                    "judge_winner_model": jw, "judge_winner_letter": judge_letter})

    open("data/human_check.md", "w").write("\n".join(md))
    json.dump(key, open("results/human_check_key.json", "w"), indent=2, ensure_ascii=False)
    print("wrote data/human_check.md (6 blind pairs) and results/human_check_key.json (hidden)")
    for k in key:
        print(f"  pair {k['pair']} {k['id']:4} {k['slice']:9} {k['difficulty']:6} "
              f"A={k['A_model'].split('/')[-1]:18} judge->{k['judge_winner_letter']}")

if __name__ == "__main__":
    main()
