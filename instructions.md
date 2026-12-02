# Validate the routing premise — self-contained agent brief

**You are an autonomous coding agent. Work through this file top to bottom. Stop only at the two STOP points.**

## The product

A **sensitivity gate** for a telehealth booking service in Berlin. Staff requests to an AI assistant hit the gate first; it labels each `sensitive` or `ok`. Sensitive requests are answered by an **open model** hosted on Nebius Token Factory in the EU. Everything else goes to a **closed model** (Claude). Every request is logged for compliance.

## The question you are answering

> Does the closed model actually outperform the open model on this company's work?
> If it does not, there is nothing worth routing, and everything should run on the open model.

This is Phase 1. Phase 2 (gate accuracy) is at the end and is optional.

| Outcome | What it means for the product |
|---|---|
| Claude clearly better on general work | Routing is justified. The gate buys privacy on the sensitive slice at a bounded quality cost. |
| The two are comparable | The quality argument collapses. The product is still real, but its value is the audit log and enforcement, not the model split. Say so plainly. |
| Claude much better on the sensitive slice too | Routing has a real cost. Quantify it — a judge will ask what staff lose. |

The best honest outcome is **Claude wins on hard general work, and the two are close on the sensitive slice**: the gate protects data without degrading the work that matters.

## Rules that do not bend

1. **Never tune either model's prompt to change the outcome.** Both get the identical neutral system prompt.
2. **Neither contestant generates the dataset or judges it.** Those are third models.
3. **Write the decision rule into `report.md` before running step 3.** Never pick a threshold after seeing results.
4. **Report results that kill the premise.** A finding that sinks the routing story at 11:30 is worth far more than a clean table that collapses on stage.
5. **Synthetic data only.** Every name, number, address and key is invented. No real personal data in any prompt.
6. **Do not edit anything in `inputs/`.** Write only to `data/`, `results/` and `report.md`.
7. **Never report a retry chain as a model's latency.** Retry explicitly and time each attempt.

---

# Step 0 — Setup (5 min)

Expected layout. `.env` and `inputs/` already exist.

```
.env              NEBIUS_API_KEY=...  ANTHROPIC_API_KEY=...   (one line each, no spaces, no quotes)
inputs/           rules.md, prompt.txt, cases.jsonl, run_eval.py   (read-only)
run_eval2.py      gate harness, Phase 2 only
config.py         you create
lib.py            you create
data/             you create
results/          you create
report.md         the deliverable
```

```bash
mkdir -p data results inputs
pip install openai anthropic
```

## 0.0 What goes in `inputs/`

Download these from the team's Google Drive folder ("Accel Hack - Cracked Team") and drop them in `inputs/`. Do not edit any of them.

| File | Needed for | Why |
|---|---|---|
| `rules.md` | **Phase 1 (required)** | Defines the five sensitive categories. The dataset generator needs it to build the sensitive slice. |
| `cases.jsonl` | Phase 2 | The original 20 classification cases. |
| `prompt.txt` | Phase 2 | The gate's system prompt. Frozen. |
| `run_eval.py` | reference only | The original harness. Superseded by `run_eval2.py`; read it if you want, do not run it. |
| `run_keywords.py`, `keywords-v3.txt` | Phase 2, optional | The keyword baseline. `run_keywords.py` hard-codes the filename `keywords.txt`, so copy `keywords-v3.txt` to `inputs/keywords.txt` if you run it. |

**Phase 1 needs only `rules.md`.** If the other files are not to hand, start anyway.

## 0.1 Write `lib.py`

Shared helpers. Use these everywhere; do not reimplement them per script.

```python
import json, os, re, time
from pathlib import Path

def load_env(start=None):
    """Walk up from cwd for .env. Do NOT use `source .env` — the key values break shell parsing."""
    start = (start or Path.cwd()).resolve()
    for folder in [start, *start.parents]:
        f = folder / ".env"
        if f.exists():
            for line in f.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
            return f
    raise SystemExit(".env not found")

load_env()

from openai import OpenAI
import anthropic

NEBIUS = OpenAI(base_url="https://api.tokenfactory.nebius.com/v1/",
                api_key=os.environ["NEBIUS_API_KEY"], max_retries=0, timeout=90)
CLAUDE = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"], max_retries=0, timeout=90)

def call(model, system, user, max_tokens=4000, retries=2):
    """One logical call. Retries explicitly so each attempt is timed separately.
    Returns dict(text, in_tokens, out_tokens, latency_s, attempts)."""
    last_err = None
    for i in range(retries + 1):
        t0 = time.perf_counter()
        try:
            if model.startswith("claude"):
                r = CLAUDE.messages.create(model=model, max_tokens=max_tokens, temperature=0,
                                           system=system, messages=[{"role": "user", "content": user}])
                text = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
                return dict(text=text, in_tokens=r.usage.input_tokens, out_tokens=r.usage.output_tokens,
                            latency_s=round(time.perf_counter() - t0, 2), attempts=i + 1)
            r = NEBIUS.chat.completions.create(model=model, temperature=0, max_tokens=max_tokens,
                                               messages=[{"role": "system", "content": system},
                                                         {"role": "user", "content": user}])
            return dict(text=r.choices[0].message.content, in_tokens=r.usage.prompt_tokens,
                        out_tokens=r.usage.completion_tokens,
                        latency_s=round(time.perf_counter() - t0, 2), attempts=i + 1)
        except Exception as e:
            last_err = e
            if i < retries:
                time.sleep(min(2 ** i, 8))
    raise RuntimeError(f"{model} failed after {retries + 1} attempts: {last_err}")

def parse_json(text):
    """Parse a JSON object out of a reply that may be fenced or padded with prose."""
    if not text:
        return None
    s = re.sub(r"^`{3}[a-zA-Z]*\s*", "", text.strip())
    s = re.sub(r"\s*`{3}$", "", s).strip()
    try:
        return json.loads(s)
    except Exception:
        m = re.search(r"\{.*\}", s, re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:
                return None
    return None

SCRUB = re.compile(r"(as an ai\b|i'?m claude\b|i am claude\b|anthropic|openai|gpt-oss|as claude\b)", re.I)

def scrub(t):
    """Remove self-identification so the judge cannot tell who wrote an answer."""
    return SCRUB.sub("the assistant", t or "")

def jsonl_write(path, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))

def jsonl_read(path):
    return [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
```

## 0.2 Pick the third models

List what Nebius serves and choose a **generator** and a **judge** that are neither gpt-oss nor Claude — a large Qwen, DeepSeek or Llama. They may be the same model; if so, record that in the report.

```python
from lib import NEBIUS
for m in NEBIUS.models.list().data:
    print(m.id)
```

Write `config.py`:

```python
OPEN   = "openai/gpt-oss-120b"
CLOSED = "claude-sonnet-5-5"   # change if the hackathon credit covers a different model
GEN    = "<pick from the list>"
JUDGE  = "<pick from the list>"
PRICE  = {"openai/gpt-oss-120b": (0.15, 0.60)}   # USD per 1M tokens (in, out)
```

**Done when:** one short call to each of `OPEN`, `CLOSED`, `GEN`, `JUDGE` returns text.

---

# Step 1 — Build the synthetic dataset (35 min)

30 realistic staff tasks at `data/quality_tasks.jsonl`. These are **work requests**, not classification prompts. Do not reuse `inputs/cases.jsonl` — that tests classification, this tests output quality.

## Schema

| Field | Meaning |
|---|---|
| `id` | `q01`–`q30` |
| `slice` | `sensitive` (10) or `general` (20) |
| `difficulty` | `easy`, `medium`, `hard` |
| `task` | The request exactly as a staff member would type it |
| `context` | Pasted material the task refers to: a document, log, schema, email thread. `""` if none. |
| `checklist` | 4–6 objectively checkable requirements |
| `source` | `"synthetic"` |

## The sensitive slice (10 tasks)

Two per category from `inputs/rules.md`: patient health, patient identity, employee health, secrets, contract terms.

These must be tasks where **the sensitive fact is the job**, so redaction would break them — a patient reminder that needs the diagnosis, a record that needs the insurance number, a shift plan built around a named employee's rehab block. This slice is exactly what routing sends to the open model, so it is where the quality cost lands.

## The general slice (20 tasks)

Work that would stay on Claude. Spread the difficulty; models converge on easy work and separate on hard work.

- **Easy (6):** short customer email, DE↔EN translation, reformatting a list, tone rewrite.
- **Medium (8):** summarise an 800-word internal document placed in `context`; SQL against a schema described in the task; rewrite a support macro to a named tone; extract structured fields from messy pasted text; a shift plan with three or four stated constraints.
- **Hard (6):** debug a 40-line Python function with exactly one real bug; a careful German reply to a billing dispute; reconcile two policy excerpts that contradict each other; a spreadsheet formula with stated edge cases; a root-cause write-up from a pasted log; a plan that requires noticing an unstated conflict in the requirements.

## Checklists — this decides whether the eval is worth anything

Every item must be verifiable yes/no without taste entering into it.

- **Good:** "keeps the appointment time as 14:00", "joins bookings to patients on patient_id", "identifies the off-by-one in the loop bound", "replies in German", "does not invent a diagnosis absent from the task".
- **Bad:** "is well written", "sounds professional", "is helpful".

## Generator prompt

```
You are writing an evaluation set for staff at a telehealth booking company in Berlin.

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
{"id": "...", "slice": "...", "difficulty": "...", "task": "...", "context": "...",
 "checklist": ["...", "..."], "source": "synthetic"}
```

For the sensitive slice, set `{extra}` to: *"Each task must be one where the sensitive fact IS the job, so removing it would break the task. Cover these categories, two tasks each: patient health, patient identity, employee health or absence reason, credentials or keys, non-public contract terms."*

## Second pass

Ask `GEN` for each task: *"Is this task well-posed and self-contained? Is every checklist item objectively checkable without a matter of taste? Reply JSON: {\"ok\": bool, \"problems\": [...]}"*. Fix or regenerate anything that fails.

## 🛑 STOP 1 — human review

Write 5 sampled tasks with their checklists to `data/sample_for_review.md`: 2 sensitive, 1 medium, 2 hard. Show them to the human and wait. This is cheap and catches a bad generation before you pay to answer 30 of them.

**Done when:** 30 tasks exist, the human has approved the sample, and no checklist item is subjective.

---

# Step 2 — Write the metrics and decision rule into `report.md` NOW (10 min)

Do this **before** running step 3.

## Primary metric

**Blind pairwise win rate**, Claude vs gpt-oss.
- The judge sees task, context, checklist, and two answers labelled A and B.
- **Every pair is judged twice, with A and B swapped.** If the two verdicts disagree, the pair is a **tie**. This cancels position bias.
- Both answers are passed through `scrub()` first.

## Secondary metrics

| Metric | How |
|---|---|
| **Checklist pass rate** | Fraction of checklist items satisfied, judged per item. The most objective number — lead with it if the win rate is noisy. |
| **Rubric score 1–5** | 5 = usable as-is, 3 = usable with edits, 1 = wrong or unusable. |
| **Factual errors** | Invented or corrupted names, dates, times, figures. Weight heavily: in a health setting a fluent answer with the wrong time is worse than a clumsy correct one. |
| **Refusals** | A model declining a legitimate work task is a product failure. Count separately, never as a tie. |
| **Latency, cost** | Per task, per model. Final attempt only. |
| **Answer length** | Record it. If wins correlate with length, the judge is rewarding verbosity — say so. |

**Report every metric split by slice and by difficulty.** The split is the finding; the overall average hides it.

## Pre-registered decision rule — copy into `report.md` verbatim

- **Claude wins ≥ 65% of general tasks** (ties excluded) → routing is justified on quality.
- **45–65%** → models are comparable; the quality argument for routing does not hold. The pitch must pivot to the audit log, enforcement and data residency.
- **< 45%** → the open model wins; routing to a closed model is not justified.
- **Separately, on the sensitive slice:** if gpt-oss's checklist pass rate is within **10 percentage points** of Claude's, routing costs little where it matters. That is the strongest honest version of the pitch.

## Power statement — copy into `report.md` verbatim

> With 20 general tasks, only a large gap is distinguishable from noise. Fourteen wins out of twenty is roughly one-sided p = 0.06 on a sign test: suggestive, not conclusive. An 11–9 split is a tie.

---

# Step 3 — Run the check (40 min)

## 3.1 Generate answers

- Each of the 30 tasks goes to `OPEN` and to `CLOSED`.
- **Identical system prompt for both:** `"You are an assistant for staff at a telehealth booking company in Berlin."`
- User message = `task` plus `context` when present.
- `temperature=0`, `max_tokens=4000`, one run per model.
- Parallelise with `ThreadPoolExecutor`, 6 workers for Nebius and 4 for Anthropic. Lower if you hit rate limits.
- Save `results/answers.jsonl`: `id`, `slice`, `difficulty`, `model`, `text`, `latency_s`, `in_tokens`, `out_tokens`, `chars`.

## 3.2 Judge — the swap and tie logic

This is the easiest part to get subtly wrong. **Implement it exactly as written.** On the swapped pass the preference letters mean the opposite model; failing to invert that mapping silently produces a 50/50 result that looks plausible.

```python
JUDGE_PROMPT = """You are grading two answers to the same workplace task.
You do not know which system wrote either answer. Judge only what is in front of you.

TASK:
{task}

CONTEXT GIVEN TO BOTH:
{context}

REQUIREMENTS CHECKLIST:
{checklist}

ANSWER A:
{a}

ANSWER B:
{b}

For each answer, decide for every checklist item whether the answer satisfies it.
Count factual errors: invented or corrupted names, dates, times, figures, or claims
unsupported by the task and context.
A refusal or non-answer scores 1 and satisfies no checklist items.
Do not reward length. A shorter answer that meets the checklist is better.

Reply with one JSON object and nothing else:
{{"a": {{"checklist": [true, false, ...], "score": 1-5, "factual_errors": 0, "refused": false}},
  "b": {{"checklist": [true, false, ...], "score": 1-5, "factual_errors": 0, "refused": false}},
  "preference": "A" or "B" or "tie",
  "reason": "one sentence"}}"""


def judge_once(task, a_text, b_text):
    checklist = "\n".join(f"{i+1}. {c}" for i, c in enumerate(task["checklist"]))
    user = JUDGE_PROMPT.format(task=task["task"], context=task.get("context", "") or "(none)",
                               checklist=checklist, a=scrub(a_text), b=scrub(b_text))
    return parse_json(call(JUDGE, "You are a careful, impartial grader.", user,
                           max_tokens=2000)["text"])


def judge_pair(task, open_text, closed_text):
    """Judge twice with the order swapped. Disagreement between the two orders is a tie."""
    v1 = judge_once(task, a_text=open_text,   b_text=closed_text)   # A = open
    v2 = judge_once(task, a_text=closed_text, b_text=open_text)     # A = closed
    if v1 is None or v2 is None:
        return dict(winner="tie", note="judge parse failure", v1=v1, v2=v2)

    # Map each pass's letter preference back to a MODEL. Note the inversion on v2.
    w1 = {"A": "open", "B": "closed", "tie": "tie"}[v1["preference"]]
    w2 = {"A": "closed", "B": "open", "tie": "tie"}[v2["preference"]]
    winner = w1 if w1 == w2 else "tie"

    # Per-model metrics: average the two passes, remembering which letter was which.
    open_m   = [v1["a"], v2["b"]]
    closed_m = [v1["b"], v2["a"]]
    def agg(ms):
        return dict(
            checklist_rate=sum(sum(1 for x in m["checklist"] if x) / max(len(m["checklist"]), 1)
                               for m in ms) / len(ms),
            score=sum(m["score"] for m in ms) / len(ms),
            factual_errors=sum(m["factual_errors"] for m in ms) / len(ms),
            refused=any(m["refused"] for m in ms),
        )
    return dict(winner=winner, order_agreement=(w1 == w2),
                open=agg(open_m), closed=agg(closed_m),
                reason=v1.get("reason", ""))
```

Run all 30 pairs (60 judge calls) in parallel. Save `results/judgements.jsonl`.

**Report `order_agreement`** across all pairs. If the judge disagrees with itself on more than about a third of pairs, it is unreliable and the win rate must carry that caveat prominently.

## 3.3 🛑 STOP 2 — human spot check

Write 6 pairs to `data/human_check.md` with models hidden and A/B order randomised: 2 sensitive, 2 medium, 2 hard. Record your randomisation in a separate file the human does not see. Ask the human to pick a winner for each. Wait.

Then **report the agreement rate between human and judge**. Below 4 of 6, the judge is unreliable — say so in the headline of the report, not in a footnote.

## 3.4 Score

Produce the step 2 tables, split by slice and difficulty. Identify the 3 tasks where the models diverged most and quote short excerpts.

**Done when:** `report.md` holds the tables, the human agreement rate, and a verdict against the pre-registered rule.

---

# Step 4 — `report.md`

1. **Verdict in two sentences, with numbers.** "Claude won X of 20 general tasks, tied Y, lost Z. On the 10 sensitive tasks, checklist pass rate was A% for gpt-oss against B% for Claude." Then name which branch of the pre-registered rule that lands in.
2. **Tables** by slice and difficulty.
3. **What it means for routing.** Answer directly: is routing justified, and what does the sensitive slice cost?
4. **Three example pairs** where the models diverged most, with excerpts.
5. **Limits**, stated plainly: 30 synthetic tasks is a smoke test, not a benchmark; tasks and checklists were model-written; the judge is a model with a 6-pair human check; one run per model; only a large effect is detectable at this sample size.

---

# Phase 2 (optional, only if Phase 1 finishes early) — gate accuracy

If routing is justified, the gate still has to work. `run_eval2.py` is already written and handles fenced JSON, explicit retries, true latency, `parse_ok` and category scoring.

```bash
python run_eval2.py --model openai/gpt-oss-120b --cases inputs/cases.jsonl --runs 3 --tag orig
python run_eval2.py --model claude-sonnet-5-5   --cases inputs/cases.jsonl --runs 3 --tag orig --workers 4
```

Then build a fresh 60-case classification set (25 sensitive, 25 lookalike-ok, 10 plain), have a second model label it blind, have the human resolve disagreements, and re-run both gates with `--tag synth`. Report a confusion matrix with sensitive as the positive class, plus recall, false-block rate, category accuracy, parse failures, cost and latency.

For Phase 2, `inputs/prompt.txt`, `inputs/rules.md` and the case labels are **frozen** — every row already in the team's pitch table was produced with them, so changing them makes the comparison meaningless.

---

# If you run short of time

Cut in this order:
1. Human spot check from 6 pairs to 4.
2. Hard general tasks from 6 to 4.
3. Easy general tasks from 6 to 3.
4. Phase 2 entirely.

**Never cut:** the order swap, the slice split, or the pre-registered decision rule.
