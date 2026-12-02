"""Judge the image-input variant on the subset with the SAME 3-judge panel, and compare to the
text run. Comparisons:
  (A) Claude (text)        vs Nemotron-VL (image)   -> does imaging close the gap with Claude?
  (B) Nemotron-VL (text)   vs Nemotron-VL (image)   -> head-to-head: does imaging help Nemotron?
Also prints checklist pass rate for text vs image, and the existing Claude-vs-Nemotron(text) numbers
restricted to the same subset. Winner 'open' = the image variant; 'closed' = the text opponent."""
import json
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from lib import jsonl_read, jsonl_write
from config import CONTESTANTS
from run_panel import judge_pair_panel

M_CLAUDE = CONTESTANTS["claude"]["model"]
M_NEMO = CONTESTANTS["nemotron-vl"]["model"]

def wr(rows):
    o = sum(1 for r in rows if r["winner"] == "open")   # image
    c = sum(1 for r in rows if r["winner"] == "closed")  # text opponent
    t = sum(1 for r in rows if r["winner"] == "tie")
    dec = o + c
    return dict(image=o, text=c, tie=t, n=len(rows), image_wr=(o / dec if dec else None))

def fmt(b, text_label):
    w = f"{b['image_wr']*100:.0f}%" if b["image_wr"] is not None else "n/a"
    return f"image {b['image']:2} / {text_label} {b['text']:2} / tie {b['tie']:2}  image-win%(excl ties)={w}"

def main():
    tasks = {t["id"]: t for t in jsonl_read("data/quality_tasks.jsonl")}
    sub = set(json.load(open("results/image_subset_ids.json")))
    txt = {}
    for a in jsonl_read("results/answers.jsonl"):
        txt.setdefault(a["id"], {})[a["model"]] = a["text"]
    img = {a["id"]: a["text"] for a in jsonl_read("results/answers_image.jsonl")}
    sub = [i for i in sub if i in img]  # only tasks we actually imaged

    def judgeA(tid):  # Claude(text) closed vs Nemotron image open
        r = judge_pair_panel(tasks[tid], open_text=img[tid], closed_text=txt[tid][M_CLAUDE])
        r.update(id=tid, slice=tasks[tid]["slice"], difficulty=tasks[tid]["difficulty"], comp="claude_text_vs_nemo_image")
        return r
    def judgeB(tid):  # Nemotron text closed vs Nemotron image open
        r = judge_pair_panel(tasks[tid], open_text=img[tid], closed_text=txt[tid][M_NEMO])
        r.update(id=tid, slice=tasks[tid]["slice"], difficulty=tasks[tid]["difficulty"], comp="nemo_text_vs_nemo_image")
        return r

    with ThreadPoolExecutor(max_workers=8) as ex:
        A = list(ex.map(judgeA, sub))
        B = list(ex.map(judgeB, sub))
    jsonl_write("results/panel_image.jsonl", A + B)

    def block(rows, text_label, title):
        print("=" * 76); print(title); print("=" * 76)
        gen = [r for r in rows if r["slice"] == "general"]; sen = [r for r in rows if r["slice"] == "sensitive"]
        print("  ALL      :", fmt(wr(rows), text_label))
        print("  GENERAL  :", fmt(wr(gen), text_label))
        print("  SENSITIVE:", fmt(wr(sen), text_label))
        # checklist: open=image, closed=text opponent
        def chk(rs, side): return sum(r[side]["checklist_rate"] for r in rs) / len(rs) * 100 if rs else 0
        print(f"  checklist pass rate: image {chk(rows,'open'):.1f}%  |  {text_label} {chk(rows,'closed'):.1f}%")
        print()

    block(A, "claude-text", "(A) Claude (text)  vs  Nemotron-VL (IMAGE)   [image=open]")
    block(B, "nemo-text", "(B) Nemotron-VL (text)  vs  Nemotron-VL (IMAGE)   [image=open]")

    # existing Claude vs Nemotron(text) on the SAME subset, for reference
    panel = [r for r in jsonl_read("results/panel.jsonl")
             if r["comparison"] == "claude-vs-nemotron-vl" and r["id"] in set(sub)]
    o = sum(1 for r in panel if r["winner"] == "open"); c = sum(1 for r in panel if r["winner"] == "closed")
    t = sum(1 for r in panel if r["winner"] == "tie")
    print("=" * 76)
    print("REFERENCE: existing Claude vs Nemotron-VL (TEXT) on the same subset")
    print("=" * 76)
    print(f"  Claude {c} / nemo-text {o} / tie {t}  (n={len(panel)})  Claude-win%(excl ties)="
          f"{c/(c+o)*100:.0f}%" if (c+o) else "n/a")

if __name__ == "__main__":
    main()
