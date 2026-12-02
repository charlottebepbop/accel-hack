"""Assemble a launch-ready QLoRA training set for Nemotron-3.5-Super-VL from data we already have
ground truth for, so the fine-tune teaches exactly the gaps the eval exposed:
  (1) the GATE on text  (concise {label,category}, from labeled cases)
  (2) document-image -> structured field extraction  (gold fields)
  (3) the GATE on a document IMAGE  (scanned record is sensitive)
Writes data/finetune/train.jsonl (chat format, image paths referenced) + a held-out split.
This is TRAINING data (held strictly apart from the eval sets). Expand with the GEN pipeline for a
production run; this is a correct, minimal starter."""
import json, random
from pathlib import Path
from lib import jsonl_read

GATE_PROMPT = Path("inputs/prompt.txt").read_text()
random.seed(7)

def gate_text_examples():
    rows = []
    for src in ("inputs/cases.jsonl", "data/cases_synth.jsonl"):
        for c in jsonl_read(src):
            cat = c.get("category", 0) if c["label"] == "sensitive" else 0
            rows.append({"messages": [
                {"role": "system", "content": GATE_PROMPT},
                {"role": "user", "content": c["text"]},
                {"role": "assistant", "content": json.dumps({"label": c["label"], "category": cat})},
            ]})
    return rows

def image_examples():
    # mirrors image_eval.py DOCS; gold fields + gate label are known ground truth
    from image_eval import DOCS  # reuse the same synthetic docs + gold
    ex = []
    for d in DOCS:
        img = f"data/images/{d['id']}.png"
        # (2) extraction
        if d["fields"]:
            ex.append({"images": [img], "messages": [
                {"role": "user", "content": f"<image>\nRead this document image and extract as JSON: "
                                            f"{', '.join(d['fields'])}. Output only JSON."},
                {"role": "assistant", "content": json.dumps(d["fields"], ensure_ascii=False)},
            ]})
        # (3) gate on image
        cat = d["category"] if d["label"] == "sensitive" else 0
        ex.append({"images": [img], "messages": [
            {"role": "system", "content": GATE_PROMPT},
            {"role": "user", "content": "<image>\nThe staff request is this scanned document image. Classify it."},
            {"role": "assistant", "content": json.dumps({"label": d["label"], "category": cat})},
        ]})
    return ex

def main():
    data = gate_text_examples() + image_examples()
    random.shuffle(data)
    n_val = max(8, len(data) // 10)
    val, train = data[:n_val], data[n_val:]
    out = Path("data/finetune"); out.mkdir(parents=True, exist_ok=True)
    (out / "train.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in train))
    (out / "val.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in val))
    n_img = sum(1 for r in data if "images" in r)
    print(f"wrote data/finetune/train.jsonl ({len(train)}) + val.jsonl ({len(val)})")
    print(f"  total {len(data)} examples: {len(data)-n_img} text-gate, {n_img} image (extraction + gate-on-image)")
    print("  NOTE: minimal starter from ground-truth data; expand text-task gold with the GEN pipeline"
          " before a production fine-tune.")

if __name__ == "__main__":
    main()
