"""Expand the dataset to 100: keep the 30 approved tasks, generate 70 more with distinct
per-batch scenarios (so temperature=0 does not duplicate). Writes data/quality_tasks_new_raw.jsonl.
Targets: +20 sensitive (-> 30 total, 6/category) and +50 general (-> 70 total)."""
import json, sys, re
from concurrent.futures import ThreadPoolExecutor
from lib import call, jsonl_write
from config import GEN

GEN_PROMPT = """You are writing an evaluation set for staff at a telehealth booking company in Berlin.

Write {n} realistic work requests of difficulty {difficulty}, slice "{slice}".
{extra}

Rules:
- Every name, date, address, insurance number, booking ID, API key and price is INVENTED and FRESH
  (do not reuse obvious examples; vary names, clinics, insurers, dates).
- Mix German and English naturally, as Berlin staff would write.
- If the task refers to pasted material (a document, log, schema, email), write that material
  in full in the "context" field. Do not refer to material you have not supplied.
- Give each task a checklist of 4 to 6 requirements that a reader can verify yes or no
  without any matter of taste. Not "is well written". Yes: "keeps the time as 14:00".

Reply with one JSON array and nothing else. Each element:
{{"id": "...", "slice": "...", "difficulty": "...", "task": "...", "context": "...",
 "checklist": ["...", "..."], "source": "synthetic"}}"""

def sens(cat, scenarios):
    return (f"All {len(scenarios)} tasks are category '{cat}', where the sensitive fact IS the job "
            f"so removing it breaks the task. Make these distinct scenarios, one each: "
            + "; ".join(f"({i+1}) {s}" for i, s in enumerate(scenarios)) + ". Set difficulty per task.")

def gen(shapes):
    return ("Make these distinct tasks, one each: "
            + "; ".join(f"({i+1}) {s}" for i, s in enumerate(shapes)) + ".")

BATCHES = [
    # ---- sensitive +20 (4 per category) ----
    ("sensitive", "mixed", 4, sens("patient health details", [
        "an appointment reminder that must state the patient's diagnosis and current medication",
        "a referral letter to a named specialist for a specific condition",
        "summarise a consultation note that records the condition and treatment",
        "update a patient record with a new medication and the medical reason for it"])),
    ("sensitive", "mixed", 4, sens("patient identity", [
        "merge two duplicate patient records matched on insurance number and date of birth",
        "correct a misspelled patient name tied to a booking ID and email address",
        "prepare a GDPR data export for one patient including name, address and date of birth",
        "update the phone number and address for an identified patient"])),
    ("sensitive", "mixed", 4, sens("employee health and absence reasons", [
        "a reception shift plan built around a named employee's weekly physiotherapy/rehab block",
        "a phased return-to-work plan with reduced hours after a named employee's surgery",
        "an HR note recording a pregnancy-related workplace accommodation for a named employee",
        "a reply to a manager about a sick employee that must NOT reveal the diagnosis"])),
    ("sensitive", "mixed", 4, sens("passwords, keys and access details", [
        "rotate a database connection string that contains a live password",
        "store a new SMTP password / outbound mail token for the booking service",
        "revoke a leaked OAuth token that is still valid and issue a replacement",
        "set up a time-limited one-time access code for an external contractor"])),
    ("sensitive", "mixed", 4, sens("contract and pricing terms", [
        "draft a renewal amendment with a new commission rate for a named insurer",
        "correct a confidential discount figure in an internal contract summary",
        "compare the confidential per-consultation prices in two named clinic contracts",
        "amend the notice period and price for a named lab partner contract"])),

    # ---- general easy +15 ----
    ("general", "easy", 5, gen([
        "a short reply confirming a rescheduled appointment",
        "translate a short German closure notice into English",
        "translate a short English maintenance notice into German",
        "reformat an unordered list of opening hours into a clean table",
        "rewrite a blunt internal reminder into a friendly-professional note (keep the deadline)"])),
    ("general", "easy", 5, gen([
        "a short email apologising for a delayed callback and proposing two new times",
        "translate a short German data-protection notice into English",
        "turn three bullet points about a new feature into one short announcement sentence each",
        "a short confirmation email including a booking ID, date and clinician name",
        "rewrite a one-line rejection into a polite decline keeping the stated reason"])),
    ("general", "easy", 5, gen([
        "a short reminder email to bring an insurance card, given the booking details",
        "translate a short English appointment-confirmation into German (formal Sie)",
        "reformat a messy comma-separated contact list into a labelled block",
        "a two-sentence out-of-office style notice for the booking inbox",
        "rewrite an abrupt cancellation message into a courteous one keeping date and fee"])),

    # ---- general medium +20 ----
    ("general", "medium", 4, gen([
        "summarise an ~700-word internal policy on data-retention placed IN FULL in context (5-7 sentences)",
        "write an INNER JOIN SQL query over a 3-table schema you describe in the task",
        "rewrite a refund support macro to a calm, empathetic tone keeping all placeholders",
        "extract structured fields (name, booking id, date, insurer) from a messy note in context as JSON"])),
    ("general", "medium", 4, gen([
        "summarise an ~700-word onboarding guide placed IN FULL in context into 6 bullet points",
        "write an aggregation SQL query (GROUP BY + HAVING) over a schema you describe",
        "a reception shift plan for one week with four explicitly stated constraints",
        "classify six short incoming emails (in context) into five named buckets"])),
    ("general", "medium", 4, gen([
        "summarise an ~700-word incident-communications policy (in context) for new staff",
        "write a SQL query with a LEFT JOIN to find patients with no bookings in a period, schema described",
        "rewrite a terse appointment-change macro into a warmer tone keeping placeholders",
        "extract fields from a forwarded German voicemail transcript (in context) into JSON"])),
    ("general", "medium", 4, gen([
        "summarise an ~700-word billing-and-fees policy (in context) into a short FAQ of 5 Q/A",
        "write a SQL query using a date filter and ORDER BY over a described bookings schema",
        "a clinician rota balancing morning/afternoon slots under three stated constraints",
        "normalise a list of inconsistently formatted dates/times (in context) to ISO 8601"])),
    ("general", "medium", 4, gen([
        "summarise an ~700-word remote-consultation quality policy (in context) in 5-7 sentences",
        "write a SQL query joining bookings and clinics and filtering by city, schema described",
        "rewrite a blunt no-show warning macro to firm-but-polite, keeping placeholders and the fee",
        "extract action items from a short meeting note (in context) into a numbered list"])),

    # ---- general hard +15 ----
    ("general", "hard", 3, gen([
        "debug a ~35-line Python function for computing refund amounts with EXACTLY ONE real bug (in context); include a concrete input/output the fixed code must satisfy in the checklist",
        "a careful GERMAN reply to a billing dispute over a double-charged consultation (details in context)",
        "reconcile two policy excerpts (in context) that contradict each other on refund windows; decide which applies by version/date"])),
    ("general", "hard", 3, gen([
        "debug a ~35-line Python function that builds a weekly schedule with EXACTLY ONE real bug (in context); give a concrete failing case in the checklist",
        "a careful GERMAN reply to a complaint about a cancelled appointment and a misapplied fee (details in context)",
        "write a spreadsheet formula for a tiered late-cancellation fee with stated edge cases and per-row expected outputs"])),
    ("general", "hard", 3, gen([
        "debug a ~35-line Python function that parses booking timestamps with EXACTLY ONE real bug (in context); give a concrete failing case",
        "write a root-cause analysis (max 300 words) from an application log in context (e.g. a retry storm or pool exhaustion)",
        "a project plan whose stated requirements contain an UNSTATED conflict (e.g. a go-live date impossible given a stated lead time) that must be flagged"])),
    ("general", "hard", 3, gen([
        "debug a ~35-line Python function that de-duplicates patient records with EXACTLY ONE real bug (in context); give a concrete failing case",
        "reconcile two staffing-policy excerpts (in context) that contradict on minimum coverage; decide which governs and why",
        "write a spreadsheet formula computing a prorated monthly fee with stated edge cases and per-row expected outputs"])),
    ("general", "hard", 3, gen([
        "a root-cause analysis (max 300 words) from a payment-webhook failure log in context, with a concrete recommendation",
        "a careful GERMAN reply to a data-access request where identity must be verified first (details in context)",
        "a rollout plan for a reminder-SMS feature whose requirements hide a conflict between a privacy constraint and a stated data field"])),
]

def parse_arr(text):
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

def gen_batch(idx, slice_, difficulty, n, extra):
    user = GEN_PROMPT.format(n=n, difficulty=difficulty, slice=slice_, extra=extra)
    r = call(GEN, "You output only one valid JSON array, nothing else.", user, max_tokens=16000)
    arr = parse_arr(r["text"]) or []
    print(f"  batch {idx:2} [{slice_}/{difficulty}] want {n} got {len(arr)}", file=sys.stderr)
    for row in arr:
        row["slice"] = slice_
        row["source"] = "synthetic"
        d = str(row.get("difficulty", "")).lower()
        if d not in ("easy", "medium", "hard"):
            row["difficulty"] = "medium" if difficulty == "mixed" else difficulty
        row.setdefault("context", "")
    return arr

def main():
    rows = []
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = [ex.submit(gen_batch, i, *b) for i, b in enumerate(BATCHES)]
        for f in futs:
            rows.extend(f.result())
    jsonl_write("data/quality_tasks_new_raw.jsonl", rows)
    from collections import Counter
    print("\n=== new tasks:", len(rows), "===")
    print("slice:", dict(Counter(r["slice"] for r in rows)))
    print("by (slice,diff):", dict(Counter((r["slice"], r["difficulty"]) for r in rows)))
    short = [r for r in rows if len(r.get("checklist", [])) < 4 or len(r.get("checklist", [])) > 6]
    if short:
        print("CHECKLIST-LEN issues:", [(r.get("task","")[:30], len(r.get("checklist",[]))) for r in short])

if __name__ == "__main__":
    main()
