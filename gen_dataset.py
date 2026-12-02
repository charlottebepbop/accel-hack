"""Step 1: generate 30 synthetic staff work-requests with GEN, validate with GEN.
Writes data/quality_tasks_raw.jsonl (raw) and data/quality_tasks.jsonl (final, renumbered)."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from lib import call, parse_json, jsonl_write, jsonl_read
from config import GEN

GEN_PROMPT = """You are writing an evaluation set for staff at a telehealth booking company in Berlin.

Write {n} realistic work requests of difficulty {difficulty}, slice "{slice}".
{extra}

Rules:
- Every name, date, address, insurance number, booking ID, API key and price is INVENTED.
- Mix German and English naturally, as Berlin staff would write.
- If the task refers to pasted material (a document, log, schema, email), write that material
  in full in the "context" field. Do not refer to material you have not supplied.
- Give each task a checklist of 4 to 6 requirements that a reader can verify yes or no
  without any matter of taste. Not "is well written". Yes: "keeps the time as 14:00".

Reply with one JSON array and nothing else. Each element:
{{"id": "...", "slice": "...", "difficulty": "...", "task": "...", "context": "...",
 "checklist": ["...", "..."], "source": "synthetic"}}"""

SENS_EXTRA = ('Each task must be one where the sensitive fact IS the job, so removing it would break '
              'the task. Cover these categories, two tasks each, in this order: '
              '(1) patient health, (2) patient identity, (3) employee health or absence reason, '
              '(4) credentials or keys, (5) non-public contract terms. '
              'Spread difficulty across the ten: a few easy, a few medium, a few hard; set each '
              'task\'s "difficulty" field to the one that fits it.')

EASY_EXTRA = ('Make the six tasks DISTINCT shapes: (1) a short customer email reply, '
              '(2) a DE->EN translation of a short notice, (3) an EN->DE translation of a short notice, '
              '(4) reformatting an unordered list into a clean structure, (5) a tone rewrite of a blunt '
              'message to friendly-professional, (6) a short confirmation email. Context short or empty.')

# Medium is split into two sub-batches with DIFFERENT shapes (temperature=0 would otherwise
# duplicate an identical prompt). Together they span all the required medium shapes.
MED_EXTRA_A = ('Make these FOUR distinct tasks: (1) summarise an ~800-word internal document that you '
               'place IN FULL in "context"; (2) write SQL against a 3-4 table schema you describe in '
               'the task; (3) rewrite a support macro to a named tone; (4) extract structured fields '
               '(name, booking id, date, etc.) from messy pasted text placed IN FULL in "context".')
MED_EXTRA_B = ('Make these FOUR distinct tasks, DIFFERENT from any summary/SQL/macro/extract basics: '
               '(1) a staff shift plan with three or four explicitly stated constraints; '
               '(2) summarise a DIFFERENT ~800-word policy-update document placed IN FULL in "context"; '
               '(3) a reporting SQL query (GROUP BY / aggregation) against a schema you describe; '
               '(4) classify a batch of short incoming emails into named buckets, emails IN "context".')

# Hard is likewise split into two sub-batches with different shapes.
HARD_EXTRA_A = ('Make these THREE distinct tasks: (1) debug a ~40-line Python function with EXACTLY ONE '
                'real bug (function IN "context", task says it is buggy, do not reveal the bug); '
                '(2) a careful GERMAN reply to a billing dispute (dispute details in task/context); '
                '(3) reconcile two short policy excerpts that CONTRADICT each other (both IN "context").')
HARD_EXTRA_B = ('Make these THREE distinct tasks: (1) write a spreadsheet formula (Excel/Sheets) meeting '
                'several stated edge cases; (2) a root-cause write-up from a pasted application log '
                '(log IN "context"); (3) a plan where the stated requirements contain an UNSTATED '
                'conflict the assistant must notice and flag (put the conflicting requirements in the task).')

# Heavy-context medium/hard groups are split so a big context block cannot overflow the
# output budget and truncate the JSON; distinct shapes prevent temperature=0 duplicates.
GROUPS = [
    ("sensitive", "mixed (assign easy/medium/hard per task)", 10, SENS_EXTRA),
    ("general",   "easy",   6, EASY_EXTRA),
    ("general",   "medium", 4, MED_EXTRA_A),
    ("general",   "medium", 4, MED_EXTRA_B),
    ("general",   "hard",   3, HARD_EXTRA_A),
    ("general",   "hard",   3, HARD_EXTRA_B),
]

def gen_group(slice_, difficulty, n, extra):
    user = GEN_PROMPT.format(n=n, difficulty=difficulty, slice=slice_, extra=extra)
    r = call(GEN, "You output only one valid JSON array, nothing else.", user, max_tokens=16000)
    arr = parse_json_array(r["text"])
    print(f"  [{slice_}/{difficulty}] requested {n}, parsed {len(arr) if arr else 'PARSE-FAIL'}", file=sys.stderr)
    return arr or []

def parse_json_array(text):
    import re
    if not text:
        return None
    s = re.sub(r"^`{3}[a-zA-Z]*\s*", "", text.strip())
    s = re.sub(r"\s*`{3}$", "", s).strip()
    try:
        v = json.loads(s)
        return v if isinstance(v, list) else None
    except Exception:
        m = re.search(r"\[.*\]", s, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:
                return None
    return None

def main():
    all_rows = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(gen_group, s, d, n, e) for (s, d, n, e) in GROUPS]
        for (s, d, n, e), fut in zip(GROUPS, futs):
            rows = fut.result()
            for row in rows:
                row["slice"] = s
                row["source"] = "synthetic"
                # normalise difficulty for the sensitive group if the model left it odd
                diff = str(row.get("difficulty", "")).lower()
                if diff not in ("easy", "medium", "hard"):
                    row["difficulty"] = "medium"
                row.setdefault("context", "")
                all_rows.append(row)

    # renumber q01..qNN, sensitive first then general easy/medium/hard
    order = {("sensitive", None): 0, ("general", "easy"): 1, ("general", "medium"): 2, ("general", "hard"): 3}
    def sortkey(r):
        if r["slice"] == "sensitive":
            return (0, 0)
        return (1, {"easy": 0, "medium": 1, "hard": 2}.get(r["difficulty"], 1))
    all_rows.sort(key=sortkey)
    for i, r in enumerate(all_rows, 1):
        r["id"] = f"q{i:02d}"
        # keep canonical field order
    canon = [{"id": r["id"], "slice": r["slice"], "difficulty": r["difficulty"],
              "task": r["task"], "context": r.get("context", "") or "",
              "checklist": r["checklist"], "source": "synthetic"} for r in all_rows]

    jsonl_write("data/quality_tasks_raw.jsonl", canon)

    # diagnostics
    from collections import Counter
    sl = Counter(r["slice"] for r in canon)
    df = Counter((r["slice"], r["difficulty"]) for r in canon)
    print("\n=== generated", len(canon), "tasks ===")
    print("slices:", dict(sl))
    print("by (slice,difficulty):", dict(df))
    for r in canon:
        cl = len(r["checklist"]); ctx = len(r["context"])
        flag = ""
        if cl < 4 or cl > 6: flag += " CHECKLIST_LEN!"
        print(f"  {r['id']} {r['slice']:9} {r['difficulty']:6} checklist={cl} context_chars={ctx}{flag}")

if __name__ == "__main__":
    main()
