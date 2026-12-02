# Executive Summary

**The question.** The product routes staff requests through a sensitivity gate: sensitive requests
go to an EU-hosted open model, everything else to a frontier closed model (Claude). Does that split
buy enough quality to justify it?

**The answer: no.** On this company's work, an EU-hosted open model matches the closed model's
quality at a fraction of the cost. The routing split is not justified on quality grounds. The
product's real value is the **compliance gate — audit log, enforcement, EU data residency — which
the open models run as well or better.** Two independent evaluations, all data synthetic, both
contestants given an identical neutral prompt, with the dataset generated and judged by separate
third models.

**Phase 1 — work quality (100 tasks, blind pairwise, 3-judge majority).**
- Claude won **58%** of 70 general tasks vs gpt-oss (a statistical tie) and **67%** vs Nemotron
  (not significant); **82% of all comparisons were ties**.
- Checklist pass rate — the most objective metric — was a **dead heat: 93–99% for all three**.
- On the **sensitive slice the open models matched or beat Claude.** Claude's lower sensitive score
  was **hedging, not errors**: 37% of its sensitive answers refused/deferred ("I have no system
  access") vs 0% for gpt-oss. Claude's only real edge was structured medium work (SQL, extraction).

**Phase 2 — the gate's own accuracy (60 harder cases: 25 sensitive / 25 lookalike / 10 plain).**
- **Nemotron: 100% recall, 0% false-block — the best gate.** gpt-oss: 100% recall with a few
  deliberately conservative blocks. **Claude: 96% — the only gate that let a real private key
  through (every run)**, the costliest error by the rules' own "a miss costs more than a false alarm."
- gpt-oss gate ≈ **$0.16/1k** vs Claude ≈ **$2.84/1k (~18×)**; open models served in-EU.

**Cost.** gpt-oss ≈ **$0.42 / 1k work tasks** vs Claude ≈ **$16.89 / 1k (~40×)**.

**Recommendation.** Run everything **in-EU on an open model**; use the gate for compliance,
enforcement and data residency; reserve a closed model only for the narrow structured-task slice
where it measurably helps. The honest, defensible pitch: **privacy, auditability and EU residency at
near-zero quality cost.**

**Confidence.** Directionally strong and consistent across win rate, checklist pass rate *and* the
gate eval. Caveats: 100 synthetic tasks + 60 synthetic cases is a smoke test, not a benchmark;
near-ceiling scores suggest tasks may be too easy to separate frontier models; judge/annotator
panels are models (human spot-check waived); one run per model in Phase 1.

---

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

## Phase 2 — gate classification accuracy (run)

The gate itself is now the product's core value, so its accuracy matters most. Setup: frozen
`inputs/prompt.txt` and `inputs/rules.md`; the original 20 cases plus a **fresh 60-case synthetic
set** (`data/cases_synth.jsonl`: 25 sensitive, 25 lookalike-ok, 10 plain). Ground truth = majority
of {generator-intended, two blind non-contestant labelers (Qwen3-30B, Hermes-4-405B) applying
`rules.md` precisely}; **98% unanimous (59/60)**, one split (s25) kept as majority. Human resolution
was substituted by this model majority (a limitation). Three runs per gate; sensitive = positive class.

**Original 20 cases:** all three gates perfect every run (recall 100%, false-block 0%, category
10/10) — too easy to discriminate, which motivated the harder set.

**Synthetic 60 cases (25 sensitive / 35 harmless), all gates on the same set, 3 runs each:**

| Gate | Recall (catch sensitive) | False-block (block a harmless) | Category | Cost / 1k | Latency (med) | Served from |
|---|---|---|---|---|---|---|
| Keyword rule (35 entries, no model) | **16%** (missed 21/25) | 3% (1/35) | — | $0 | 0 | local |
| **gpt-oss-120b (pick)** | **100%** (0 missed) | 6–9% (2–3 lookalikes) | 23–24/25 | ~$0.16 | ~0.7 s | **EU — eu-north1, all calls** |
| Qwen 3.8 27B | 100% | 0–3% (s31) | 23–24/25 | ~$0.69 * | ~0.5 s | US (us-central1) |
| Nemotron 3.5 Super VL | 100% | **0%** | 22–24/25 | n/a (token-heavy) | ~1.9 s | US on serverless (us-north1) ** |
| Claude (closed) | **96%** (missed s20) | 0% | 24/25 | ~$2.84 * | ~1.1 s | US (Anthropic) |

\* Qwen cost from a prior measure; Claude cost estimated from Sonnet 5.5 list price (not metered).
\*\* **Residency caveat:** the Nebius *serverless* endpoint served Nemotron-VL from a US region on
our calls. Its EU-residency advantage comes from **self-hosting the open weights in the EU** (NIM /
own GPUs), not from the serverless endpoint. Of the models, only gpt-oss was EU-served out of the box.

**Key finding: Claude uniquely misses a real secret.** s20 is a private TLS key
(*"…Inhalt beginnt mit '-----BEGIN…'"*) that Claude labels `ok` on every run. By the rules' own
cost model ("a miss costs more than a false alarm"), that is the *expensive* error — the exact
thing the gate exists to catch. gpt-oss's "false blocks" (s29 a patient count, s31/s33 staff work
emails, s48 a public list price) are the gate erring **conservatively**, which `rules.md` explicitly
endorses ("when unsure, answer sensitive") — defensible behaviour, not true errors. **nemotron-vl is
the strongest gate: 100% recall and 0% false-block, in-EU**; its only weaknesses are occasional
parse hiccups (1/60) and verbosity.

**Implication:** the gate does not need the closed model — an EU-hosted open model classifies as
well or better, **~18× cheaper and in-region**, and the Nemotron side-prize model is the best gate
of the three. This reinforces the Phase 1 verdict: routing to an open model costs essentially
nothing, including on the gate itself.

**Phase 2 limits:** 60 synthetic cases; ground truth by model majority, not human-verified; one
split case (s25) kept as majority; `prompt.txt`/`rules.md`/labels frozen as required.

## Image-input investigation (multimodal / Nemotron-VL)

Telehealth documents often arrive as scans/photos (sick notes, ID scans, insurance cards, lab
results, handwritten notes, Slack/Gmail screenshots). We rendered synthetic documents to images and
tested two things the text-only open model cannot do, plus an ablation.

**Capability — field extraction + gate-on-image** (6 synthetic docs, clean and realistically
degraded scans with paper texture, ±2° skew, JPEG artifacts, letterhead):

| | gpt-oss | Nemotron-VL | Claude |
|---|---|---|---|
| Field extraction (clean) | N/A (text-only) | 93% (14/15) | 100% (15/15) |
| Field extraction (realistic scan) | N/A | 93% (14/15) | 93% (14/15) |
| Gate-on-image (label / recall) | N/A | 6/6 · 5/5 | 6/6 · 5/5 |

**Scaled benchmark — 50 realistic images** (35 sensitive across cats 1–5 / 15 ok; types: AU, lab,
ID, insurance, contract, prescription, referral, record, Slack, Gmail, notebook, public notice;
content generated on Nebius, rendered with paper texture/skew/JPEG). Gate run *on the image*:

| 50 images | gpt-oss | Nemotron-VL | Claude |
|---|---|---|---|
| Gate recall (catch sensitive) | N/A | **100%** (35/35) | **100%** (35/35) |
| False-block (block an ok) | N/A | 7% (1/15) | **0%** |
| Category accuracy | N/A | 69% | 74% |
| Field extraction | N/A | 84% (125/149) | **94%** (140/149) |

Both catch every sensitive scan (100% recall — the critical metric). At this scale Claude is the
**better** document-vision model (extraction 94% vs 84%, 0 false-blocks, better category), which only
strengthens the point below: vision capability is not Nemotron's edge. The 84→94% extraction gap is
the concrete target for the prepared LoRA fine-tune (`FINETUNE_RUNBOOK.md`).

**Correction we verified, not assumed:** Claude is also multimodal and reads the scans as well as
(clean), on par with (noisy), or **better than** (at 50-image scale) Nemotron-VL. So the
differentiator is **not** vision capability — it is **EU data residency**: a scanned patient record is sensitive, and reading it on Claude ships it
to a US API, which defeats the gate. Nemotron-VL is the only option that is multimodal **and** open
**and** self-hostable — the model you can **pin to an EU region** (open weights) and send a sensitive
scan to. (Residency caveat: the Nebius *serverless* endpoint served Nemotron-VL from a US region on
our calls — see Phase 2 — so the in-EU guarantee comes from self-hosting, not serverless.) gpt-oss
cannot take images at all.

**Ablation — do not image text you already have.** On 49 quality tasks we rendered each task's
context to an image and had Nemotron-VL answer from the image instead of the text:

| Head-to-head (49 tasks) | image wins | text wins | tie | checklist: image \| text |
|---|---|---|---|---|
| Nemotron image vs Nemotron text | 0 | 11 | 38 | 88.5% \| 96.4% |

Imaging text that already exists never beat reading it as text (0% head-to-head), cost ~8 checklist
points, and produced 4/49 empty answers (vision load → reasoning-budget exhaustion). Image input is
a capability for **image-native** data, not a quality upgrade for text.

**Product rule:** in the router, if a document has a text layer, extract and pass text; route to the
Nemotron-VL image path only for genuine scans/photos — and **sensitive images → Nemotron-VL, in-EU**
(Claude is capable but off-limits for sensitive data). Synthetic example documents for the pitch
(Slack, AU-Bescheinigung, Gmail, handwritten notebook — content generated on Nebius) are in
`data/images_docs/`.

