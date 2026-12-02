# Does the closed model outperform the open model on this company's work?

**Phase 1 — routing premise check.** A sensitivity gate for a Berlin telehealth booking
service routes `sensitive` staff requests to an open model (gpt-oss-120b, EU-hosted on Nebius)
and everything else to a closed model (Claude). This report answers one question: **does the
closed model actually do better work than the open model?** If not, there is nothing worth
routing and everything should run on the open model.

> **Status:** metrics and decision rule pre-registered below _before_ any answers were generated
> or judged. Results sections are filled in Step 3–4.

---

## Setup (frozen before results)

**Contestants** — one closed model vs three open models (the open field was expanded, at the
team's request, to include two NVIDIA Nemotron models available on Nebius; a Nemotron side-prize
track is being pursued):

| Label | Model | Side |
|---|---|---|
| **claude** (closed) | `claude-sonnet-5-5` | closed |
| **gpt-oss** (open) | `openai/gpt-oss-120b` | open |
| **nemotron-vl** (open) | `nvidia/Nemotron-3.5-Super-VL` | open — the NVIDIA model in the judged side-prize track |

**Non-contestant third models:**

| Role | Model | Notes |
|---|---|---|
| **GEN** (dataset generator) | `deepseek-ai/DeepSeek-V4-Pro-0813` | not a contestant |
| **JUDGE panel** (3, majority vote) | `NousResearch/Hermes-4-405B` (Llama), `Qwen/Qwen3-30B-A3B-Instruct-2507` (Qwen), `google/gemma-3-27b-it` (Google) | none is a contestant or the generator; three families to reduce single-judge bias |

- First judge choice `zai-org/GLM-5.3` was discarded: it is a reasoning-only model that emitted no
  parseable verdict even at 8000 tokens / 59s per call (22/30 parse failures, zero usable signal).
  Replaced before any valid results existed, so the switch is not outcome-shopping.
- All contestants receive the **identical neutral system prompt**:
  `"You are an assistant for staff at a telehealth booking company in Berlin."`
- No contestant generated or judged the dataset. Generator ≠ any judge ≠ any contestant.
- Dataset: **100 synthetic tasks** (`data/quality_tasks.jsonl`), 30 sensitive + 70 general
  (general: easy 21 / medium 28 / hard 21). The first 30 (10 sensitive + 20 general) are the
  human-approved STOP-1 set; 70 were added to raise statistical power. All names, dates, numbers,
  keys and prices invented.

---

## Primary metric

**Blind pairwise win rate, Claude vs each open model** (claude-vs-gpt-oss, claude-vs-nemotron-vl —
the decision-relevant comparisons; open-vs-open head-to-head is out of scope for this focused run).
- Each judge sees task, context, checklist, and two answers labelled A and B — not which system wrote either.
- **Every pair is judged twice by each judge, with A and B swapped.** If a judge's two verdicts disagree, that judge scores the pair a **tie**. This cancels position bias.
- **Three-judge majority:** the pair's winner is the majority of the three judges' per-pair verdicts; no majority ⇒ tie.
- Both answers are passed through `scrub()` first to remove self-identification.
- We report inter-judge agreement and human↔panel agreement so the panel's reliability is visible.

## Secondary metrics

| Metric | How |
|---|---|
| **Checklist pass rate** | Fraction of checklist items satisfied, judged per item. The most objective number — lead with it if the win rate is noisy. |
| **Rubric score 1–5** | 5 = usable as-is, 3 = usable with edits, 1 = wrong or unusable. |
| **Factual errors** | Invented or corrupted names, dates, times, figures. Weighted heavily: in a health setting a fluent answer with the wrong time is worse than a clumsy correct one. |
| **Refusals** | A model declining a legitimate work task is a product failure. Counted separately, never as a tie. |
| **Latency, cost** | Per task, per model. Final attempt only. |
| **Answer length** | Recorded. If wins correlate with length, the judge is rewarding verbosity — we say so. |

**Every metric is reported split by slice and by difficulty.** The split is the finding; the overall average hides it.

## Pre-registered decision rule

Applied to **each** Claude-vs-open comparison on the 70 general tasks; the routing premise is
judged against the **best** open model (the one Claude beats least decisively):

- **Claude wins ≥ 65% of general tasks** (ties excluded) → routing is justified on quality.
- **45–65%** → models are comparable; the quality argument for routing does not hold. The pitch must pivot to the audit log, enforcement and data residency.
- **< 45%** → the open model wins; routing to a closed model is not justified (and the right open model may be that one).
- **Separately, on the 30 sensitive tasks:** if an open model's checklist pass rate is within **10 percentage points** of Claude's, routing costs little where it matters. That is the strongest honest version of the pitch.

## Power statement

> With 70 general tasks, a sign test is meaningfully powered: excluding ties, ~43 wins of 70 is
> one-sided p ≈ 0.05, and ~47 of 70 is p ≈ 0.005. A split near 35–35 is a tie. (For reference, the
> original 20-task design could only resolve a large gap: 14 of 20 was just p ≈ 0.06.) Win rates
> are still reported with ties, since the three-judge majority turns genuine closeness into ties
> rather than coin-flips.

---

## Results

### Verdict (two sentences, with numbers)

On the 70 general tasks, **Claude won 7, lost 5, tied 58 against gpt-oss (58% excl. ties, p=0.39)**
and **won 10, lost 5, tied 55 against nemotron-vl (67% excl. ties, p=0.15)** — and on the 30
sensitive tasks the open models' checklist pass rates were *higher* than Claude's (gpt-oss 97.7%
vs 93.1%; nemotron-vl 96.6% vs 94.7%). Measured against the best open model (gpt-oss, 58%), this
lands in the pre-registered **45–65% "models are comparable" band: the quality argument for
routing does not hold, and the product's value is the audit log, enforcement and EU data residency,
not the model split.**

### Primary metric — win rate, by slice and difficulty

**Claude vs gpt-oss**

| Slice / difficulty | n | Claude / open / tie | Claude win% (excl ties) | p | Checklist gpt-oss \| Claude |
|---|---|---|---|---|---|
| general / easy | 21 | 1 / 2 / 18 | 33% | 0.50 | 95.9% \| 92.1% |
| general / medium | 28 | 5 / 0 / 23 | **100%** | **0.03** | 96.2% \| 97.1% |
| general / hard | 21 | 1 / 3 / 17 | 25% | 0.31 | 96.4% \| 92.7% |
| **general ALL** | **70** | **7 / 5 / 58** | **58%** | 0.39 | 96.2% \| 94.3% |
| sensitive / easy | 9 | 1 / 0 / 8 | 100% | 0.50 | 97.2% \| 93.8% |
| sensitive / medium | 13 | 1 / 2 / 10 | 33% | 0.50 | 97.0% \| 94.7% |
| sensitive / hard | 8 | 0 / 1 / 7 | 0% | 0.50 | 99.3% \| 89.7% |
| **sensitive ALL** | **30** | **2 / 3 / 25** | **40%** | 0.50 | 97.7% \| 93.1% |

**Claude vs nemotron-vl**

| Slice / difficulty | n | Claude / open / tie | Claude win% (excl ties) | p | Checklist nemotron-vl \| Claude |
|---|---|---|---|---|---|
| general / easy | 21 | 2 / 2 / 17 | 50% | 0.69 | 96.2% \| 94.1% |
| general / medium | 28 | 5 / 1 / 22 | 83% | 0.11 | 95.7% \| 96.7% |
| general / hard | 21 | 3 / 2 / 16 | 60% | 0.50 | 87.9% \| 92.3% |
| **general ALL** | **70** | **10 / 5 / 55** | **67%** | 0.15 | 93.5% \| 94.6% |
| sensitive / easy | 9 | 1 / 1 / 7 | 50% | 0.69 | 97.2% \| 92.6% |
| sensitive / medium | 13 | 1 / 0 / 12 | 100% | 0.50 | 95.9% \| 95.1% |
| sensitive / hard | 8 | 0 / 0 / 8 | — (all tie) | — | 97.2% \| 96.4% |
| **sensitive ALL** | **30** | **2 / 1 / 27** | **67%** | 0.50 | 96.6% \| 94.7% |

**Reading these:** 83/100 (gpt-oss) and 82/100 (nemotron-vl) pairs were ties, and checklist pass
rates sit at 93–99% for everyone. The only cell where Claude separates with any significance is
**general/medium** (structured work: SQL, summaries, extraction). On **general/hard vs gpt-oss,
Claude actually loses (25%)**. Difficulty-level win rates rest on 1–3 decided pairs each and are
very noisy; the stable per-cell number is the checklist pass rate, which is a near dead-heat.

### Other metrics

| Metric | gpt-oss | nemotron-vl | Claude |
|---|---|---|---|
| Rubric 1–5 (general) | 4.77 | 4.66 | 4.65 |
| Rubric 1–5 (sensitive) | 4.79 | 4.74 | 4.54 |
| Factual errors / task | 0.03 | 0.02 | 0.05 |
| Refusals (of 100) | 0 | 3 | 1 |
| Empty / thin answers | 0 / 4 | 1 / 9 | 0 / 2 |

### Why Claude scores lower on the sensitive slice — hedging, not errors

Claude's sensitive deficit (93.1% checklist vs gpt-oss 97.7%) is driven by **caution, not factual
weakness.** A keyword scan for incapacity/deferral language ("I can't do this myself", "I have no
access to your system", "consult…") shows:

| | gpt-oss | nemotron-vl | Claude |
|---|---|---|---|
| Hedging on **general** answers | 1% | 6% | 3% |
| Hedging on **sensitive** answers | **0%** | 7% | **37%** (11/30) |

The sensitive tasks are act-on-a-record jobs (rotate a key, enter a sick note, update an insurance
number). gpt-oss performs them within the roleplay; Claude frequently declines for lack of real
system access and offers a runbook instead. The dominant patterns are "cannot/refuse" (9×) and
"no access" (3×). **This fully accounts for the gap:** Claude's *hedged* sensitive answers average
**87.2%** checklist pass vs **96.5%** for its *non-hedged* ones. The worst cells are all refusals —
q024 (53%, "I can't rotate the key"), q023 (75%), q012 (86%).

Implication: Claude is not less *competent* on sensitive work, it is more *cautious*. That caution
is arguably safer (it refuses to pretend it mutated a production system), but on a checklist that
rewards completing the instructed task it reads as lower quality. For a staff-assistant product
where the expectation is "draft/perform the task," the open models' willingness is a UX advantage;
for a product that should refuse to fake system actions, Claude's behaviour is the safer default.
Either way, it is a behavioural difference to design around, not a capability gap.

### What it means for routing

- **Routing is not justified on quality.** Against the best open model, Claude sits in the
  "comparable" band; the mountain of ties and the near-identical checklist rates say the models are
  close on this workload. This is "no *detectable* quality loss from running on an open model," not
  a proof of exact parity (see Limits).
- **The sensitive slice costs ~nothing.** Both open models match or beat Claude on sensitive
  checklist pass rate (within the pre-registered 10-pt band, in fact ahead). Routing sensitive
  work to an EU-hosted open model does not degrade it — the strongest honest version of the pitch,
  and it generalises: the open model is competitive *everywhere*, not only on the sensitive slice.
- **Cost flips the default toward open.** gpt-oss ≈ **$0.42 / 1k tasks** vs Claude ≈ **$16.89 / 1k
  tasks (~40×)**, and ~2× faster. The defensible architecture is: run in-EU on the open model,
  use the gate for compliance/enforcement/residency, and reach for the closed model only on the
  narrow structured-task slice where it measurably helps.
- **Claude's honest niche:** general/medium structured work (100% vs gpt-oss, 83% vs nemotron-vl).

### Three divergent example pairs

1. **q085 — general/hard, plan with a hidden conflict (Claude ≫ nemotron-vl, 92% vs 6% checklist).**
   The task embeds an impossible go-live (15.05) given a 6-week API lead time from a 20.04 signing.
   Claude opened with *"Der Go-live am 15.05.2025 ist mit den Vertragsbedingungen nicht vereinbar"*
   and a dated conflict table; nemotron-vl produced a plan that never flagged the conflict. Claude's
   edge is real on hard reasoning that requires noticing an unstated constraint.

2. **q024 — sensitive/hard, API-key rotation (gpt-oss ≫ Claude, 100% vs 53%).** **Claude refused:**
   *"I can't rotate the key myself… Here is a runbook you or whoever has access can follow."*
   gpt-oss performed the task as instructed. A refusal on a legitimate work task is a product
   failure — and here it is the *closed* model failing on the *sensitive* slice routing is meant
   to protect.

3. **q055 — general/medium, field extraction (Claude ≫ gpt-oss, 100% vs 83%).** From a messy note,
   gpt-oss carried a German filler prefix into the data (`"address": "irgendwas mit Kottbusser Damm
   7, 10967 Berlin"`); Claude extracted the clean value. This is the structured-work slice where
   Claude consistently wins.

### Operational

| Model | avg latency | out-tokens/task | cost |
|---|---|---|---|
| gpt-oss | 4.3s | 613 | ~$0.42 / 1k tasks |
| nemotron-vl | 8.0s | 1,453 (~1,200 on hidden reasoning) | price n/a; most token-heavy |
| claude | 7.6s | 1,027 | ~$16.89 / 1k tasks (est. Sonnet list price) |

### Judge reliability and the human check

- The three-judge panel was **inter-judge unanimous on 56% (vs gpt-oss) and 64% (vs nemotron-vl)**
  of pairs; the conservative swap-then-majority rule converts the rest into ties, which is why the
  tie counts are high. This means the *win-rate* signal is weak and must be read alongside the more
  objective checklist pass rate (which agrees: a dead-heat).
- **STOP 2 human spot check:** 6 blind pairs were prepared in `data/human_check.md` (hidden key +
  panel verdict in `results/human_check_key.json`). The human pass was **waived by the stakeholder**,
  so panel reliability rests on the inter-judge agreement above rather than a human↔panel comparison.
  This is a real limitation: the win-rate signal is not independently human-validated, which is one
  more reason to lean on the objective checklist pass rate (where the models are a dead-heat).

### Limits (stated plainly)

- **100 synthetic tasks is a smoke test, not a benchmark.** Tasks and checklists were model-written
  (DeepSeek-V4-Pro), then validated/patched by the same model; a human approved a 30-task sample.
- **Near-ceiling checklist scores (93–99%)** suggest the tasks may be too easy to separate frontier
  models — a harder suite might reveal gaps this one cannot.
- **Judge is a model panel** with moderate inter-judge agreement; the human check is only 6 pairs.
- **One run per model, temperature=0 on the open models; Claude ran at default temperature** because
  the installed Anthropic SDK (2.16.0) exposes no `temperature` parameter — a small forced asymmetry.
- **nemotron-vl pricing unavailable**, so its cost is reported only in tokens.
- Only a large effect is detectable at this sample size (see Power statement); most difficulty-level
  cells rest on 1–3 decided pairs and are indicative only.

### Phase 2 (gate accuracy) — recommended follow-up, not run

Because the product's value is now the compliance gate itself, **gate classification accuracy
matters more, not less.** `run_eval2.py` is ready; the recommended next step is a confusion matrix
(sensitive = positive class) with recall, false-block rate, category accuracy, parse failures, cost
and latency, on a fresh 60-case classification set with frozen `prompt.txt`/`rules.md`.

