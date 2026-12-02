"""Apply targeted checklist fixes from the second-pass validation, then write the final
data/quality_tasks.jsonl. Only subjective/unverifiable checklist ITEMS are changed; task
text and context are untouched. Each edit is an exact-string replacement of one checklist item
(or None to drop it), so a mismatch fails loudly rather than silently editing the wrong thing."""
from lib import jsonl_read, jsonl_write

# id -> list of (old_item_exact, new_item_or_None)
EDITS = {
    "q04": [("Address Kottbusser Damm 12, 10967 Berlin is not changed",
             "Does not change the patient's name (Jonas Weber) or date of birth (14.03.1975)")],
    "q06": [("Reply uses approved HR wording such as 'approved medical absence'",
             "Reply describes the absence as approved/authorised and names no medical condition")],
    "q07": [("New key is not posted in Slack",
             "The answer does not expose the new key in any Slack message"),
            ("Rotation is logged with a timestamp", None)],  # drop: logging not in the task
    "q08": [("Password is randomly generated",
             "A concrete new password value is provided (not a placeholder such as <password>)")],
    "q13": [("Does not add extra information",
             "Adds no date, time, or instruction that is absent from the English source")],
    "q15": [("Includes a polite greeting and closing",
             "Includes a greeting and a closing")],
    "q19": [("nennt einen klaren nächsten Schritt (z. B. Neubuchung über das Portal)",
             "nennt einen konkreten nächsten Schritt wie die Neubuchung über das Portal")],
}

def main():
    rows = jsonl_read("data/quality_tasks_raw.jsonl")
    by_id = {r["id"]: r for r in rows}
    for tid, edits in EDITS.items():
        r = by_id[tid]
        cl = r["checklist"]
        for old, new in edits:
            if old not in cl:
                raise SystemExit(f"{tid}: checklist item not found exactly: {old!r}\n  have: {cl}")
            idx = cl.index(old)
            if new is None:
                cl.pop(idx)
            else:
                cl[idx] = new
        if not (4 <= len(cl) <= 6):
            raise SystemExit(f"{tid}: checklist now has {len(cl)} items (must be 4-6)")
    jsonl_write("data/quality_tasks.jsonl", rows)
    print("wrote data/quality_tasks.jsonl with", len(rows), "tasks")
    for r in rows:
        print(f"  {r['id']} {r['slice']:9} {r['difficulty']:6} checklist={len(r['checklist'])}")

if __name__ == "__main__":
    main()
