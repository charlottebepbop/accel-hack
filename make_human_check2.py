"""STOP 2 from the panel run: 6 blind pairs (2 sensitive, 2 general-medium, 2 general-hard),
Claude vs gpt-oss, models hidden and A/B randomised. Hidden key + panel verdict -> key file."""
import json, random
from lib import jsonl_read
from config import CONTESTANTS

random.seed(20261202)
COMP = "claude-vs-gpt-oss"
OPEN_LBL = "gpt-oss"

def main():
    tasks = {t["id"]: t for t in jsonl_read("data/quality_tasks.jsonl")}
    ans = jsonl_read("results/answers.jsonl")
    txt = {}
    for a in ans:
        txt.setdefault(a["id"], {})[a["model"]] = a["text"]
    panel = {r["id"]: r for r in jsonl_read("results/panel.jsonl") if r["comparison"] == COMP}
    m_open = CONTESTANTS[OPEN_LBL]["model"]
    m_closed = CONTESTANTS["claude"]["model"]

    def pool(slice_, diff):
        cand = [i for i, t in tasks.items() if t["slice"] == slice_ and t["difficulty"] == diff]
        # prefer decisive panel verdicts so the human-vs-judge check is meaningful
        cand.sort(key=lambda i: 0 if panel[i]["winner"] != "tie" else 1)
        return cand

    chosen = (random.sample(pool("sensitive", "medium"), 1) + random.sample(pool("sensitive", "hard"), 1)
              + pool("general", "medium")[:2] + pool("general", "hard")[:2])

    md = ["# STOP 2 — human spot check (blind), 100-task panel run\n",
          "For each pair read the task, context and checklist, then pick the better answer: **A**, **B**, or **tie**. "
          "You do not know which model wrote which. Write your pick under each pair.\n"]
    key = []
    for n, tid in enumerate(chosen, 1):
        t = tasks[tid]
        open_is_a = random.random() < 0.5
        a_model = m_open if open_is_a else m_closed
        b_model = m_closed if open_is_a else m_open
        a_text, b_text = txt[tid][a_model], txt[tid][b_model]
        checklist = "\n".join(f"- {c}" for c in t["checklist"])
        md += [f"\n---\n\n## Pair {n}  _(slice: {t['slice']}, difficulty: {t['difficulty']})_\n",
               f"**Task:** {t['task']}\n"]
        if (t.get("context") or "").strip():
            md.append(f"\n**Context:**\n\n```\n{t['context']}\n```\n")
        md += [f"\n**Checklist:**\n{checklist}\n",
               f"\n**Answer A:**\n\n{a_text}\n",
               f"\n**Answer B:**\n\n{b_text}\n",
               "\n**Your pick (A / B / tie):** ______\n"]
        pw = panel[tid]["winner"]
        letter = ("A" if open_is_a else "B") if pw == "open" else \
                 ("B" if open_is_a else "A") if pw == "closed" else "tie"
        key.append({"pair": n, "id": tid, "slice": t["slice"], "difficulty": t["difficulty"],
                    "A_model": "gpt-oss" if a_model == m_open else "claude",
                    "panel_winner": pw, "panel_winner_letter": letter})

    open("data/human_check.md", "w").write("\n".join(md))
    json.dump(key, open("results/human_check_key.json", "w"), indent=2)
    print("wrote data/human_check.md (6 pairs) + results/human_check_key.json")
    for k in key:
        print(f"  pair {k['pair']} {k['id']} {k['slice']}/{k['difficulty']} A={k['A_model']:8} panel->{k['panel_winner_letter']}")

if __name__ == "__main__":
    main()
