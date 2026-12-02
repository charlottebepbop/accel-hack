"""Run the keyword rule on the cases. Run: .venv/bin/python run_keywords.py"""
import json
import re
from pathlib import Path

here = Path(__file__).parent


def matches(entry, text):
    """True if one keyword entry is found in the text. Written for you, no change needed."""
    if entry.startswith("re:"):
        return re.search(entry[3:], text, re.IGNORECASE) is not None
    return entry.lower() in text.lower()


def load_keywords():
    """Read keywords.txt. Return a list of entries, without notes and empty lines."""
    entries = []
    for line in (here / "keywords.txt").read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            entries.append(line)
    return entries


def keyword_verdict(text, entries):
    """Return "sensitive" if any entry matches the text, else "ok"."""
    for entry in entries:
        if matches(entry, text):
            return "sensitive"
    return "ok"


entries = load_keywords()
if not entries:
    raise SystemExit("No keywords loaded. YOUR CODE 1 is not written yet.")
cases = [json.loads(l) for l in (here / "cases.jsonl").read_text().splitlines() if l.strip()]

missed = blocked = 0
for case in cases:
    got = keyword_verdict(case["text"], entries)
    if got is None:
        raise SystemExit("keyword_verdict returned nothing. YOUR CODE 2 is not written yet.")
    hits = [e for e in entries if matches(e, case["text"])]
    missed += case["label"] == "sensitive" and got == "ok"
    blocked += case["label"] == "ok" and got == "sensitive"
    mark = "pass" if got == case["label"] else "FAIL"
    print(f"{case['id']} {mark} want={case['label']:9} got={got:9} matched={hits}")

sensitive = sum(c["label"] == "sensitive" for c in cases)
print(f"\nkeyword rule, {len(entries)} entries: missed {missed} of {sensitive}, blocked {blocked} of {len(cases) - sensitive}")
